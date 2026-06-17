"""Client log routes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.client_log import ClientLog
from ..schemas.client_log import ClientLogBatch, ClientLogResponse
from ..middleware.auth import get_current_admin

router = APIRouter(tags=["logs"])


@router.post("/client", status_code=201)
async def upload_logs(body: ClientLogBatch, db: AsyncSession = Depends(get_db)):
    entries = [
        ClientLog(
            device_id=body.device_id,
            log_level=entry.log_level,
            message=entry.message,
        )
        for entry in body.logs[:500]  # Limit batch size
    ]
    if entries:
        db.add_all(entries)
        await db.commit()
    return {"ok": True, "count": len(entries)}


@router.get("/admin", response_model=list[ClientLogResponse])
async def list_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    device_id: str = Query(""),
    level: str = Query(""),
    db: AsyncSession = Depends(get_db),
    admin=Depends(get_current_admin),
):
    offset = (page - 1) * page_size
    stmt = select(ClientLog).order_by(desc(ClientLog.created_at))
    if device_id:
        stmt = stmt.where(ClientLog.device_id == device_id)
    if level:
        stmt = stmt.where(ClientLog.log_level == level.upper())
    stmt = stmt.offset(offset).limit(page_size)
    result = await db.execute(stmt)
    return result.scalars().all()
