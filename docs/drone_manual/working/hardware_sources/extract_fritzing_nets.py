"""Read-only extraction of externally connected Fritzing breadboard/schematic nets.

drone.fz and part.*.fzp are unmodified copies from main/drone.fzz.
Wire endpoints are joined; part-internal power rails are not inferred.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

base = Path(__file__).resolve().parent
root = ET.parse(base / "drone.fz").getroot()
parts = {}
for path in base.glob("part.*.fzp"):
    part = ET.parse(path).getroot()
    parts[part.get("moduleId")] = {
        c.get("id"): c.get("name") for c in part.findall("./connectors/connector")
    }
instances = {i.get("modelIndex"): i for i in root.findall("./instances/instance")}

def describe(node):
    index, connector = node
    inst = instances[index]
    module = inst.get("moduleIdRef")
    name = parts.get(module, {}).get(connector, connector)
    title = inst.findtext("title", "?")
    return f"{title}[{index}] {module} :: {connector}={name}"

lines = ["Source: main/drone.fzz / drone.fz. Only explicit wire connections; no inferred part buses."]
for view in ("breadboardView", "schematicView"):
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]
    def union(a, b):
        parent[find(a)] = find(b)
    for index, inst in instances.items():
        connectors = inst.findall(f"./views/{view}/connectors/connector")
        if inst.get("moduleIdRef") == "WireModuleID" and connectors:
            for c in connectors[1:]:
                union((index, connectors[0].get("connectorId")), (index, c.get("connectorId")))
        for c in connectors:
            a = (index, c.get("connectorId"))
            for conn in c.findall("./connects/connect"):
                union(a, (conn.get("modelIndex"), conn.get("connectorId")))
    nets = {}
    for node in parent:
        if instances[node[0]].get("moduleIdRef") != "WireModuleID":
            nets.setdefault(find(node), set()).add(node)
    lines += ["", view]
    for number, nodes in enumerate(sorted(nets.values(), key=lambda ns: sorted(ns)), 1):
        lines.append(f"NET {number}")
        lines.extend("  " + describe(n) for n in sorted(nodes))
    lines += ["", "INSTANCE PROPERTIES"]
    for index, inst in instances.items():
        if inst.get("moduleIdRef") != "WireModuleID":
            properties = [(p.get("name"), p.get("value")) for p in inst.findall("property")]
            lines.append(f"{index} {inst.findtext('title')} {inst.get('moduleIdRef')}: {properties}")
(base / "fritzing_nets.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
