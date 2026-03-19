# GitVault

Free private file storage on GitHub — with CLIP-powered text image search.

## Stack
- **Frontend** — Vue 3 + Vite + Pinia (no heavy UI library)
- **Backend** — FastAPI + Python 3.11
- **AI Search** — CLIP ViT-B/32 exported to ONNX, inference via `onnxruntime`
- **Infra** — Docker Compose (one command to run everything)

## Project structure
```
gitvault/
├── docker-compose.yml
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py          ← FastAPI app + routes
│   ├── clip_engine.py   ← CLIP ONNX export + inference
│   ├── github.py        ← GitHub API helpers
│   └── store.py         ← embedding cache (JSON per repo)
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    ├── src/
    │   ├── composables/
    │   │   ├── useGithub.js   ← all GitHub API calls
    │   │   └── useUpload.js   ← upload + progress logic
    │   ├── stores/vault.js    ← Pinia (token, user, repo)
    │   ├── router/index.js
    │   └── views/
    │       ├── Auth.vue
    │       ├── Repos.vue
    │       └── Vault.vue
```

## Run

```bash
# 1. Unzip and enter the folder
cd gitvault

# 2. One command
docker compose up --build
```

- App → http://localhost:3000
- API docs → http://localhost:8000/docs

**First boot** takes ~5 min — downloads CLIP and exports to ONNX. Cached in Docker volume, so restarts are instant.

## Usage

1. Open http://localhost:3000
2. Create a GitHub token at https://github.com/settings/tokens with **repo** scope
3. Pick or create a private repo
4. Upload images (drag & drop)
5. Click **✦ Index** to compute CLIP embeddings
6. Search — type anything: `"dog on a beach"`, `"dark UI dashboard"`, `"scanned invoice"`

## Dev mode (without Docker)

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
# → http://localhost:3000 (proxies /api to :8000)
```

## Limits (GitHub)
- 1 GB per repo · 25 MB per file via API · unlimited private repos on free plan
