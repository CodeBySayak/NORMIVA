# NORMIVA

Intelligent Standards & BIS (Bureau of Indian Standards) Assistant powered by FastAPI, React + Vite, FAISS RAG, and local Ollama (`deepseek-r1:1.5b`).

## Prerequisites

- **Python 3.12**
- **Node.js 20+** & **npm**
- **Ollama** installed and running locally

## Setup & Run

### 1. Pull the Ollama Model

```bash
ollama pull deepseek-r1:1.5b
```

### 2. Backend (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5175/** in your browser.
