"""
Interactive Graphviz viewer for Streamlit.

The team's code builds a `graphviz.Digraph` (result["graphviz_chart"]).
Here we turn it into SVG and wrap it in a small JavaScript app:

    * drag to pan, mouse-wheel / pinch / +/- buttons to zoom, "Fit" to reset
    * hover a node  -> its parents / children light up, everything else dims
    * click a node  -> detail panel (items, cost, how we got there)
    * "Solution path only" toggle
    * download the tree as SVG
    * restyled on the fly to the NeuroBite light theme (the Digraph itself,
      owned by Squad 1/2, keeps its dark colours and is NOT modified)

How the SVG is produced
    1) normally  : chart.pipe(format="svg")  (needs the `dot` program)
    2) fallback  : the DOT text is rendered IN THE BROWSER with viz.js (CDN),
                   same as st.graphviz_chart does, so no server install needed.
"""
import html as _html
import json

VIZ_CDN = "https://cdn.jsdelivr.net/npm/@viz-js/viz@3.2.4/lib/viz-standalone.js"


def _with_layout(chart, rankdir):
    """Copy of the chart with another layout direction (original untouched)."""
    if chart is None or rankdir not in ("TB", "LR"):
        return chart
    try:
        clone = chart.copy()
        clone.attr(rankdir=rankdir)  # later body line overrides the original rankdir
        return clone
    except Exception:
        return chart


def chart_to_svg(chart, rankdir=None):
    """SVG text of a graphviz.Digraph, or None if `dot` is unavailable."""
    if chart is None:
        return None
    try:
        chart = _with_layout(chart, rankdir)
        out = chart.pipe(format="svg", encoding="utf-8")
        return out if isinstance(out, str) else out.decode("utf-8")
    except Exception:
        return None


def chart_to_dot(chart):
    if chart is None:
        return None
    try:
        return chart.source
    except Exception:
        return None


_TEMPLATE = r"""<!doctype html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root{--ink:#183029;--muted:#3E524B;--line:rgba(24,48,41,.10);--sand:#F0EDE4;--cream:#F7F5EE;
        --orange:#D9531E;--amber:#E8972C;--sage:#5E8254;--sage-bg:#E4EFE0;}
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;background:transparent;font-family:'Plus Jakarta Sans',system-ui,sans-serif;color:var(--ink)}
  .wrap{display:flex;flex-direction:column;height:100%;background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden}
  .bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:10px 12px;border-bottom:1px solid var(--line);background:var(--cream)}
  .legend{display:flex;gap:12px;flex-wrap:wrap;font-size:12px;color:var(--muted);align-items:center;margin-right:auto}
  .legend i{display:inline-block;width:11px;height:11px;border-radius:4px;margin-right:5px;vertical-align:-1px;border:1.5px solid}
  button,.tog{font:600 12px 'Plus Jakarta Sans',sans-serif;color:var(--ink);background:#fff;border:1px solid rgba(24,48,41,.18);
        border-radius:8px;padding:6px 10px;cursor:pointer;transition:.15s;user-select:none}
  button:hover,.tog:hover{background:rgba(24,48,41,.05)}
  button.on,.tog.on{background:var(--ink);color:#fff;border-color:var(--ink)}
  .stage{position:relative;flex:1;min-height:0;background:
      radial-gradient(circle at 1px 1px,rgba(24,48,41,.08) 1px,transparent 0) 0 0/22px 22px,var(--cream);cursor:grab;touch-action:none}
  .stage.drag{cursor:grabbing}
  .stage svg{width:100%;height:100%;display:block}
  .node{cursor:pointer;transition:opacity .15s}
  .edge{transition:opacity .15s}
  .dim{opacity:.13}
  .sel path.shape,.sel polygon.shape,.sel ellipse.shape{stroke:var(--orange)!important;stroke-width:3!important}
  .panel{position:absolute;left:12px;bottom:12px;max-width:min(340px,70%);background:#fff;border:1px solid var(--line);
        border-radius:14px;padding:12px 14px;box-shadow:0 8px 24px -4px rgba(24,48,41,.12);font-size:12.5px;line-height:1.5}
  .panel b.k{display:block;font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--orange);margin-bottom:2px}
  .panel .mono{font-family:ui-monospace,Menlo,monospace;font-size:11.5px;color:var(--muted)}
  .hint{position:absolute;right:12px;bottom:12px;font-size:11px;color:var(--muted);background:rgba(255,255,255,.85);
        padding:4px 9px;border-radius:999px;border:1px solid var(--line);pointer-events:none}
  .msg{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:13px;color:var(--muted);text-align:center;padding:20px}
</style></head>
<body>
<div class="wrap" id="wrap">
  <div class="bar">
    <div class="legend" id="legend"></div>
    <button id="zin" title="Zoom in">+</button>
    <button id="zout" title="Zoom out">&minus;</button>
    <button id="fit" title="Fit to screen">Fit</button>
    <span class="tog" id="solo" title="Hide explored branches">Solution path only</span>
    <button id="dl" title="Download SVG">Download SVG</button>
  </div>
  <div class="stage" id="stage">
    <div class="msg" id="msg">Rendering search tree&hellip;</div>
    <div class="panel" id="panel" style="display:none"></div>
    <div class="hint" id="hint" style="display:none">drag to pan &middot; scroll to zoom &middot; click a node</div>
  </div>
</div>

<script>
const SVG_TEXT = __SVG__;
const DOT_TEXT = __DOT__;
const VIZ_URL  = "__VIZ__";
const TITLE    = __TITLE__;

const PAL = {
  start:   {fill:'#E8972C', stroke:'#B9741A', text:'#183029', sub:'#4a3a1c', label:'START FRIDGE'},
  goal:    {fill:'#5E8254', stroke:'#3F5C37', text:'#FFFFFF', sub:'#E4EFE0', label:'GOAL REACHED'},
  sol:     {fill:'#E4EFE0', stroke:'#5E8254', text:'#183029', sub:'#3E524B', label:'SOLUTION STEP'},
  other:   {fill:'#FFFFFF', stroke:'#C9C5B9', text:'#3E524B', sub:'#6E7D77', label:'EXPLORED'}
};
const ROLE_BY_FILL = {'#1d4ed8':'start','#15803d':'goal','#0f766e':'sol','#1e293b':'other'};

const stage = document.getElementById('stage');
const panel = document.getElementById('panel');
const msg   = document.getElementById('msg');
let svg, vb0, vb, nodes = {}, edges = [], adj = {}, selected = null, solo = false;

function el(tag, attrs){ const e=document.createElementNS('http://www.w3.org/2000/svg',tag); for(const k in attrs) e.setAttribute(k,attrs[k]); return e; }

function boot(){
  if (SVG_TEXT){ mount(SVG_TEXT); return; }
  if (!DOT_TEXT){ msg.textContent = 'No search tree to display.'; return; }
  const s = document.createElement('script');
  s.src = VIZ_URL;
  s.onload = () => Viz.instance().then(v => { mount(new XMLSerializer().serializeToString(v.renderSVGElement(DOT_TEXT))); })
                        .catch(e => msg.textContent = 'Could not render the tree: ' + e);
  s.onerror = () => msg.textContent = 'Could not load the Graphviz renderer (check your internet connection).';
  document.head.appendChild(s);
}

function mount(text){
  const doc = new DOMParser().parseFromString(text, 'image/svg+xml');
  svg = document.importNode(doc.documentElement, true);
  const m = (svg.getAttribute('viewBox')||'0 0 100 100').split(/[ ,]+/).map(Number);
  vb0 = {x:m[0], y:m[1], w:m[2], h:m[3]}; vb = {...vb0};
  svg.removeAttribute('width'); svg.removeAttribute('height');
  svg.setAttribute('preserveAspectRatio','xMidYMid meet');
  stage.insertBefore(svg, stage.firstChild);
  msg.style.display='none';
  restyle();
  wire();
  fit();
  document.getElementById('hint').style.display='block';
}

function roleOf(node){
  const shape = node.querySelector('path,polygon,ellipse');
  const fill = (shape && shape.getAttribute('fill') || '').toLowerCase();
  return ROLE_BY_FILL[fill] || 'other';
}

function restyle(){
  // graph background -> transparent (stage already has the design background)
  const bg = svg.querySelector('g.graph > polygon'); if (bg) { bg.setAttribute('fill','none'); bg.setAttribute('stroke','none'); }
  const counts = {start:0, goal:0, sol:0, other:0};

  svg.querySelectorAll('g.node').forEach(g => {
    const id = g.querySelector('title').textContent.trim();
    const role = roleOf(g); counts[role]++;
    const P = PAL[role];
    const shape = g.querySelector('path,polygon,ellipse');
    shape.classList.add('shape');
    shape.setAttribute('fill', P.fill); shape.setAttribute('stroke', P.stroke);
    shape.setAttribute('stroke-width', role==='other' ? '1.2' : '1.8');
    g.querySelectorAll('text').forEach(t => {
      const was = (t.getAttribute('fill')||'').toLowerCase();
      t.setAttribute('fill', was === '#cbd5e1' ? P.sub : P.text);
      t.setAttribute('font-family', "'Plus Jakarta Sans', Arial, sans-serif");
    });
    g.classList.add('node'); g.dataset.role = role;
    const lines = [...g.querySelectorAll('text')].map(t => t.textContent.trim()).filter(Boolean);
    nodes[id] = {g, role, lines, parents:[], children:[]};
  });

  svg.querySelectorAll('g.edge').forEach(g => {
    const t = g.querySelector('title').textContent.trim();
    const [a, b] = t.split('->').map(s => s.trim());
    const path = g.querySelector('path');
    const win = ((path && path.getAttribute('stroke')) || '').toLowerCase() === '#4ade80';
    const col = win ? '#5E8254' : '#BDB9AE';
    if (path){ path.setAttribute('stroke', col); path.setAttribute('stroke-width', win ? '2.6' : '1.2'); }
    g.querySelectorAll('polygon').forEach(p => { p.setAttribute('fill', col); p.setAttribute('stroke', col); });
    const label = g.querySelector('text');
    let labelText = '';
    if (label){ labelText = label.textContent.trim(); label.setAttribute('fill', win ? '#3F5C37' : '#6E7D77'); label.setAttribute('font-weight', win ? '700':'400');
                label.setAttribute('font-family', "'Plus Jakarta Sans', Arial, sans-serif"); }
    g.classList.add('edge'); g.dataset.win = win ? '1':'0';
    edges.push({g, a, b, win, label: labelText});
    if (nodes[a] && nodes[b]) { nodes[a].children.push({id:b, label:labelText}); nodes[b].parents.push({id:a, label:labelText}); }
    (adj[a] = adj[a] || new Set()).add(b); (adj[b] = adj[b] || new Set()).add(a);
  });

  const L = document.getElementById('legend');
  L.innerHTML = ['start','sol','goal','other'].filter(r => counts[r])
    .map(r => `<span><i style="background:${PAL[r].fill};border-color:${PAL[r].stroke}"></i>${PAL[r].label.charAt(0)+PAL[r].label.slice(1).toLowerCase()} (${counts[r]})</span>`).join('')
    + `<span style="color:#6E7D77">${Object.keys(nodes).length} nodes &middot; ${edges.length} edges</span>`;
  if (!counts.goal && !counts.sol) document.getElementById('solo').style.display='none';
}

function focusOn(id){
  const keep = new Set([id]); (adj[id]||[]).forEach(n => keep.add(n));
  Object.entries(nodes).forEach(([k,n]) => n.g.classList.toggle('dim', !keep.has(k)));
  edges.forEach(e => e.g.classList.toggle('dim', !(e.a===id || e.b===id)));
}
function clearFocus(){
  if (selected){ focusOn(selected); return; }
  Object.values(nodes).forEach(n => n.g.classList.remove('dim'));
  edges.forEach(e => e.g.classList.remove('dim'));
  applySolo();
}
function applySolo(){
  if (!solo) return;
  Object.values(nodes).forEach(n => n.g.classList.toggle('dim', n.role==='other'));
  edges.forEach(e => e.g.classList.toggle('dim', !e.win));
}
function esc(s){ return String(s).replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])); }

function showPanel(id){
  const n = nodes[id]; if (!n) return;
  const P = PAL[n.role];
  const via = n.parents.length ? n.parents.map(p => esc(p.label.trim())).join(' &bull; ') : 'start state';
  panel.innerHTML = `<b class="k">${P.label}</b>` +
    n.lines.slice(1).map(l => `<div class="mono">${esc(l)}</div>`).join('') +
    `<div style="margin-top:6px"><b>Reached via:</b> ${via}</div>` +
    `<div><b>Children:</b> ${n.children.length}</div>`;
  panel.style.display = 'block';
}

function wire(){
  Object.entries(nodes).forEach(([id,n]) => {
    n.g.addEventListener('mouseenter', () => { if(!selected) focusOn(id); });
    n.g.addEventListener('mouseleave', () => { if(!selected) clearFocus(); });
    n.g.addEventListener('click', ev => {
      ev.stopPropagation(); if (justDragged) return;
      if (selected === id){ deselect(); return; }
      if (selected) nodes[selected].g.classList.remove('sel');
      selected = id; n.g.classList.add('sel'); focusOn(id); showPanel(id);
    });
  });
  stage.addEventListener('click', () => { if (!justDragged) deselect(); });

  // pan
  let drag = null, justDragged = false;
  stage.addEventListener('pointerdown', e => { if (e.target.closest('.panel')) return; drag = {x:e.clientX, y:e.clientY, vx:vb.x, vy:vb.y, moved:false, id:e.pointerId}; });
  stage.addEventListener('pointermove', e => {
    if (!drag) return;
    const dx = e.clientX-drag.x, dy = e.clientY-drag.y;
    if (!drag.moved && Math.abs(dx)+Math.abs(dy) > 4){ drag.moved = true; stage.classList.add('drag'); try{ stage.setPointerCapture(drag.id); }catch(_){} }
    if (!drag.moved) return;
    const k = unitsPerPx(); vb.x = drag.vx - dx*k; vb.y = drag.vy - dy*k; apply();
  });
  const end = () => { if (drag && drag.moved) { justDragged = true; setTimeout(()=>justDragged=false, 0); } drag = null; stage.classList.remove('drag'); };
  stage.addEventListener('pointerup', end); stage.addEventListener('pointercancel', end);

  // zoom (wheel)
  stage.addEventListener('wheel', e => { e.preventDefault(); zoomAt(e.deltaY < 0 ? 1.18 : 1/1.18, e.clientX, e.clientY); }, {passive:false});

  // pinch
  const pts = new Map(); let pinch0 = 0;
  stage.addEventListener('pointerdown', e => { pts.set(e.pointerId, e); if (pts.size===2){ const [a,b]=[...pts.values()]; pinch0 = Math.hypot(a.clientX-b.clientX, a.clientY-b.clientY); drag=null; } });
  stage.addEventListener('pointermove', e => {
    if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, e);
    if (pts.size===2){ const [a,b]=[...pts.values()]; const d = Math.hypot(a.clientX-b.clientX, a.clientY-b.clientY);
      if (pinch0){ zoomAt(d/pinch0, (a.clientX+b.clientX)/2, (a.clientY+b.clientY)/2); pinch0 = d; } }
  });
  const up = e => { pts.delete(e.pointerId); pinch0 = 0; };
  stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);

  document.getElementById('zin').onclick  = () => { const r=stage.getBoundingClientRect(); zoomAt(1.3, r.left+r.width/2, r.top+r.height/2); };
  document.getElementById('zout').onclick = () => { const r=stage.getBoundingClientRect(); zoomAt(1/1.3, r.left+r.width/2, r.top+r.height/2); };
  document.getElementById('fit').onclick  = fit;
  document.getElementById('solo').onclick = ev => { solo = !solo; ev.currentTarget.classList.toggle('on', solo); deselect(); if (!solo){ Object.values(nodes).forEach(n=>n.g.classList.remove('dim')); edges.forEach(e=>e.g.classList.remove('dim')); } };
  document.getElementById('dl').onclick = download;
  new ResizeObserver(() => apply()).observe(stage);
}

function deselect(){
  if (selected){ nodes[selected].g.classList.remove('sel'); selected = null; }
  panel.style.display = 'none';
  Object.values(nodes).forEach(n => n.g.classList.remove('dim'));
  edges.forEach(e => e.g.classList.remove('dim'));
  applySolo();
}
function unitsPerPx(){ const r = svg.getBoundingClientRect(); return Math.max(vb.w / r.width, vb.h / r.height); }
function apply(){ svg.setAttribute('viewBox', `${vb.x} ${vb.y} ${vb.w} ${vb.h}`); }
function fit(){
  const r = stage.getBoundingClientRect(); const ar = r.width / Math.max(r.height,1);
  let w = vb0.w, h = vb0.h; const pad = 1.04;
  if (w/h < ar) w = h*ar; else h = w/ar;
  w*=pad; h*=pad;
  vb = {x: vb0.x - (w-vb0.w)/2, y: vb0.y - (h-vb0.h)/2, w, h}; apply();
}
function zoomAt(f, cx, cy){
  const r = svg.getBoundingClientRect(); const k = unitsPerPx();
  const px = vb.x + (cx - r.left - (r.width - vb.w/k)/2) * k;
  const py = vb.y + (cy - r.top  - (r.height - vb.h/k)/2) * k;
  const nw = Math.min(Math.max(vb.w / f, vb0.w/14), vb0.w*3), nf = vb.w / nw;
  vb.w = nw; vb.h = vb.h / nf; vb.x = px - (px - vb.x)/nf; vb.y = py - (py - vb.y)/nf; apply();
}
function download(){
  const clone = svg.cloneNode(true);
  clone.setAttribute('viewBox', `${vb0.x} ${vb0.y} ${vb0.w} ${vb0.h}`);
  clone.setAttribute('width', vb0.w); clone.setAttribute('height', vb0.h);
  const bg = el('rect', {x:vb0.x, y:vb0.y, width:vb0.w, height:vb0.h, fill:'#F7F5EE'}); clone.insertBefore(bg, clone.firstChild);
  const blob = new Blob([new XMLSerializer().serializeToString(clone)], {type:'image/svg+xml'});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
  a.download = (TITLE||'search_tree').replace(/[^a-z0-9_-]+/gi,'_') + '.svg'; document.body.appendChild(a); a.click(); a.remove();
}
boot();
</script></body></html>
"""


def build_graph_html(chart, title="search_tree", rankdir=None):
    """Complete HTML document (string) for the interactive viewer."""
    svg = chart_to_svg(chart, rankdir)
    dot = None if svg else chart_to_dot(_with_layout(chart, rankdir))
    return (
        _TEMPLATE
        .replace("__SVG__", json.dumps(svg).replace("</", "<\\/"))
        .replace("__DOT__", json.dumps(dot).replace("</", "<\\/"))
        .replace("__VIZ__", VIZ_CDN)
        .replace("__TITLE__", json.dumps(title))
    )


def render_graph(chart, height=640, title="search_tree", rankdir=None):
    """Show the interactive tree inside Streamlit."""
    import streamlit as st
    import streamlit.components.v1 as components

    if chart is None:
        st.info("This run produced no search tree to draw.")
        return
    components.html(
        build_graph_html(chart, title, rankdir), height=height, scrolling=False
    )
