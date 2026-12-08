"""
Interactive line / area chart (vanilla JavaScript + SVG, no extra libraries).

Used for
    * Smart Diet      : GA fitness per generation  (result["fitness_history"])
    * Showdown Game   : win-probability trajectory after every move

Hover (or touch) shows a cross-hair and a tooltip with the exact values.
"""
import json

_TEMPLATE = r"""<!doctype html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;background:transparent;font-family:'Plus Jakarta Sans',system-ui,sans-serif;color:#183029}
  #box{position:relative;height:100%;background:#fff;border:1px solid rgba(24,48,41,.10);border-radius:16px;overflow:hidden}
  svg{width:100%;height:100%;display:block}
  .tip{position:absolute;pointer-events:none;background:#183029;color:#fff;border-radius:10px;padding:8px 11px;font-size:12px;
       line-height:1.5;box-shadow:0 8px 24px -4px rgba(24,48,41,.35);opacity:0;transition:opacity .1s;white-space:nowrap}
  .tip b{font-weight:700}
  .tip i{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px}
  .lg{position:absolute;top:10px;right:14px;display:flex;gap:14px;font-size:12px;color:#3E524B}
  .lg span i{display:inline-block;width:14px;height:3px;border-radius:2px;margin-right:6px;vertical-align:3px}
  text{font-family:'Plus Jakarta Sans',sans-serif}
</style></head><body>
<div id="box"><svg id="s"></svg><div class="tip" id="tip"></div><div class="lg" id="lg"></div></div>
<script>
const CFG = __CFG__;
const box = document.getElementById('box'), svg = document.getElementById('s'), tip = document.getElementById('tip');
const NS = 'http://www.w3.org/2000/svg';
const mk = (t,a={},p=svg) => { const e=document.createElementNS(NS,t); for(const k in a) e.setAttribute(k,a[k]); p.appendChild(e); return e; };
const fmt = (v) => CFG.percent ? (v*(CFG.scale||100)).toFixed(1)+'%' : (Math.abs(v)<10 ? v.toFixed(3) : v.toFixed(1)) + (CFG.unit||'');

document.getElementById('lg').innerHTML = CFG.series.length > 1
  ? CFG.series.map(s => `<span><i style="background:${s.color}"></i>${s.name}</span>`).join('') : '';

function draw(){
  svg.innerHTML = '';
  const W = box.clientWidth, H = box.clientHeight;
  const m = {l:56, r:22, t:34, b:42};
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const n = CFG.labels.length;
  const all = CFG.series.flatMap(s => s.values);
  let lo = CFG.ymin ?? Math.min(...all), hi = CFG.ymax ?? Math.max(...all);
  if (CFG.ymin==null || CFG.ymax==null){ const pad=(hi-lo||1)*0.12; if(CFG.ymin==null) lo-=pad; if(CFG.ymax==null) hi+=pad; }
  const X = i => m.l + (n<=1 ? 0.5 : i/(n-1)) * (W-m.l-m.r);
  const Y = v => m.t + (1-(v-lo)/(hi-lo||1)) * (H-m.t-m.b);

  // grid + y labels
  for (let g=0; g<=4; g++){
    const v = lo + (hi-lo)*g/4, y = Y(v);
    mk('line',{x1:m.l,x2:W-m.r,y1:y,y2:y,stroke:'rgba(24,48,41,.09)','stroke-dasharray':g===0?'':'4 4'});
    mk('text',{x:m.l-8,y:y+4,'text-anchor':'end','font-size':11,fill:'#6E7D77'}).textContent = fmt(v);
  }
  // x labels
  const step = Math.max(1, Math.ceil(n/6));
  CFG.labels.forEach((lb,i) => { if (i%step===0 || i===n-1) mk('text',{x:X(i),y:H-m.b+20,'text-anchor':'middle','font-size':11,fill:'#6E7D77'}).textContent = lb; });
  if (CFG.xtitle) mk('text',{x:(m.l+W-m.r)/2,y:H-6,'text-anchor':'middle','font-size':11,fill:'#6E7D77'}).textContent = CFG.xtitle;

  // series
  CFG.series.forEach((s,k) => {
    const pts = s.values.map((v,i) => [X(i),Y(v)]);
    if (CFG.area && k===0 && n>1){
      mk('path',{d:`M${pts[0][0]},${H-m.b} `+pts.map(p=>`L${p[0]},${p[1]}`).join(' ')+` L${pts[n-1][0]},${H-m.b} Z`, fill:s.color, 'fill-opacity':.12});
    }
    mk('path',{d:pts.map((p,i)=>(i?'L':'M')+p[0]+','+p[1]).join(' '), fill:'none', stroke:s.color, 'stroke-width':2.6,
               'stroke-linejoin':'round','stroke-linecap':'round','stroke-dasharray': s.dashed?'6 5':''});
    if (n<=24) pts.forEach(p => mk('circle',{cx:p[0],cy:p[1],r:3.4,fill:'#fff',stroke:s.color,'stroke-width':2}));
    const last = pts[n-1]; mk('circle',{cx:last[0],cy:last[1],r:5.2,fill:s.color,stroke:'#fff','stroke-width':2});
  });

  // hover layer
  const vline = mk('line',{y1:m.t,y2:H-m.b,stroke:'#183029','stroke-opacity':.35,'stroke-dasharray':'3 3',visibility:'hidden'});
  const dots = CFG.series.map(s => mk('circle',{r:5.5,fill:s.color,stroke:'#fff','stroke-width':2,visibility:'hidden'}));
  const hit = mk('rect',{x:m.l,y:m.t,width:W-m.l-m.r,height:H-m.t-m.b,fill:'transparent'});
  const move = ev => {
    const r = svg.getBoundingClientRect(); const cx = (ev.touches?ev.touches[0].clientX:ev.clientX) - r.left;
    let i = n<=1 ? 0 : Math.round((cx-m.l)/(W-m.l-m.r)*(n-1)); i = Math.max(0, Math.min(n-1,i));
    vline.setAttribute('x1',X(i)); vline.setAttribute('x2',X(i)); vline.setAttribute('visibility','visible');
    CFG.series.forEach((s,k) => { dots[k].setAttribute('cx',X(i)); dots[k].setAttribute('cy',Y(s.values[i])); dots[k].setAttribute('visibility','visible'); });
    tip.innerHTML = `<b>${CFG.tipPrefix||''}${CFG.labels[i]}</b>` + CFG.series.map(s => `<div><i style="background:${s.color}"></i>${s.name}: <b>${fmt(s.values[i])}</b></div>`).join('')
                  + ((CFG.notes && CFG.notes[i]) ? `<div style="opacity:.8">${CFG.notes[i]}</div>` : '');
    tip.style.opacity = 1;
    const tw = tip.offsetWidth; let tx = X(i) + 14; if (tx + tw > W - 6) tx = X(i) - tw - 14;
    tip.style.left = Math.max(6,tx) + 'px'; tip.style.top = Math.max(m.t, Math.min(Y(Math.max(...CFG.series.map(s=>s.values[i]))) - 10, H-90)) + 'px';
  };
  const leave = () => { vline.setAttribute('visibility','hidden'); dots.forEach(d=>d.setAttribute('visibility','hidden')); tip.style.opacity = 0; };
  hit.addEventListener('mousemove', move); hit.addEventListener('mouseleave', leave);
  hit.addEventListener('touchstart', move, {passive:true}); hit.addEventListener('touchmove', move, {passive:true}); hit.addEventListener('touchend', leave);
}
draw(); new ResizeObserver(draw).observe(box);
</script></body></html>
"""


def build_chart_html(labels, series, **options):
    """
    labels : x labels, one per point
    series : [{"name": str, "values": [floats], "color": "#hex", "dashed": bool}]
    options: area=True, percent=True (values are 0..1 and shown as %),
             scale=100 (multiplier when percent), unit="", ymin, ymax,
             xtitle="", tipPrefix="", notes=[...one html string per point...]
    """
    cfg = {"labels": [str(x) for x in labels], "series": series}
    cfg.update(options)
    return _TEMPLATE.replace("__CFG__", json.dumps(cfg).replace("</", "<\\/"))


def render_line_chart(labels, series, height=320, **options):
    import streamlit.components.v1 as components

    components.html(build_chart_html(labels, series, **options), height=height, scrolling=False)
