# GGUF tensor adapter

GGUF is the interchange/storage container; it is not itself a neural network.
The `micronaut_aiml_vectors` artifact stores the Pattern, Category, and Template
embedding lanes as quantized GGUF tensors. Each lane is a row-aligned
`[N,256]` tensor, with the relational phase prior remaining F32.

## Current adapter boundary

```text
GGUF Q4/Q5/Q6/Q8 tensors
        ↓ read + validate metadata
dequantize once at scorer startup
        ↓
F32 Pattern/Category/Template GPU buffers
        ↓
existing D3D11 triangle scorer
        ↓
ranked candidates or semantic-pressure [returned,3]
```

The adapter must preserve:

- stable row identities and pair-file alignment;
- source-manifest and payload digests;
- tensor revision and lane order;
- dimensions and finite numeric values;
- the F32 relational prior;
- read-only candidate authority.

Quantization changes storage precision, not the semantic contract. The scorer
still performs its normal F32 math after expansion. GGUF therefore acts as an
alternate tensor source, not a second scorer or a replacement for JsonML,
SCXQ2, or the native tensor contract.

## Vector, matrix, tensor, and network

- A vector is one embedding row: `[256]`.
- A matrix is a lane collection: `[N,256]`.
- A tensor is the broader typed container, including the three-lane field
  `[3,N,256]` or sparse pressure output `[returned,3]`.
- A neural network requires learned parameters plus an inference graph. GGUF
  can store those parameters, but a GGUF vector bundle containing embeddings is
  not a neural network.

SVG3D does not automatically make the system a neural network. Its geometry,
graph, shader, wave, or spherical-harmonic stages can be tensor/graph compute
and can participate in a neural-style pipeline, but they become a neural
network only when an explicit learned model, parameter set, and inference
operations are declared and executed. The current SVG3D role is a visual and
geometric compute layer; it consumes or projects fields and does not create
semantic identity or grant execution authority.

## Authority boundary

```text
GGUF storage → tensor adapter → scorer field → JsonML/GML candidate result
```

Retrieval is not learning, similarity is not truth, and ranking is not
authorization. SCXQ2 may carry compact semantic operation metadata, while
JsonML continues to carry session, memory, URI, and route contracts.
