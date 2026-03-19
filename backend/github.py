import httpx

GH = "https://api.github.com"
IMG_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}


def _headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


async def list_vault_images(token: str, repo: str) -> list[dict]:

    from pathlib import Path
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.get(f"{GH}/repos/{repo}/contents/vault", headers=_headers(token))
        if r.status_code == 404:
            return []
        r.raise_for_status()
        files = r.json()
    return [f for f in (files if isinstance(files, list) else [])
            if Path(f["name"]).suffix.lower() in IMG_EXTS]


async def fetch_bytes(url: str, token: str) -> bytes:
    """Download raw file bytes from a GitHub download URL."""
    async with httpx.AsyncClient(timeout=60, follow_redirects=True) as c:
        r = await c.get(url, headers=_headers(token))
        r.raise_for_status()
        return r.content
