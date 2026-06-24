# Fortran Loop Parallelization Visualizer

This repository is a local full-stack application for detecting and visualizing likely parallelizable Fortran `DO` loops.

The project is made of:
- `backend/`: FastAPI analysis API
- `frontend/`: Vite + React user interface
- `compiler/`: MLIR pass skeleton for future compiler integration
- `docs/`: installation, architecture, and pass design notes

## What it does

- Accepts Fortran source files: `.f90`, `.f95`, `.for`
- Parses explicit loop constructs from the source text
- Computes read/write dependencies for each loop
- Classifies loops as `Likely Parallelizable` or unsafe
- Displays source code, loop summaries, charts, and dependency graph
- Exports analysis reports as JSON, CSV, or PDF

## Architecture overview

### Backend

The backend is implemented in `backend/main.py` and exposed as a FastAPI service.
- `POST /api/upload`: upload a Fortran file
- `POST /api/analyze/{file_id}`: run loop parsing, dependency analysis, and optional FIR generation
- `GET /api/results/{file_id}`: return saved analysis results
- `GET /api/report/{file_id}?format=json|csv|pdf`: download a report

The analysis pipeline uses:
- `backend/analyzer/parser.py` to extract loop bodies from source text
- `backend/analyzer/dependency_checker.py` to determine variable reads/writes and loop safety
- `backend/analyzer/flang_runner.py` to run `flang-new` for FIR/MLIR generation when available
- `backend/analyzer/report_generator.py` to create summary data, CSV text, and PDF reports

Uploaded files and results are stored under:
- `backend/uploads/`
- `backend/results/`

### Frontend

The frontend is implemented in `frontend/src/main.tsx`.
It uses:
- React + Vite
- Tailwind CSS + custom styles in `frontend/style.css`
- `@xyflow/react` for graph visualization
- `recharts` for charts
- `@monaco-editor/react` for source display

Key UI behavior:
- uploads a file and triggers backend analysis
- renders loop metadata and safety classification
- builds a variable dependency graph from read/write data
- positions edge labels with an upward transform so labels stay readable above nodes
- supports dark/light theme switching

## Local development

### Backend

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

### Alternative Docker run

If Docker is available, you can run the full stack with:

```bash
docker compose up --build
```

## Implementation details

### `backend/main.py`

The backend performs the complete workflow:
- validate uploaded file extensions
- save file metadata in `backend/uploads/{fileId}.json`
- read source text and parse loops
- perform loop safety analysis
- optionally generate FIR/MLIR using `flang-new`
- store the generated report in `backend/results/{fileId}.json`
- expose report download endpoints

### `frontend/src/main.tsx`

The frontend builds the UI and graph from the backend report:
- transforms analysis results into ReactFlow `nodes` and `edges`
- maps unique loop variables to graph nodes
- maps read/write relationships to directed dependency edges
- applies `labelStyle: { transform: 'translate(0,-14px)' }` to move edge labels above the path
- renders charts for loop safety and memory access counts
- provides a detailed modal for selected loops

### `frontend/style.css`

Contains Tailwind base imports plus custom styling for:
- app layout and panels
- upload dropzone
- loop list buttons
- dark/light theme modes
- modal dialogs

### `compiler/`

Contains the skeleton for an out-of-tree MLIR pass in C++:
- `LoopParallelizationPass.cpp`
- `LoopParallelizationPass.h`
- `CMakeLists.txt`

This directory is currently a compiler integration stub and is documented in `docs/MLIR_PASS.md`.

## Repository structure

```text
.
├── backend/
│   ├── Dockerfile
│   ├── main.py
│   ├── requirements.txt
│   └── analyzer/
│       ├── __init__.py
│       ├── dependency_checker.py
│       ├── flang_runner.py
│       ├── parser.py
│       └── report_generator.py
├── compiler/
│   ├── CMakeLists.txt
│   ├── LoopParallelizationPass.cpp
│   ├── LoopParallelizationPass.h
│   └── tests/
├── docs/
│   ├── API.md
│   ├── ARCHITECTURE.md
│   ├── INSTALLATION.md
│   └── MLIR_PASS.md
├── frontend/
│   ├── Dockerfile
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── src/
│       ├── main.tsx
│       └── style.css
├── test-files/
│   ├── safe_loop.f90
│   └── unsafe_loop.f90
└── README.md
```

## Notes

- The application is usable without `flang-new`; if the compiler is missing, the backend still returns loop analysis results using conservative dependency checks.
- The graph label offset is currently implemented in `frontend/src/main.tsx` to keep the `read → write` labels readable above nodes.
- Stored analysis results are persisted in `backend/results/` and can be reloaded with the results endpoint.

## References

See the docs for deeper design details:
- `docs/INSTALLATION.md`
- `docs/ARCHITECTURE.md`
- `docs/MLIR_PASS.md`
- `docs/API.md`
