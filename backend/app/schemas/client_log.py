"""Client log schemas."""

from datetime import datetime
from typing import List
from pydantic import BaseModel


class LogEntry(BaseModel):
    log_level: str = "INFO"
    message: str = ""


class ClientLogBatch(BaseModel):
    device_id: str = ""
    logs: List[LogEntry] = []


class ClientLogResponse(BaseModel):
    id: int
    device_id: str
    log_level: str
    message: str
    created_at: datetime

    model_config = {"from_attributes": True}
