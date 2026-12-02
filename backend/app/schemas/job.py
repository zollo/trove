"""Job posting schemas."""
from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.json_schema import SkipJsonSchema

from app.models.job import EmploymentType, JobStatus, WorkMode
from app.schemas.document import DocumentRead

# Shared field definitions so create/update/read stay in sync.
_TITLE = Field(min_length=1, max_length=255, description="Role name / job title.")
_APPLY_URL = Field(min_length=1, max_length=2048, description="Where the candidate applies.")
_FIT = Field(default=None, ge=1, le=5, description="Job-fit score, 1 (poor) to 5 (great).")


def _check_url(v: str | None) -> str | None:
    if v is not None and not v.lower().startswith(("http://", "https://", "mailto:")):
        raise ValueError("apply_url must start with http://, https:// or mailto:")
    return v


class JobCreate(BaseModel):
    candidate_id: uuid.UUID = Field(description="The candidate this posting is for.")
    title: str = _TITLE
    apply_url: str = _APPLY_URL
    company: str = Field(default="", max_length=255)
    status: JobStatus = JobStatus.new
    category: str = Field(default="", max_length=120, description="Job category, e.g. Engineering.")
    employment_type: EmploymentType | None = None
    location: str = Field(default="", max_length=255)
    work_mode: WorkMode | None = None
    compensation: str = Field(default="", max_length=255, description="e.g. $150k-$180k + bonus.")
    date_found: date | None = Field(default=None, description="Defaults to today.")
    schedule: str = Field(default="", max_length=255, description="Shift / schedule.")
    fit_score: int | None = _FIT
    notes: str = Field(default="", max_length=20000)

    _url = field_validator("apply_url")(_check_url)


class JobUpdate(BaseModel):
    """Partial update: only the fields sent are changed.

    Candidates may change `status` and `notes`; headhunters may change everything.
    Only employment_type, work_mode and fit_score can be cleared with null; the schema
    hides null on the others (the service rejects it), so MCP tools treat it as unset.
    """

    title: Annotated[str, Field(min_length=1, max_length=255)] | SkipJsonSchema[None] = None
    apply_url: Annotated[str, Field(min_length=1, max_length=2048)] | SkipJsonSchema[None] = None
    company: Annotated[str, Field(max_length=255)] | SkipJsonSchema[None] = None
    status: JobStatus | SkipJsonSchema[None] = None
    category: Annotated[str, Field(max_length=120)] | SkipJsonSchema[None] = None
    employment_type: EmploymentType | None = None
    location: Annotated[str, Field(max_length=255)] | SkipJsonSchema[None] = None
    work_mode: WorkMode | None = None
    compensation: Annotated[str, Field(max_length=255)] | SkipJsonSchema[None] = None
    date_found: date | SkipJsonSchema[None] = None
    schedule: Annotated[str, Field(max_length=255)] | SkipJsonSchema[None] = None
    fit_score: int | None = Field(default=None, ge=1, le=5)
    notes: Annotated[str, Field(max_length=20000)] | SkipJsonSchema[None] = None

    _url = field_validator("apply_url")(_check_url)


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    candidate_id: uuid.UUID
    candidate_name: str = ""
    title: str
    company: str
    apply_url: str
    status: JobStatus
    category: str
    employment_type: EmploymentType | None
    location: str
    work_mode: WorkMode | None
    compensation: str
    date_found: date
    schedule: str
    fit_score: int | None
    notes: str
    optimized_resume: DocumentRead | None = None
    created_at: datetime
    updated_at: datetime
