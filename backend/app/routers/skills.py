"""Skill management routes — admin CRUD + client marketplace."""

import zipfile
import yaml
import io
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.responses import FileResponse, JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.skill import Skill
from ..schemas.skill import SkillResponse, SkillSquareItem
from ..services.skill import generate_skill_filename, save_skill_file, delete_skill_file
from ..middleware.auth import get_current_admin

router = APIRouter(tags=["skills"])


def _parse_skill_zip(content: bytes) -> dict:
    """Extract skill metadata from a ZIP's SKILL.md YAML frontmatter."""
    meta = {"name": "", "title": "", "category": "", "description": "", "version": "1.0.0"}
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as zf:
            # Find SKILL.md — may be in a subfolder
            skill_md_path = None
            for name in zf.namelist():
                if name.endswith("SKILL.md") and not name.startswith("__MACOSX"):
                    skill_md_path = name
                    break
            if not skill_md_path:
                # Try to infer name from zip structure
                dirs = set(n.split("/")[0] for n in zf.namelist() if "/" in n and not n.startswith("__MACOSX"))
                if dirs:
                    meta["name"] = sorted(dirs)[0]
                return meta

            text = zf.read(skill_md_path).decode("utf-8", errors="replace")[:4000]
            if text.startswith("---"):
                parts = text.split("---", 2)
                if len(parts) >= 3:
                    frontmatter = yaml.safe_load(parts[1]) or {}
                    meta["name"] = str(frontmatter.get("name", meta["name"]))
                    meta["title"] = str(frontmatter.get("title", ""))
                    meta["category"] = str(frontmatter.get("category", ""))
                    meta["description"] = str(frontmatter.get("description", ""))
                    meta["version"] = str(frontmatter.get("version", "1.0.0"))
            if not meta["name"]:
                # Fallback: use folder name
                folder = skill_md_path.split("/")[0] if "/" in skill_md_path else ""
                if folder and folder != "SKILL.md":
                    meta["name"] = folder
    except (zipfile.BadZipFile, UnicodeDecodeError):
        pass
    return meta


# ── Client marketplace (no auth required) ──────────────────────────


@router.get("/square", response_model=list[SkillSquareItem])
async def list_square_skills(
    page: int = 1,
    size: int = 20,
    search: str = "",
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Skill).order_by(desc(Skill.created_at))
    if search:
        q = f"%{search}%"
        stmt = stmt.where(
            Skill.name.ilike(q) | Skill.title.ilike(q) | Skill.category.ilike(q)
        )
    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0
    # Paginate
    offset = (page - 1) * size
    result = await db.execute(stmt.offset(offset).limit(size))
    skills = result.scalars().all()
    items = [
        SkillSquareItem(
            id=s.id, name=s.name, title=s.title,
            category=s.category, description=s.description,
            version=s.version, downloads=s.downloads,
        )
        for s in skills
    ]
    # Return with total in header (clients can read X-Total-Count)
    from fastapi.responses import JSONResponse
    return JSONResponse(
        content=jsonable_encoder(items),
        headers={"X-Total-Count": str(total)},
    )


@router.get("/{skill_id}/download")
async def download_skill(skill_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Skill).where(Skill.id == skill_id))
    skill = result.scalar_one_or_none()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    skill.downloads += 1
    await db.commit()
    return FileResponse(
        skill.file_path,
        media_type="application/zip",
        filename=f"{skill.name}-{skill.version}.zip",
    )


# ── Admin CRUD (JWT required) ──────────────────────────────────────


@router.post("/admin/batch", status_code=status.HTTP_201_CREATED)
async def batch_upload_skills(
    files: list[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db),
    admin=Depends(get_current_admin),
):
    """Upload multiple skill ZIPs. Auto-parses SKILL.md for metadata."""
    results = []
    for file in files:
        if not file.filename or not file.filename.endswith(".zip"):
            results.append({"filename": file.filename, "ok": False, "error": "Not a .zip file"})
            continue
        content = await file.read()
        if len(content) > 50 * 1024 * 1024:
            results.append({"filename": file.filename, "ok": False, "error": "File too large"})
            continue

        meta = _parse_skill_zip(content)
        if not meta["name"]:
            meta["name"] = (file.filename or "unknown").replace(".zip", "")

        filename = generate_skill_filename(file.filename or "skill.zip")
        saved_path = save_skill_file(content, filename)

        skill = Skill(
            name=meta["name"],
            title=meta.get("title", ""),
            category=meta.get("category", ""),
            description=meta.get("description", ""),
            version=meta.get("version", "1.0.0"),
            file_path=str(saved_path),
            file_size=len(content),
        )
        db.add(skill)
        await db.flush()
        results.append({
            "filename": file.filename,
            "ok": True,
            "id": skill.id,
            "name": meta["name"],
            "title": meta.get("title", ""),
        })
    await db.commit()
    return {"ok": True, "results": results}


@router.delete("/admin/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_skill(
    skill_id: int,
    db: AsyncSession = Depends(get_db),
    admin=Depends(get_current_admin),
):
    result = await db.execute(select(Skill).where(Skill.id == skill_id))
    skill = result.scalar_one_or_none()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    delete_skill_file(skill.file_path)
    await db.delete(skill)
    await db.commit()
