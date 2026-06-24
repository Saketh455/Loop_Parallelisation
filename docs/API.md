# API

| Endpoint | Purpose |
| --- | --- |
| `POST /api/upload` | Multipart file upload; returns `fileId`. |
| `POST /api/analyze/{fileId}` | Produces loops, source, FIR and summary. |
| `GET /api/results/{fileId}` | Retrieves the saved JSON result. |
| `GET /api/report/{fileId}?format=json|csv|pdf` | Exports report data. |
