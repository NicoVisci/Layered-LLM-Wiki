#!/usr/bin/env python3
"""Build the graph of a layered wiki (ADR-000) and draw it.

Usage:
  python3 tools/wiki_graph.py build <wiki-dir> [--schema FILE] [--out FILE]
  python3 tools/wiki_graph.py view <graph.json> [--out FILE]

build  Reads the pages of a wiki and the schema. Writes the graph as JSON in the
       node-link format of NetworkX and D3 (default: build/graph.json).
view   Reads a graph JSON file. Writes the view of the graph as one HTML file
       (default: build/wiki-graph.html).

The script needs Python 3 only.
"""

import argparse
import json
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
DEFAULT_SCHEMA = TOOLS.parent / "schema" / "layered-wiki.json"
TEMPLATE = TOOLS / "graph_template.html"
GRAPH_FORMAT, GRAPH_FORMAT_VERSION = "layered-wiki-graph", 1

LINK = re.compile(r"\[[^\]]*\]\(([^)\s#]+\.md)(?:#[^)]*)?\)")


# ---- Schema ------------------------------------------------------------------------------

class Schema:
    """The documentation model, read from a JSON file (schema/layered-wiki.json)."""

    def __init__(self, data, source):
        def fail(message):
            sys.exit(f"{source}: not a valid schema: {message}")

        try:
            layers, edge_kinds = data["layers"], data["edgeKinds"]
            if [layer["rank"] for layer in layers] != list(range(len(layers))):
                fail("the layer ranks must be 0, 1, 2 ... in this order")
            kinds = [kind for layer in layers for kind in layer["kinds"]]
            if len(kinds) != len(set(kinds)):
                fail("a node kind is in more than one layer")
            self.layer_of = {kind: layer["rank"] for layer in layers for kind in layer["kinds"]}
            self.edge_kinds = {spec["kind"]: spec for spec in edge_kinds}
            if set(self.layer_of) & set(self.edge_kinds):
                fail("a kind is both a node kind and an edge kind")
            for spec in edge_kinds:
                if any("field" not in m for m in spec["members"]) or "field" not in spec["cites"]:
                    fail(f"the edge kind {spec['kind']!r} has a member or a citation without 'field'")
            self.spaces = []
            for space in data["spaces"]:
                if space["direction"] not in ("up", "down"):
                    fail(f"the direction of the space {space['id']!r} must be 'up' or 'down'")
                self.spaces.append((set(space["layers"]), space["direction"]))
        except (KeyError, TypeError) as error:
            fail(f"missing or wrong field {error}")
        self.data = data

    @classmethod
    def load(cls, path):
        try:
            return cls(json.loads(Path(path).read_text(encoding="utf-8")), path)
        except (OSError, json.JSONDecodeError) as error:
            sys.exit(f"{path}: cannot read the schema: {error}")

    def is_node(self, kind):
        return kind in self.layer_of

    def is_edge(self, kind):
        return kind in self.edge_kinds

    def link_permitted(self, source_layer, target_layer):
        """A structural link stays in its layer, or goes in the direction of a space that
        contains both layers (L3). Thus a link from the solution space to layers 0 and 1
        is not permitted: the use cases join the two spaces."""
        if source_layer == target_layer:
            return True
        return any(source_layer in layers and target_layer in layers
                   and (target_layer > source_layer if direction == "up" else target_layer < source_layer)
                   for layers, direction in self.spaces)


# ---- Pages -------------------------------------------------------------------------------

def parse_front_matter(text):
    """Return (fields, body). Supports scalars, [a, b] lists and '- item' lists."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end < 0:
        return {}, text
    fields, key = {}, None
    for line in text[4:end].splitlines():
        if line.lstrip().startswith("- ") and key:
            fields[key].append(line.lstrip()[2:].strip().strip("\"'"))
            continue
        if ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        if value.startswith("[") and value.endswith("]"):
            fields[key] = [v.strip().strip("\"'") for v in value[1:-1].split(",") if v.strip()]
        elif value == "":
            fields[key] = []
        else:
            fields[key] = value.strip("\"'")
    return fields, text[end + 4:]


def as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def page_id(path, root):
    return path.relative_to(root).with_suffix("").as_posix()


def resolve(source, target, root):
    """Return the page id of a relative link, or None if it leaves the wiki."""
    path = (source.parent / target).resolve()
    try:
        return page_id(path, root)
    except ValueError:
        return None


# ---- Graph -------------------------------------------------------------------------------

def build_graph(root, schema, label=None):
    """Read the wiki at root. Return the graph in the node-link format."""
    root = root.resolve()
    pages, problems = {}, []

    def problem(rule, page, message):
        problems.append({"rule": rule, "page": page, "message": message})

    for path in sorted(root.rglob("*.md")):
        fields, body = parse_front_matter(path.read_text(encoding="utf-8"))
        pid, kind = page_id(path, root), fields.get("kind")
        if not (schema.is_node(kind) or schema.is_edge(kind)):
            if path.name != "index.md":
                problem("L1", pid, f"unknown kind {kind!r}")
            continue
        title = next((l[2:].strip() for l in body.splitlines() if l.startswith("# ")), path.stem)
        pages[pid] = (path, fields, body, title)

    nodes, links, seen = [], [], set()

    def link(source, target, relation, **attributes):
        if (source, target, relation) not in seen:
            seen.add((source, target, relation))
            links.append({"source": source, "target": target, "relation": relation, **attributes})

    for pid, (path, fields, body, title) in pages.items():
        kind = fields["kind"]
        page = {"id": pid, "path": path.relative_to(root).as_posix(), "title": title, "kind": kind,
                "module": fields.get("module", ""), "status": fields.get("status", "")}
        nodes.append(page)

        # An edge page: its members and its citations are in the front matter.
        if schema.is_edge(kind):
            page["category"] = "edge"
            spec = schema.edge_kinds[kind]
            for member in spec["members"]:
                for target in as_list(fields.get(member["field"])):
                    tid = resolve(path, target, root)
                    if tid not in pages:
                        problem("L2", pid, f"member page {target} is missing")
                    elif not schema.is_node(pages[tid][1]["kind"]):
                        problem("L5", pid, f"member {tid} is an edge page")
                    else:
                        link(pid, tid, "member", field=member["field"])
            for target in as_list(fields.get(spec["cites"]["field"])):
                tid = resolve(path, target, root)
                if tid not in pages:
                    problem("L2", pid, f"cited page {target} is missing")
                elif not schema.is_edge(pages[tid][1]["kind"]):
                    problem("L5", pid, f"cited page {tid} is a node page")
                else:
                    link(pid, tid, "cites", field=spec["cites"]["field"])
            continue

        # A node page: its structural links are in the body.
        page["category"] = "node"
        page["layer"] = schema.layer_of[kind]
        for target in dict.fromkeys(LINK.findall(body)):
            tid = resolve(path, target, root)
            if tid not in pages:
                problem("L2", pid, f"link {target} is missing")
                continue
            target_kind = pages[tid][1]["kind"]
            if schema.is_edge(target_kind):
                problem("L7", pid, f"link to the edge page {tid} is not permitted")
                continue
            violation = not schema.link_permitted(page["layer"], schema.layer_of[target_kind])
            if violation:
                problem("L3", pid, f"link to {tid} goes against the direction of the layers")
            link(pid, tid, "structural", violation=violation)

    return {
        "directed": True,
        "multigraph": False,
        "graph": {
            "format": GRAPH_FORMAT,
            "formatVersion": GRAPH_FORMAT_VERSION,
            "wiki": label or root.name,
            "schema": schema.data,
            "problems": problems,
        },
        "nodes": nodes,
        "links": links,
    }


def summary(graph):
    count = lambda category: sum(1 for n in graph["nodes"] if n["category"] == category)
    return (f"{count('node')} node pages, {count('edge')} edge pages, {len(graph['links'])} links, "
            f"{len(graph['graph']['problems'])} problems")


def write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


# ---- Commands ----------------------------------------------------------------------------

def cmd_build(args):
    root = Path(args.wiki)
    if not root.is_dir():
        sys.exit(f"{root}: not a directory")
    graph = build_graph(root, Schema.load(args.schema), label=Path(args.wiki).as_posix())
    write(args.out, json.dumps(graph, ensure_ascii=False, indent=2) + "\n")
    print(f"{summary(graph)} -> {args.out}")
    for p in graph["graph"]["problems"]:
        print(f"  {p['rule']} {p['page']}: {p['message']}")


def cmd_view(args):
    try:
        graph = json.loads(Path(args.graph).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        sys.exit(f"{args.graph}: cannot read the graph: {error}")
    meta = graph.get("graph", {})
    if meta.get("format") != GRAPH_FORMAT or meta.get("formatVersion") != GRAPH_FORMAT_VERSION:
        sys.exit(f"{args.graph}: not a {GRAPH_FORMAT} file of version {GRAPH_FORMAT_VERSION}")
    data = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    write(args.out, TEMPLATE.read_text(encoding="utf-8").replace("__GRAPH_DATA__", data))
    print(f"{summary(graph)} -> {args.out}")


def main(argv):
    parser = argparse.ArgumentParser(description="Build and draw the graph of a layered wiki.")
    commands = parser.add_subparsers(dest="command", required=True)

    build = commands.add_parser("build", help="read a wiki and write its graph as JSON")
    build.add_argument("wiki", help="the directory of the wiki")
    build.add_argument("--schema", default=DEFAULT_SCHEMA, help="the schema file (default: %(default)s)")
    build.add_argument("--out", default="build/graph.json", help="the graph file (default: %(default)s)")
    build.set_defaults(run=cmd_build)

    view = commands.add_parser("view", help="read a graph JSON file and write its view as HTML")
    view.add_argument("graph", help="the graph file")
    view.add_argument("--out", default="build/wiki-graph.html", help="the HTML file (default: %(default)s)")
    view.set_defaults(run=cmd_view)

    args = parser.parse_args(argv)
    args.run(args)


if __name__ == "__main__":
    main(sys.argv[1:])
