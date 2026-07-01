from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class DatabaseStatus(BaseModel):
    status: Literal["healthy"]
    database_version: str
    max_connections: int
    open_connections: int


class Dependencies(BaseModel):
    database: DatabaseStatus


class StatusResponse(BaseModel):
    update_at: datetime
    dependencies: Dependencies


class UnhealthyDatabase(BaseModel):
    status: Literal["unhealthy"]


class UnhealthyDependencies(BaseModel):
    database: UnhealthyDatabase


class ErrorResponse(BaseModel):
    status: Literal["unhealthy"]
    update_at: datetime
    dependencies: UnhealthyDependencies
