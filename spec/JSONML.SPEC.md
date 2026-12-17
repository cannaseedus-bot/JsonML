# JsonML Bot Grammar Specification (v1.1)

## 1. Scope

Defines a JSONL program format for pattern-matched dispatch over a session
store and relational triple store, with typed transforms, gated mutations,
UI component emission, math and graph domains, weighted edges, and external
tool invocation.

## 2. Program format

JSON Lines (one JSON object per line). Lines are `@category`, `@domain`,
`@term`/`@class`, `@route` declarations, or raw triples. Loaded in order;
`@category` order determines tie-breaking on equal match specificity.

## 3. Evaluation

Request → match `@category` by `@pattern` plus `@that`/`@topic` axes →
evaluate `@template` node sequence → emit concatenated result. Most-pinned
match wins; ties use declaration order.

## 4. Value domains

- string, number, bool
- `Term[]` from `@select`
- `Bool` from `@uniq`
- `MutateResult { count: number }` from relational mutations
- `Ast` from parser tools
- `Component` from `@component`
- `Path[]` / number from graph tools

## 5. Stores

Session, relational, and graph views are distinct interfaces over declared
state. The graph view is a queryable subgraph of the relational store;
conversation predicates (`follows`, `responds_to`, `topic_at`) are declared
in that same store.

## 6. Boolean domains

`@uniq` is existential, `@if` is comparison or presence, and `@assert` is
structural. `@assert` is the only boolean that aborts; other false results
remain values or branch to `@else`.

## 7. Relational semantics

`is_a(X,C)` is non-transitive instance classification. `subclass_of(C1,C2)`
is transitive. `has_type(X,C)` is derived by fixpoint over
`is_a ∘ subclass_of*`. Multi-pattern `@select`/`@uniq` joins share bindings
within one call.

## 8. Mutation contract

Every mutation returns `MutateResult { count }`. Assertions require declared
terms/classes. Retractions require the target to exist; absent and repeated
retractions abort. Bulk retractions abort when the count is zero.

## 9. Transform layer

`@filter` is a typed unary pipeline; `@map` applies it element-wise;
`@reduce` and `@accumulate` use binary operations with explicit seeds;
`@for` is a scoped, statically bounded comprehension.

## 10. `as_is`

`as_is` has three meanings: identity transform in `@filter`/`@map`, an
invalid predicate under `@uniq`, and component metadata that emits
`post_processing: false`. Component metadata does not bypass `@assert`.

## 11. UI layer

`@component` resolves a known component with props and child nodes.
`@token` resolves a dotted design-token path. `@assert` gates emission.

## 12. Tool boundary

`@invoke` is the only route to external engines. Tool results are typed by
declared signatures. `@ast` is a first-class parser result. Domain tools own
truth for their domain; grammar nodes own routing, gating, and history.

## 13. Errors

Spec errors cover malformed nodes, wrong shapes, cross-store access, unknown
routes/tools/components/tokens, and type mismatches. Aborts cover failed
assertions and mutation preconditions. A soft miss is a false `@if` or
`@uniq` result.

## 14. Fixture

`examples/examples.jsonl` is the executable contract. It contains 70 unique
rows in this checkout. Each row supplies `input` and one expected outcome;
`context` supplies session variables and `after` chains a prior input.

## 15. Weighted graphs and ambiguity

Triples may carry a `weight` (default `1.0`). `graph.shortest_path` returns
the minimum-cost path; `graph.entropy` computes Shannon entropy over
normalized inverse-cost candidates. An entropy threshold can route resolution
or clarification. Curvature, metric type, and embedding geometry belong to
the tool producing weights, not to grammar.

## 16. Semantic coordinate frame (XYZ)

- X = `@pattern`, incoming intent
- Y = `@topic`, active semantic domain
- Z = `@that`, previous response context

Axes are semantic coordinates, never UI component aliases. The Chat DAG
extends Z into persistent conversational relationships while `@that` remains
the immediate-match string. The Pattern/Category/Template embedding triangle
is a separate scoring representation and may affect routing only through an
explicit scoring `@invoke` and `@if` gate. Phase transitions preserve DAG and
`@accumulate` history.

## 17. Math domain

`math.parse` produces an `@ast`; `math.derive`, `math.integrate`,
`math.solve`, and `math.evaluate` consume it; `math.assert` gates validity.
K'UHUL phase names (`Pop` through `Xul`) label stages and are not implicit
control flow. Semantic pressure is diagnostic history, never a branch value.

## 18. Graph/DAG domain

`@domain` declares graph predicates and permitted traversal nodes.
`@for`/`@accumulate` require finite static bounds. Convergence is gated by
`@assert {@invoke {tool: "graph.converged", ...}}`. The relational store is
the graph: terms/classes are nodes, triples are edges, and traversal uses
`@select`/`@uniq`.

## 19. Model replay tags (`<embed>`, `<model>`)

`<embed> {input, model}` produces a `Vector` through the `gemma2` embedding
domain. It is deterministic and replayable for the same input, so no gate is
required; the vector may feed `graph.cosine`, edge weights, or explicit
scoring inputs.

`<model> {input, model, seed?}` produces a string through the `llm` domain.
With a seed it is replayable; without a seed it is non-deterministic and must
pass an `@assert` gate before emission. A model completion is a claim, not an
implicit fact.

Both tags are domain-declared tools, not new implicit node authorities. A
`Vector` consumed by a string operation, or a model string consumed by
`graph.cosine`, is a spec error. The fixture's `expect_deterministic` field
records this boundary for replay validation.

