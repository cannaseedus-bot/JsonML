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

`examples/examples.jsonl` is the executable contract. It contains 75 unique
rows in this checkout. Each row supplies `input` and one expected outcome;
`context` supplies session variables and `after` chains a prior input.

## 14.1 CI/CL runner

Replay each fixture input against the relational seed and declared category
grammar. Apply row context and run any `after` utterance first. Each row gets
fresh seed facts. Session bindings can carry forward. Compare all supplied
outcomes, including combined output and mutation checks. Run rows marked
`expect_deterministic: true` twice from equal initial state. Report unavailable
checks separately. Exit zero only if every row passes.

Append pending mismatches to `proposals.jsonl` once per fixture, case content
and failure kind. Never promote model text into an expected output. Use
`expect_assert: "pass"` with a schema gate for generated answers. The queue
contains the input and case identifier and excludes observed answers.

## 14.2 Route methods

`routes.jsonl` declares REST bindings. A REST `@route` pairs a method with
a path. Legacy declarations without either field remain symbolic. An optional
`@domain.methods` list restricts dispatch by domain id matching route kind.
LIST uses GET on collections. GET reads, POST computes or mutates, PUT
replaces and DELETE retracts. A repeated deletion leaves the same state
and reports zero changes. A category may require a positive count.

The file read string travels in a JSON object with content and UTF-8 byte
count. The proposal collection returns an array of objects. POST on the graph
selection path accepts a join body under the same selection identity.
The KPE daemon guide in `bin/REST_API.md` documents local execution.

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
A seed requests repeatable replay. Without a seed it is non-deterministic and must
pass an `@assert` gate before emission. A model completion is a claim, not an
implicit fact.

Both tags are domain-declared tools, not new implicit node authorities. A
`Vector` consumed by a string operation, or a model string consumed by
`graph.cosine`, is a spec error. The fixture's `expect_deterministic` field
records this boundary for replay validation.

### Replay conformance

The tool declarations in `gml/contracts/jsonml-replay-tools.v1.json` bind
`<embed>` to `tool://gemma2/embed` and `<model>` to `tool://llm/model`.
After the input node evaluates, both spellings lower to `@invoke`. The tag
itself grants no execution authority. The optional `cache` flag is boolean.

For a fixed input, embedding model revision and preprocessing, compare the
finite numerical vectors exactly. A cache miss supplies no evidence of a
vector. Only an explicit `graph.cosine` call compares two equal-length,
nonzero vectors. Similarity alone supplies no spatial coordinates.

`expect_deterministic` is a fixture expectation. Seed zero counts as seeded.
Compare two observations of a seeded replay and fail on disagreement. A
seed alone cannot guarantee identical fresh generations. Live session
comparison retains the sampling and version rules in `tools/replay_harness.py`.

The registered llm domain gates completions with `@assert`, including seeded
answers. Pass the actual string and requested schema to the bound assertion
handler before emission. Missing or failed assertions abort. Unseeded
fixtures check the verdict without pinning generated text.

`tools/jsonml_replay.py` checks the boundary offline with caller-supplied
handlers. Run `python -m pytest -q tools/test_jsonml_contract.py` to exercise
the five fixture cases with test doubles. The example similarity and
completion are test expectations, not measured Gemma2 or live LLM results.

## 20. Extended coordinate frame (X/Y/Z/F/P)

The semantic coordinate frame gains two evaluation dimensions and one score beyond the XYZ axes:

- **F** = `analogyFrame` — declared reasoning structure (registry fact, `@frame`)
- **P** = `trigger_phase` — which step of the structure fires (per `@example`)
- **S** = proximity score from `frame.detect` (measured, never declared)

X/Y/Z are dispatcher axes matched by the category matcher. F and P are evaluation coordinates produced by `frame.detect` and consumed by `@if` inside a template. S is the only dimension with a threshold and a gate. The dispatcher's most-pinned-wins rule is unchanged; F/P/S are evaluated inside the template, not in the matcher.

A request is located at `(X, Y, Z, F, P)` and scored S against the `@example` entries at `(F, P)`. Routing uses both: `(F, P)` selects the frame/phase; S confirms proximity is above threshold before the frame pulls.

## 21. Phase labels

Six C6 phase labels — `Pop`, `Wo`, `Yax`, `Sek`, `Ch'en`, `Xul` — are metadata on categories and folds, not control flow. `@phase` declarations attach a role and operation list to a label. `operator_pair` declares control-flow verbs that straddle two phases (the sole exception to the rule that a verb is valid in a fold iff its phase matches the fold's phase). Phase labels are coordinates on the C6 wheel; execution is always `@invoke`/`@select`/`@srai`. Phase-local verbs (`@context`, `@isolate`, `@contradicts`, etc.) are metadata assignments, not execution primitives. `graph.score(k)` is diagnostic only; it is never an implicit routing axis.

## 22. Analogy frames and FIELD-µ

`@frame` declares a reasoning structure — a coordinate, never a node. Fields: `name`, `tile`, optional `threshold`, optional `relation {A, B}`, `structure` (ordered phase list), `description`. `structure` is what `frame.detect` measures proximity to — it is an ordered list of structural signatures, not topic tokens.

`@well` binds a named well to a frame and tile. `analogyFrame` is a registry fact; `capturedAxes` is session state. These are distinct and must never be conflated. `analogyAlignment` gates on `analogyFrame`; `semanticCos` gates on `capturedAxes`. Conflict on `analogyFrame` silences the well entirely; `semanticCos` is reached only when `analogyAlignment` returns null.

`relation {A, B}` is the A:B :: C:D analogy pairing. Routing uses `structure` (phase-sequence proximity); validity uses `relation` (is the mapping preserved?). A prompt may be routed as an analogy and still fail validity if the pairing does not hold.

FIELD-µ is `field-distribution` with 8 field sub-types mapping to tiles: `data|key|ratio|total → sv-yax`; `play|coverage → sv-pop`; `gravity|gradient → sv-sek`. Center chain tile resolution: `physicsNodeToTile(node_id, band)` wins if resolved; `FIELD_TYPES[field_type]` is next; `field_type` overrides frame tile; `physicsNodeToTile` overrides both. Spec asserts they agree; conflict is a contract violation. `field_type` absent silently skips that arm.

## 23. Analogy frames as first-class coordinates

`frame.detect` is declared but not yet implemented. Registry-first order: the detector can only route to a frame that exists in the `@frame` registry. It returns `{frame, trigger_phase, score, matched_example}` and the gate is always three-arm:

- Exactly one frame above its threshold → route to that frame (`@then`)
- Two or more above threshold → conflict → dark (neither pulls; consistent with `analogyAlignment == 0`)
- None above threshold → frameless → `@else` → topic fallback (`graph.score`)

This is the same three-arm shape as `analogyAlignment` returning 1/0/null, and as the `@if` gate throughout the spec. The dispatcher is unchanged; `frame.detect` output is consumed by `@if` inside the template.

## 24. Frame trigger examples (`@example`)

`@example {frame, trigger_phase, input_shape}` declares a labeled input example for a frame. These are the reference set `frame.detect` embeds (via `<embed>`) and scores (via `graph.cosine`). Without `@example` entries, `frame.detect` can only exact-match the frame name; with them it recognizes structural intent regardless of topic tokens.

`frame.detect` aggregation: max cosine over that frame's examples; tie-break within a frame by declaration order. Returns `{frame, trigger_phase, score, matched_example}` where `matched_example` is the `input_shape` string (not an id) — consumed by `@text` for auditability ("routed because it matched 'What is the win rate of X…'").

`threshold` is a property of (frame × embedding model × example set). It must be re-calibrated when any of the three changes. The fixture's calibration-band rows pin the expected score range so calibration drift is detectable before `frame.detect` is deployed.

Phase coverage rule: every phase in `@frame.structure` must have at least one `@example` with that `trigger_phase`. Missing phases are auditable via `@select` before `frame.detect` exists.

`@example` is a registry fact, distinct from `@category`'s `@pattern` match axis. The two are different namespaces; `@example` is not matched by the dispatcher.
