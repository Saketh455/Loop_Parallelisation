# Architecture

```mermaid
flowchart LR
  U[Fortran source] --> F[React upload and source viewer]
  F --> A[FastAPI API]
  A --> P[DO-loop parser]
  A --> C[Optional flang-new FIR]
  P --> D[Dependency classifier]
  D --> R[JSON, CSV and PDF reports]
  R --> F
```

The classifier is deliberately conservative: iterator-indexed output arrays are safe candidates; scalar updates, non-indexed writes, and `a(i)=a(i-1)` patterns are unsafe.
