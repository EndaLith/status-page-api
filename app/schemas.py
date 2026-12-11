from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ServiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    url: str
    created_at: datetime
    criticality: str


class ServiceCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    description: str
    url: str
    criticality: Literal["low", "medium", "high"] = "medium"


class UserCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    username: str
    password: str


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str


class Token(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    access_token: str
    token_type: str


class HealthCheckCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    is_up: bool
    response_ms: int | None = None
    message: str | None = None


class HealthCheckRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    service_id: int
    checked_at: datetime
    is_up: bool
    response_ms: int | None
    message: str | None


class IncidentCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str
    message: str
    service_ids: list[int] = Field(min_length=1)


class IncidentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    status: str
    started_at: datetime
    resolved_at: datetime | None


class IncidentUpdatesRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    message: str
    status: str
    created_at: datetime


class IncidentDetail(IncidentRead):
    model_config = ConfigDict(from_attributes=True)

    updates: list[IncidentUpdatesRead]


class IncidentStatusUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: Literal["investigating", "identified", "monitoring", "resolved"]
    message: str


class UptimeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    service_id: int
    days: int
    total_checks: int
    up_checks: int
    uptime_percent: float | None


class MaintenanceCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    service_id: int
    title: str
    description: str
    started_at: datetime
    ended_at: datetime

    @model_validator(mode="after")
    def check_order(self):
        if self.ended_at <= self.started_at:
            raise ValueError("ended_at must be after started_at")
        return self


class MaintenanceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    service_id: int
    title: str
    description: str
    started_at: datetime
    ended_at: datetime


class ServiceStatus(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    criticality: str
    current_status: str
    uptime_percent: float | None = None


class ServiceBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    criticality: str


class IncidentForStatus(IncidentRead):
    model_config = ConfigDict(from_attributes=True)

    services: list[ServiceBrief]
    updates: list[IncidentUpdatesRead]


class StatusPage(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    overall: str
    services: list[ServiceStatus]
    active_incidents: list[IncidentForStatus]
    upcoming_maintenance: list[MaintenanceRead]
