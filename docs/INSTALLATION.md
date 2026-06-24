# Installation

Docker is the quickest route: `docker compose up --build`, then open `http://localhost:5173`.

For development, use Python 3.11+ and Node 20+:

```bash
cd backend
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/uvicorn main:app --reload
cd ../frontend
npm install
npm run dev
```

The server accepts `.f90`, `.f95`, and `.for`. Install LLVM Flang and set `FLANG_BIN` to include FIR output; no compiler is required for the built-in analyzer.
