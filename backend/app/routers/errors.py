"""Error report routes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.error_report import ErrorReport
from ..schemas.error_report import ErrorReportCreate, ErrorReportResponse
from ..middleware.auth import get_current_admin

router = APIRouter(tags=["errors"])


@router.post("/client", status_code=201)
async def submit_error(body: ErrorReportCreate, db: AsyncSession = Depends(get_db)):
    report = ErrorReport(
        device_id=body.device_id,
        error_type=body.error_type,
        message=body.message,
        stack_trace=body.stack_trace,
        client_version=body.client_version,
        os_info=body.os_info,
    )
    db.add(report)
    await db.commit()
    return {"ok": True}


@router.get("/admin", response_model=list[ErrorReportResponse])
async def list_errors(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    admin=Depends(get_current_admin),
):
    offset = (page - 1) * page_size
    result = await db.execute(
        select(ErrorReport)
        .order_by(desc(ErrorReport.created_at))
        .offset(offset)
        .limit(page_size)
    )
    return result.scalars().all()
