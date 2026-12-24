# DevInsight AI

DevInsight AI analyzes software requirements in PDF documents. It extracts and classifies requirements, flags wording issues, detects explicit conflicts, creates test cases, and answers questions using the uploaded document.

## Requirements

- Python 3.11 or newer
- Internet access on the first run so Sentence Transformers can download its embedding model
- A Gemini API key only when running with `DEV_MODE=false`

## Setup

From this directory, create and activate a virtual environment, then install the backend dependencies:

```sh
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
[ -f .env ] || cp .env.example .env
```

The default development mode uses local, deterministic analysis and does not need a Gemini key. To use Gemini, set `DEV_MODE=false` and provide `GEMINI_API_KEY` in `.env`.

## Run

Start the API from the project directory:

```sh
uvicorn backend.main:app --reload --port 8001
```

In another terminal, serve the frontend on the port allowed by the API's CORS configuration:

```sh
python3 -m http.server 5500 --directory frontend
```

Open [http://127.0.0.1:5500](http://127.0.0.1:5500). The API health endpoint is [http://127.0.0.1:8001/health](http://127.0.0.1:8001/health).

Uploaded PDFs are stored under `data/uploads/`, and their indexed requirement text is persisted under `data/chroma/`.

## API endpoints

- `POST /upload` — upload and index a PDF.
- `POST /analyze` — analyze an indexed document and answer the supplied question.
- `POST /ask` — answer a question about an indexed document.
- `GET /health` — check that the API is running.
