from theme import NODE_H, NODE_W_MIN, CHAR_W, NODE_PAD, H_GAP, V_GAP, MARG_X, MARG_Y

def node_width(subset) -> int:
    label = f"sub:{subset or '[]'}"
    return max(NODE_W_MIN, len(label) * CHAR_W + NODE_PAD * 2)

def build_tree(nums: list, target: int):
    nodes    = {}
    children = {}
    states   = []
    results  = []
    _id      = [0]

    def new_id():
        _id[0] += 1
        return _id[0]

    def dfs(index, cur_sum, subset, parent_id, depth):
        nid = new_id()
        node = dict(
            id=nid, parent_id=parent_id,
            index=index, current_sum=cur_sum,
            subset=list(subset), depth=depth,
            hit=None, x=0, y=0, col=0.0, w=NODE_W_MIN,
        )
        nodes[nid]    = node
        children[nid] = []
        if parent_id is not None:
            children[parent_id].append(nid)

        states.append({"action": "visit", "node": node, "results": list(results)})

        if index == len(nums):
            if cur_sum == target:
                results.append(list(subset))
                node["hit"] = True
                states.append({"action": "found", "node": node, "results": list(results)})
            else:
                node["hit"] = False
                states.append({"action": "miss", "node": node, "results": list(results)})
            return

        subset.append(nums[index])
        dfs(index + 1, cur_sum + nums[index], subset, nid, depth + 1)
        subset.pop()

        dfs(index + 1, cur_sum, subset, nid, depth + 1)

    dfs(0, 0, [], None, 0)

    leaf_idx = [0]

    def assign_col(nid):
        if not children[nid]:
            nodes[nid]["col"] = float(leaf_idx[0])
            leaf_idx[0] += 1
        else:
            for c in children[nid]:
                assign_col(c)
            cols = [nodes[c]["col"] for c in children[nid]]
            nodes[nid]["col"] = (min(cols) + max(cols)) / 2.0

    assign_col(1)

    for node in nodes.values():
        node["w"] = node_width(node["subset"])

    col_step = max(n["w"] for n in nodes.values()) + H_GAP

    for node in nodes.values():
        node["x"] = int(MARG_X + node["col"] * col_step)
        node["y"] = int(MARG_Y + node["depth"] * (NODE_H + V_GAP))

    max_col   = max(n["col"]   for n in nodes.values())
    max_depth = max(n["depth"] for n in nodes.values())
    canvas_w  = int(MARG_X * 2 + (max_col + 1) * col_step)
    canvas_h  = int(MARG_Y * 2 + (max_depth + 1) * (NODE_H + V_GAP))

    return nodes, children, states, canvas_w, canvas_h
