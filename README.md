# Layered-LLM-Wiki

A documentation method for software projects. The documentation is a wiki of linked
Markdown pages based on [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f), 
a documentation pattern from [Andrej Karpathy](https://karpathy.ai/). 
As in Karpathy's vision, an LLM agent handles maintenance. 
With my extension, a script checks the links between the layers.

- Each node page is in one layer, from the domain (layer 0) to the drivers (layer 4).
- Requirements, scenarios and decisions (ADRs) are edge pages. Each edge page connects
  nodes across layers.
- Requirements stay in the problem space (layers 0 to 2). Decisions stay in the solution
  space (layers 2 to 4). Use cases in layer 2 join the two spaces. Links go down to the
  domain in the problem space, and up to the drivers in the solution space.

## Contents

| Path | Content |
| --- | --- |
| [docs/decisions/ADR-000-documentation-model.md](docs/decisions/ADR-000-documentation-model.md) | The structure of the wiki: layers, nodes, edges, links and checks. |
| [docs/decisions/ADR-001-change-folders.md](docs/decisions/ADR-001-change-folders.md) | The workflow for changes to the wiki. |
| [INTENTIONS.md](INTENTIONS.md) | Why the project exists, the evidence, and the open points. |
| [schema/layered-wiki.json](schema/layered-wiki.json) | The schema: layers, node kinds, edge kinds and their links. |
| [examples/sale-service/docs/wiki/](examples/sale-service/docs/wiki/) | An example wiki for a sale service. |
| [tools/wiki_graph.py](tools/wiki_graph.py) | Builds the graph of a wiki as JSON, and the view of the graph as HTML. |
| [tools/graph_template.html](tools/graph_template.html) | The template of the view. |

## Build and view a wiki

```bash
python3 tools/wiki_graph.py build examples/sale-service/docs/wiki   # -> build/graph.json
python3 tools/wiki_graph.py view build/graph.json                   # -> build/wiki-graph.html
```

Open `build/wiki-graph.html` in a browser. The script needs Python 3 only. The page
needs no network.

The build runs in two steps:

```
wiki pages + schema/layered-wiki.json --build--> build/graph.json --view--> build/wiki-graph.html
```

### The schema

[schema/layered-wiki.json](schema/layered-wiki.json) is the only store of the model of
[ADR-000](docs/decisions/ADR-000-documentation-model.md). The script and the view read
it. To change the model, change this file only. `build --schema <file>` uses a
different schema.

### The graph file

`build/graph.json` uses the node-link format of NetworkX and D3. Other tools can read it
without this script, for example:

```python
import json, networkx as nx
g = nx.node_link_graph(json.load(open("build/graph.json")), edges="links")
```

| Part | Content |
| --- | --- |
| `graph` | `format`, `formatVersion`, `wiki`, the full `schema`, and the `problems`. |
| `nodes` | One item for each page. `category` is `node` (a node page, with its `layer`) or `edge` (an edge page). |
| `links` | One item for each link. `relation` is `structural` (body of a node page), `member` (front matter of an edge page, with its `field`) or `cites` (an edge page cites an edge page). |

Each problem has a `rule`, a `page` and a `message`. The script checks these rules of
ADR-000 now: L1 (known kind), L2 (link target exists), L3 (layer direction), L5 (only the
category of a member or a citation) and L7 (a node page does not link to an edge page).
The other rules are declared in the schema, but the script does not check them yet. A
problem does not stop the build.

- Each layer is a horizontal lane. The domain is at the bottom.
- Each edge is a vertical lane across the layers of its pages.
- The left panel shows or hides layers and kinds of link.
- The right panel shows or hides the vertical lanes. A click on a title selects the
  edge and shows its pages and links.
