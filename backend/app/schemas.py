from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class LessonPatch(BaseModel):
    markdown: Optional[str] = None


class ProgressPatch(BaseModel):
    completed: bool


class CodeRunCreate(BaseModel):
    code: str = Field(min_length=1)
    lesson_id: Optional[str] = None
