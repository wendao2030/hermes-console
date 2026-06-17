"""Error report schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class ErrorReportCreate(BaseModel):
    device_id: str = ""
    error_type: str = ""
    message: str = ""
    stack_trace: str = ""
    client_version: str = ""
    os_info: str = ""


class ErrorReportResponse(BaseModel):
    id: int
    device_id: str
    error_type: str
    message: str
    stack_trace: str
    client_version: str
    os_info: str
    created_at: datetime

    model_config = {"from_attributes": True}
