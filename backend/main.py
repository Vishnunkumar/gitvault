"""
GitVault API
Endpoints: /api/index  /api/search  /api/index/status/{repo}  /api/index/{repo}
"""
import logging
from contextlib import asynccontextmanager
from typing import Optional

import numpy as np
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import github as gh
import store
from clip_engine import CLIPEngine

log    = logging.getLogger(__name__)
engine: Optional[CLIPEngine] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global engine
    engine = CLIPEngine()   # loads / exports ONNX on first boot
    yield


app = FastAPI(title="GitVault", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


# ── Schemas ───────────────────────────────────────────────────────────────────
class IndexReq(BaseModel):
    github_token:   str
    repo_full_name: str
    force_reindex:  bool = False

class SearchReq(BaseModel):
    github_token:   str
    repo_full_name: str
    query:          str
    top_k:          int = 12


# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {"status": "ok", "model": "clip-ViT-B-32-onnx"}


@app.post("/api/index")
async def index_repo(req: IndexReq):
    images = await gh.list_vault_images(req.github_token, req.repo_full_name)
    if not images:
        return {"indexed": 0, "total": 0}

    cache  = {} if req.force_reindex else store.load(req.repo_full_name)
    done, errors = 0, []

    for f in images:
        if f["name"] in cache:
            continue
        try:
            data         = await gh.fetch_bytes(f["download_url"], req.github_token)
            cache[f["name"]] = engine.encode_image(data)
            done        += 1
        except Exception as e:
            errors.append(f["name"])
            log.warning("Index failed %s: %s", f["name"], e)

    store.save(req.repo_full_name, cache)
    return {"indexed": done, "total": len(cache), "errors": errors}


@app.post("/api/search")
async def search(req: SearchReq):
    cache = store.load(req.repo_full_name)

    # Auto-index if nothing cached yet
    if not cache:
        await index_repo(IndexReq(github_token=req.github_token,
                                  repo_full_name=req.repo_full_name))
        cache = store.load(req.repo_full_name)

    if not cache:
        return {"results": [], "query": req.query}

    text_emb = engine.encode_text(req.query)

    # Cosine sim (both vectors are L2-normalised → dot product = cosine)
    scored = sorted(
        [{"name": n, "score": round(float(np.dot(text_emb, v)), 4)} for n, v in cache.items()],
        key=lambda x: x["score"], reverse=True,
    )

    # Attach download URLs
    images  = await gh.list_vault_images(req.github_token, req.repo_full_name)
    url_map = {f["name"]: f["download_url"] for f in images}

    results = [{**s, "url": url_map.get(s["name"], "")} for s in scored[:req.top_k]]
    return {"results": results, "total_indexed": len(cache), "query": req.query}


@app.get("/api/index/status/{repo:path}")
def index_status(repo: str):
    cache = store.load(repo)
    return {"repo": repo, "indexed_count": len(cache), "files": list(cache.keys())}


@app.delete("/api/index/{repo:path}")
def clear_index(repo: str):
    store.clear(repo)
    return {"cleared": True}
