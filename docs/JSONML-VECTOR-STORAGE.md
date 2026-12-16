# JsonML vector storage

The GML vector-storage contract is adopted as a JsonML-facing data contract,
not copied as a second scorer or tensor engine. The canonical schema is
`schemas/jsonml-vector-storage.v1.schema.json`.

## Mapping

| GML concept | JsonML representation |
|---|---|
| `vector://shared` | `vector://shared` URI record |
| user-specific memory | `memory://user/<key>` |
| session memory | `memory://session/<session>/<key>` |
| persistent memory | `store://persistent/<key>` |
| cheat sheet | `store://cheatsheet/<name>/<key>` |
| tile/corpus slice | `tile://<tile-id>/<key>` |
| pattern/category/template lanes | fixed three-lane `[3,256]` float32 triangle |
| source identity and digest | `record.source_uri`, `record.source_digest` |
| revision binding | `record.revision` |

URI resolution remains separate from execution. A resolved URI is not
automatically authorized, and a ranked vector is not an identity, graph edge,
truth assertion, or executable operation.

The allowed operation sequence is:

```text
encode → normalize → search/match → rank → resolve → stage → verify → commit
```

`commit` requires `ADMITTED` authority. Normal JsonML retrieval remains
read-only and may fall back deterministically when vectors are unavailable.
SCXQ2 may provide compact interchange, but native JsonML storage and scoring do
not depend on it.

The GML and JsonML runtimes remain independent implementations. They share
schemas, URI meanings, provenance rules, and authority invariants—not hidden
process state or an implicit cross-runtime execution grant.
