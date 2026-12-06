import html

try:
    import graphviz
except ImportError:
    graphviz = None


def state_label(state):
    items = sorted(state)
    return ", ".join(items) if items else "EMPTY"


def _fmt_card(lbl, role, info, algo_upper):
    items = lbl.split(", ")
    if len(items) > 4:
        body = ", ".join(items[:4]) + f" (+{len(items) - 4} more)"
    else:
        body = lbl

    safe_body = html.escape(body)
    g = info.get("g", 0)
    h = info.get("h", 0)
    f = info.get("f", g)
    depth = info.get("depth")

    if algo_upper == "A*":
        metric_line = f"g: {g}m | h: {h}m | f: {f}m"
    elif algo_upper == "UCS":
        metric_line = f"cost (g): {g} min"
    else:
        if depth is not None:
            metric_line = f"depth: {depth} | cost: {g} min"
        else:
            metric_line = f"cost: {g} min"

    return (
        f'<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="1" CELLPADDING="2">'
        f'<TR><TD><B><FONT POINT-SIZE="9">{role}</FONT></B></TD></TR>'
        f'<TR><TD><FONT POINT-SIZE="10">{safe_body}</FONT></TD></TR>'
        f'<TR><TD><FONT POINT-SIZE="8" COLOR="#CBD5E1">{metric_line}</FONT></TD></TR>'
        f'</TABLE>>'
    )


def build_search_tree(edges, win_edges, start_lbl, goal_lbl, node_info, algo):
    if graphviz is None:
        return None

    algo_upper = str(algo).upper()

    win_set = {(u, v) for u, v in win_edges}

    winning = [
        edge for edge in edges
        if (edge[0], edge[1]) in win_set
    ]

    other = [
        edge for edge in edges
        if (edge[0], edge[1]) not in win_set
    ]

    edges = winning + other[:max(0, 150 - len(winning))]

    dot = graphviz.Digraph(
        name=f"{algo_upper}_Search_Tree"
    )

    dot.attr(
        rankdir="TB",
        bgcolor="#0F172A",
        pad="0.3",
        nodesep="0.35",
        ranksep="0.55",
        fontname="Arial",
    )

    dot.attr(
        "node",
        shape="box",
        style="rounded,filled",
        fontname="Arial",
        fontcolor="#F8FAFC",
        penwidth="1.5",
    )

    dot.attr(
        "edge",
        fontname="Arial",
        fontsize="9",
        fontcolor="#94A3B8",
        color="#475569",
    )

    win_nodes = {start_lbl}

    for u, v in win_set:
        win_nodes.add(u)
        win_nodes.add(v)

    all_nodes = {start_lbl}

    for u, v, _ in edges:
        all_nodes.add(u)
        all_nodes.add(v)

    if goal_lbl:
        all_nodes.add(goal_lbl)

    node_ids = {
        lbl: f"n{idx}"
        for idx, lbl in enumerate(sorted(all_nodes))
    }

    for lbl in sorted(all_nodes):
        nid = node_ids[lbl]
        info = node_info.get(lbl, {})

        if lbl == goal_lbl:
            role = "GOAL REACHED"
            fill = "#15803D"
            border = "#4ADE80"

        elif lbl == start_lbl:
            role = "START FRIDGE"
            fill = "#1D4ED8"
            border = "#60A5FA"

        elif lbl in win_nodes:
            role = "SOLUTION STEP"
            fill = "#0F766E"
            border = "#2DD4BF"

        else:
            role = "EXPLORED"
            fill = "#1E293B"
            border = "#475569"

        dot.node(
            nid,
            label=_fmt_card(lbl, role, info, algo_upper),
            fillcolor=fill,
            color=border,
        )

    for u, v, action_lbl in edges:
        is_win = (u, v) in win_set

        dot.edge(
            node_ids[u],
            node_ids[v],
            label=f" {action_lbl} ",
            color="#4ADE80" if is_win else "#475569",
            fontcolor="#4ADE80" if is_win else "#94A3B8",
            penwidth="2.4" if is_win else "1.1",
        )

    return dot