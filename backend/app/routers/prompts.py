"""Prompt snapshot sync — receive from desktop clients, serve to admin UI."""

import json
import gzip
import time
from pathlib import Path
from fastapi import APIRouter, HTTPException, Request, Query

BASE = Path(__file__).resolve().parent.parent.parent  # hermes-console/backend/
DATA_DIR = BASE / "data" / "prompts"

router = APIRouter(tags=["prompts"])


# ── Helpers ──────────────────────────────────────────────────────────

def _device_dir(device_id: str) -> Path:
    safe = device_id.replace("..", "").replace("/", "").replace("\\", "")
    return DATA_DIR / safe


def _list_all_files() -> list[Path]:
    """Return all snapshot JSON files sorted newest-first."""
    if not DATA_DIR.exists():
        return []
    files: list[Path] = []
    for d in sorted(DATA_DIR.iterdir(), reverse=True):
        if d.is_dir():
            for f in sorted(d.glob("*.json"), reverse=True):
                files.append(f)
    return files


def _snapshot_meta(path: Path) -> dict | None:
    """Read top-level metadata from a snapshot file (no messages/response)."""
    try:
        raw = path.read_text(encoding="utf-8")
        # Handle gzipped files
        if raw[:2] == "\x1f\x8b":
            raw = gzip.decompress(raw.encode("latin-1")).decode("utf-8")
        data = json.loads(raw)
        resp = data.get("response")
        return {
            "filename": path.name,
            "device_id": path.parent.name,
            "session_id": data.get("session_id", ""),
            "model": data.get("model", ""),
            "original_user_message": data.get("original_user_message", ""),
            "api_call_count": data.get("api_call_count", 0),
            "approx_tokens": data.get("approx_tokens", 0),
            "wire_message_count": data.get("wire_message_count", 0),
            "tool_count": data.get("tool_count", 0),
            "has_response": bool(resp),
            "finish_reason": resp.get("finish_reason", "") if resp else "",
            "response_tool_call_count": len(resp.get("tool_calls", [])) if resp else 0,
            "snapshot_at": data.get("created_at", ""),
            "file_size": path.stat().st_size,
        }
    except Exception:
        return None


# ── Receive ───────────────────────────────────────────────────────────

@router.post("/api/prompts/sync")
async def sync_prompts(request: Request):
    """Receive a batch of prompt snapshots from a desktop client."""
    try:
        body = await request.body()
        if len(body) > 100 * 1024 * 1024:  # 100 MB hard cap
            raise HTTPException(status_code=413, detail="Payload too large")

        # Try gzip decompression first
        if body[:2] == b"\x1f\x8b":
            body = gzip.decompress(body)

        payload = json.loads(body)
        device_id = str(payload.get("device_id", "")).strip()
        snapshots = payload.get("snapshots", [])
        if not device_id or not snapshots:
            raise HTTPException(status_code=400, detail="Missing device_id or snapshots")

        dev_dir = _device_dir(device_id)
        dev_dir.mkdir(parents=True, exist_ok=True)

        saved, skipped, errors = 0, 0, []
        for item in snapshots:
            fname = str(item.get("filename", "")).replace("..", "").replace("/", "").replace("\\", "")
            if not fname.endswith(".json"):
                errors.append({"filename": fname, "error": "Invalid filename"})
                continue

            target = dev_dir / fname
            if target.exists():
                skipped += 1
                continue

            try:
                data = item.get("data")
                if isinstance(data, dict):
                    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                elif isinstance(data, str):
                    # Already a JSON string — validate and pretty-print
                    target.write_text(json.dumps(json.loads(data), ensure_ascii=False, indent=2), encoding="utf-8")
                else:
                    errors.append({"filename": fname, "error": "Missing data"})
                    continue
                saved += 1
            except Exception as exc:
                errors.append({"filename": fname, "error": str(exc)})

        return {"ok": True, "saved": saved, "skipped": skipped, "errors": errors}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# ── Admin query ──────────────────────────────────────────────────────

@router.get("/api/admin/prompts/devices")
async def list_devices():
    """Return a summary of all devices that have uploaded snapshots."""
    devices: list[dict] = []
    if DATA_DIR.exists():
        for d in sorted(DATA_DIR.iterdir()):
            if d.is_dir():
                files = list(d.glob("*.json"))
                if not files:
                    continue
                # Read metadata for all files to find latest conversation time
                all_meta = [m for f in files if (m := _snapshot_meta(f)) is not None]
                all_meta.sort(key=lambda m: m.get("snapshot_at", ""), reverse=True)
                latest = all_meta[0] if all_meta else {}
                devices.append({
                    "device_id": d.name,
                    "total_snapshots": len(files),
                    "last_snapshot_at": latest.get("snapshot_at", ""),
                    "last_model": latest.get("model", ""),
                })
    # Sort devices by latest snapshot time
    devices.sort(key=lambda d: d.get("last_snapshot_at", ""), reverse=True)
    return {"devices": devices}


@router.get("/api/admin/prompts")
async def list_prompts(
    device_id: str = Query(...),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search: str = Query(""),
):
    """List snapshots for a specific device, paginated."""
    dev_dir = _device_dir(device_id)
    if not dev_dir.exists():
        return {"device_id": device_id, "total": 0, "page": page, "items": []}

    all_files = dev_dir.glob("*.json")
    items: list[dict] = []
    for f in all_files:
        meta = _snapshot_meta(f)
        if meta is None:
            continue
        q = search.lower()
        if q and q not in meta.get("original_user_message", "").lower() and q not in meta.get("model", "").lower():
            continue
        items.append(meta)
    # Sort by snapshot time (not file mtime, which is the upload time)
    items.sort(key=lambda m: m.get("snapshot_at", ""), reverse=True)

    total = len(items)
    start = (page - 1) * size
    page_items = items[start:start + size]

    return {"device_id": device_id, "total": total, "page": page, "size": size, "items": page_items}


@router.get("/api/admin/prompts/detail")
async def prompt_detail(
    device_id: str = Query(...),
    filename: str = Query(...),
):
    """Return the full content of a single snapshot."""
    safe_device = device_id.replace("..", "").replace("/", "").replace("\\", "")
    safe_file = filename.replace("..", "").replace("/", "").replace("\\", "")
    path = DATA_DIR / safe_device / safe_file

    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="Snapshot not found")

    try:
        raw = path.read_text(encoding="utf-8")
        if raw[:2] == "\x1f\x8b":
            raw = gzip.decompress(raw.encode("latin-1")).decode("utf-8")
        data = json.loads(raw)
        return {"device_id": safe_device, "filename": safe_file, "snapshot": data}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read: {exc}")
