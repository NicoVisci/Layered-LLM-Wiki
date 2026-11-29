# Intentions

This file records why this project exists, what it must prove, and the open points.
It is a working document. It is not part of the documentation model in
[ADR-000](docs/decisions/ADR-000-documentation-model.md).

## 1. Terms

This file uses each term with one meaning only.

| Term | Meaning |
| --- | --- |
| Wiki | The set of linked Markdown pages that describes the current system. |
| Schema | The kinds of page, the layers, the permitted links and the rules L1 to L11. In knowledge-graph terms, the ontology. |
| Graph | The pages and links of one wiki. In knowledge-graph terms, the instance data. |
| Check | A closed-world validation of the graph against the schema. A missing required link is an error. |
| Context | The set of pages and code that an agent receives for one task. |
| Query | A request to the graph that returns a context, for example "the context for a use case". |
| Precision | The part of a context that the task needs. Low precision is pollution. |
| Recall | The part of the needed information that the context contains. Low recall is lost information. |
| Maintainer agent | The agent that keeps the wiki equal to the code and drafts changes to the wiki. |
| Analyst agent | The agent that writes specifications and plans. It reads the wiki. |
| Coding agent | The agent that writes code. It reads the wiki. |
| Spec-driven tool | A tool that manages changes as specifications for agents, for example OpenSpec or Spec Kit. |

## 2. Origin

- The author worked for 6 months on an enterprise project. Agents did all the steps of
  the process. The team used OpenSpec and Spec Kit.
- The main pain: to give each agent the correct context, without pollution and without
  lost information.
- A second pain: the documentation was an unstructured wiki. It had no standard model
  and no view of the whole system. People and agents could not navigate it.
- The layered wiki did not exist during the project. It is the answer that the author
  designed after the project.

Consequence: the project is evidence for the problem. It is not evidence for the
solution.

## 3. Goal

- Target: an enterprise team first. Then the whole company, if the team validates the
  process.
- Value: a tool that people adopt willingly.
- Readers: people and agents. The wiki must be readable by people and usable by agents.

## 4. Central hypothesis

> Traceability and recorded rationale help people and agents change a system. Teams
> abandon them because the maintenance costs too much. If an agent does the maintenance
> and a check keeps the result correct, the benefit becomes affordable. A query on the
> graph then gives each agent a context with high precision and high recall.

Nobody has tested this hypothesis. It is the contribution of this project.

## 5. Intended architecture

```
Spec-driven tool (OpenSpec / Spec Kit)       manages changes
        |  reads context from, applies deltas to
        v
Layered wiki (graph of the current intent)   this project
        |  served by
        v
Query API / MCP server                       context_for(task), impact_of(change)
        |  used by
        v
Maintainer agent, analyst agent, coding agent
```

- This project does not replace a spec-driven tool. It adds to it.
- Agents do not read the whole wiki. They receive the result of a query.
- People review the changes to the inner layers (0 to 2) and to edge pages. People do
  not write front matter. The maintainer agent writes it.

## 6. Position in the existing ecosystem

### Adopted from existing practice

These parts are not new. The documentation must name each source.

| Element of the model | Source |
| --- | --- |
| Domain, application, adapters, drivers | Hexagonal architecture (Cockburn), Clean Architecture (Martin). Deviation: ports are in the adapters layer, a port page has no separate implementation page, and links in the solution space go up. See OP-01. |
| Entities, rules, problem space and solution space | Domain-Driven Design (Evans) |
| Personas, use cases | Cockburn use cases, UML actors |
| Requirement statements | EARS (Mavin) |
| Scenarios | Quality attribute scenarios (SEI, Bass et al.), ISO/IEC 25010 |
| Decisions | ADR (Nygard), MADR |
| Typed links checked by a tool | Requirements traceability: sphinx-needs, StrictDoc, Doorstop, OpenFastTrace |
| Layers with a table of permitted relations | ArchiMate |
| Typed wiki pages that a query can read | Semantic MediaWiki, Obsidian Dataview |
| One fact on one page | Zettelkasten, atomic notes |
| The set of content types | arc42 |
| A catalog of components with kinds and relations | Backstage, C4 and Structurizr |
| Change folders (ADR-001) | OpenSpec, Kiro, Spec Kit |
| A wiki that an LLM maintains | Karpathy, LLM Wiki |
| Edge pages that connect many nodes | Reified n-ary relations (W3C note) |
| Checks L1 to L11 | The same role as SHACL shapes (closed world), not OWL (open world) |

### The gap

Each source above covers one part. No known tool combines:

- a model of the intent of the current system,
- maintained and read by agents,
- checked against a schema in the continuous integration,
- connected to the code,
- with queries that return a context for one task.

## 7. Status of the evidence

| Claim | Evidence | Strength |
| --- | --- | --- |
| Documentation becomes out of date | Aghajani et al., ICSE 2019 | Strong |
| The rationale of design decisions is lost | Jansen and Bosch, 2005 | Moderate |
| Traceability helps maintenance | Mader and Egyed, EMSE 2015: about 24% faster, about 50% more correct solutions | Fairly strong |
| Traceability is abandoned because of its cost | Traceability research, "Grand Challenges of Traceability" | Strong |
| Agents work better with written context | Gloaguen et al. 2026: no gain, more than 20% more cost. Other study: about 29% less runtime | Weak, contradictory |
| Voluntary adoption depends on usefulness, ease of use, compatibility, complexity, trialability, observability | Technology Acceptance Model (Davis, 1989), Diffusion of Innovations (Rogers) | Strong |
| Clean Architecture, Hexagonal architecture and DDD are correct | Wide adoption and practitioner experience. Few controlled studies. | Weak to moderate |

Two consequences:

- The expert models are a source of vocabulary and of separations. They are not
  evidence that a layered documentation model works. They are about code, not about
  documentation.
- More context can make an agent worse. The value must come from a small and correct
  context, not from the whole wiki.

## 8. Principles

1. Keep a structure of the schema only if a query needs it.
2. Each part of the schema must name its source, or state that it is new.
3. People never write front matter. The maintainer agent writes it. People review.
4. Layers 3 and 4 repeat the code. Anchor their pages to code symbols, or generate them
   from the code.
5. Adoption is incremental. A team can start with a subset of the rules.
6. The project must be compatible with OpenSpec and Spec Kit.

## 9. Open points

| ID | Open point | Context | Next step |
| --- | --- | --- | --- |
| OP-01 | Do the layers have a function in the wiki? | In code, a layer controls coupling. A Markdown link creates no coupling, so the argument of stability does not transfer. Layers can still give a direction to queries (upward for impact, downward for context). Decided in part (2026-11-29): ports are in layer 3 with the adapters, and links in the solution space go up, from the use cases to the drivers. A port page also describes its implementation and links directly to its drivers; the kind `adapter` is removed. Reason: the wiki is not code and does not show the decoupling of the code. This is a deviation from hexagonal architecture, recorded in ADR-000. | Decide after OP-08. Keep the layers only if queries need them. |
| OP-02 | Are personas a layer? | Reference models (Hexagonal, Clean Architecture, UML, C4, arc42) put actors outside the system, not in a layer. Hexagonal and C4 put people and external systems in the same category. In the example wiki, no node page links to a persona. Only requirement front matter does. | Option A: keep layer 1, add a primary actor link from each use case (Cockburn), separate `role` (layer 0) from `persona`. Option B: actors become a context category outside the layers. Decide after OP-08. |
| OP-03 | What is the correct size of a page? | "One fact on one page" prevents copies. It also makes very small pages that are hard to read. No evidence gives an optimum. | Test the option to keep a rule as a section of its entity page. |
| OP-04 | Which rules are necessary? | 11 rules and 17 kinds are a cost to learn. Complexity reduces adoption. | Remove each rule that no query needs. Arrange the rest as levels of adoption. |
| OP-05 | How does the wiki connect to OpenSpec and Spec Kit? | OpenSpec keeps current specifications as flat documents and applies deltas. Spec Kit keeps one folder for each feature. ADR-001 is very similar to OpenSpec. | Define the integration before more work on ADR-001. |
| OP-06 | What failed in OpenSpec and Spec Kit? | Not answered yet. Possible causes: too much context, missing cross-cutting rules, information spread across feature folders, out-of-date specifications. Each cause points to a different part of the schema. | The author answers. |
| OP-07 | Where is the schema stored? | Done in part. The schema is in `schema/layered-wiki.json` (JSON, because the script uses the Python standard library only). The script and the view read it. The checks L4, L6 and L8 to L11 do not use it yet. | Make the checks a generic engine that reads the schema. |
| OP-08 | Which queries do the agents need? | The schema must come from the queries. | List 3 to 5 queries for each agent: maintainer, analyst, coding. |
| OP-09 | How to prove the value? | The project history of 6 months is available. | Replay 20 to 40 past changes. Compare the context from (a) the spec-driven tool, (b) vector search, (c) graph queries. Measure precision, recall and tokens. Then replay a subset with an agent and compare the results. |
| OP-10 | Export to standard formats | Done in part. `build/graph.json` uses the node-link format of NetworkX and D3. It is the input of the view, and later of the queries. JSON-LD is not done. JSON-LD makes SPARQL and SHACL tools usable. | Add a JSON-LD export when a tool needs it. |
| OP-11 | How to measure the LLM checks? | ADR-000 has an LLM pass for contradictions and missing domain terms. Its value is unknown. | Define a measure before the LLM pass becomes part of the continuous integration. |
| OP-12 | The term "edge page" | It is correct in graph terms. Users of traceability tools say "item" or "need". | Explain the term in the documentation. |

## 10. Order of work

1. OP-08: list the queries.
2. OP-04, OP-01, OP-02: reduce the schema to what the queries need.
3. Build the query API, then an MCP server, on `tools/wiki_graph.py`.
4. OP-09: run the replay benchmark.
5. OP-05: define the integration with OpenSpec.
6. Pilot with a second team, with a subset of the rules.

## 11. References

- Mader, Egyed. Do developers benefit from requirements traceability when evolving and
  maintaining a software system? Empirical Software Engineering 20(2), 2015.
  https://research.jku.at/en/publications/do-developers-benefit-from-requirements-traceability-when-evolvin/
- Antoniol et al. Grand Challenges of Traceability: The Next Ten Years. 2017.
  https://arxiv.org/pdf/1710.03129
- Aghajani et al. Software Documentation Issues Unveiled. ICSE 2019.
  https://2019.icse-conferences.org/details/icse-2019-Technical-Papers/49/Software-Documentation-Issues-Unveiled
- Gloaguen et al. Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for
  Coding Agents? 2026. https://arxiv.org/abs/2602.11988
- On the Impact of AGENTS.md Files on the Efficiency of AI Coding Agents. 2026.
  https://arxiv.org/html/2601.20404
- Ozkan, Babur, van den Brand. Domain-Driven Design in Software Development: A
  Systematic Literature Review. https://arxiv.org/abs/2310.01905
- Jansen, Bosch. Software Architecture as a Set of Architectural Design Decisions.
  WICSA 2005.
- Davis. Perceived Usefulness, Perceived Ease of Use, and User Acceptance of
  Information Technology. MIS Quarterly, 1989.
- Rogers. Diffusion of Innovations.
- Karpathy. LLM Wiki. https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
