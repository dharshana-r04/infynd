def compile_workflow_preview(agent_config: dict) -> dict:
    graph_nodes = []
    for idx, node in enumerate(agent_config.get("nodes", []), start=1):
        graph_nodes.append(
            {
                "id": node,
                "label": node.replace("_", " ").title(),
                "position": {"x": 220 * idx, "y": 120},
            }
        )
    graph_edges = [
        {"id": f"e-{a}-{b}", "source": a, "target": b}
        for a, b in agent_config.get("edges", [])
    ]
    return {"nodes": graph_nodes, "edges": graph_edges}
