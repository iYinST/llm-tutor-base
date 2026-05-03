from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from ..config import Settings
from ..utils import AppError, now_iso


FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n?", re.DOTALL)


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "-", value.strip()).strip("-").lower()
    return slug or "item"


def parse_front_matter(text: str) -> tuple[dict[str, Any], str]:
    match = FRONT_MATTER_RE.match(text)
    if not match:
        return {}, text
    meta: dict[str, Any] = {}
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        meta[key.strip()] = parse_value(value.strip())
    return meta, text[match.end() :]


def parse_value(value: str) -> Any:
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    if value.isdigit():
        return int(value)
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [item.strip().strip('"').strip("'") for item in inner.split(",")]
    return value


class CourseFileService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.settings.course_dir = self.settings.course_dir.resolve()

    def course_index(self) -> dict[str, Any]:
        course_dir = self.settings.course_dir
        course_md = self._read_optional(course_dir / "course.md")
        plan_md = self._read_optional(course_dir / "plan.md")
        research_md = self._read_optional(course_dir / "research.md")
        locator_index_md = self._read_optional(course_dir / "locator-index.md")
        meta, course_body = parse_front_matter(course_md)
        modules = self._scan_modules(course_dir / "modules")
        return {
            "title": meta.get("title", "Untitled Course"),
            "summary": meta.get("summary", course_body.strip()),
            "course_markdown": course_md,
            "plan_markdown": plan_md,
            "research_markdown": research_md,
            "locator_index_markdown": locator_index_md,
            "modules": modules,
            "paths": {
                "course": str(course_dir / "course.md"),
                "plan": str(course_dir / "plan.md"),
                "research": str(course_dir / "research.md"),
                "locator_index": str(course_dir / "locator-index.md"),
            },
        }

    def lesson_detail(self, lesson_id: str) -> dict[str, Any]:
        lesson_path = self._lesson_path(lesson_id)
        text = lesson_path.read_text(encoding="utf-8")
        meta, body = parse_front_matter(text)
        lesson = self._lesson_from_path(lesson_path)
        lesson["markdown"] = text
        lesson["body"] = body
        lesson["metadata"] = meta
        lesson["code_blocks"] = self._extract_code_blocks(text)
        lesson["quiz_markdown"] = self._read_optional(lesson_path.parent / "quiz.md")
        lesson["assignment_markdown"] = self._read_optional(lesson_path.parent / "assignment.md")
        lesson["references_markdown"] = self._read_optional(lesson_path.parent / "references.md")
        lesson["progress_markdown"] = self._read_optional(self.settings.course_dir / "progress" / f"{lesson_id}.md")
        lesson["recent_runs"] = self.recent_runs(lesson_id)
        return lesson

    def update_lesson_markdown(self, lesson_id: str, markdown: str) -> dict[str, Any]:
        lesson_path = self._lesson_path(lesson_id)
        lesson_path.write_text(markdown, encoding="utf-8")
        return self.lesson_detail(lesson_id)

    def set_progress(self, lesson_id: str, completed: bool) -> dict[str, Any]:
        lesson = self.lesson_detail(lesson_id)
        path = self.settings.course_dir / "progress" / f"{lesson_id}.md"
        status = "completed" if completed else "in-progress"
        content = f"""# Progress: {lesson['title']}

- lesson_id: `{lesson_id}`
- status: `{status}`
- updated_at: `{now_iso()}`

## Notes

"""
        path.write_text(content, encoding="utf-8")
        return {"lesson_id": lesson_id, "completed": completed, "path": str(path), "markdown": content}

    def recent_runs(self, lesson_id: str) -> list[dict[str, str]]:
        runs_dir = self.settings.course_dir / "runs"
        rows = []
        for path in sorted(runs_dir.glob(f"{lesson_id}-*.md"), reverse=True)[:5]:
            rows.append({"id": path.stem, "path": str(path), "markdown": path.read_text(encoding="utf-8")})
        return rows

    def _scan_modules(self, modules_dir: Path) -> list[dict[str, Any]]:
        if not modules_dir.exists():
            return []
        modules = []
        for module_path in sorted(path for path in modules_dir.iterdir() if path.is_dir()):
            module_md = self._read_optional(module_path / "module.md")
            meta, body = parse_front_matter(module_md)
            modules.append(
                {
                    "id": module_path.name,
                    "title": meta.get("title", module_path.name),
                    "summary": meta.get("summary", body.strip()),
                    "path": str(module_path / "module.md"),
                    "lessons": self._scan_lessons(module_path),
                }
            )
        return modules

    def _scan_lessons(self, module_path: Path) -> list[dict[str, Any]]:
        lessons_dir = module_path / "lessons"
        if not lessons_dir.exists():
            return []
        return [self._lesson_from_path(path / "lesson.md") for path in sorted(lessons_dir.iterdir()) if (path / "lesson.md").exists()]

    def _lesson_from_path(self, lesson_path: Path) -> dict[str, Any]:
        text = lesson_path.read_text(encoding="utf-8")
        meta, body = parse_front_matter(text)
        module_path = lesson_path.parents[2]
        module_meta, _ = parse_front_matter(self._read_optional(module_path / "module.md"))
        lesson_id = lesson_path.parent.name
        progress_markdown = self._read_optional(self.settings.course_dir / "progress" / f"{lesson_id}.md")
        completed = "status: `completed`" in progress_markdown
        return {
            "id": lesson_id,
            "title": meta.get("title", lesson_id),
            "objective": meta.get("objective", ""),
            "estimated_minutes": meta.get("estimated_minutes", 45),
            "status": meta.get("status", "draft"),
            "completed": completed,
            "progress_status": "completed" if completed else "not-started",
            "module_id": module_path.name,
            "module_title": module_meta.get("title", module_path.name),
            "path": str(lesson_path),
            "summary": body.strip().splitlines()[0] if body.strip() else "",
        }

    def _lesson_path(self, lesson_id: str) -> Path:
        matches = list((self.settings.course_dir / "modules").glob(f"*/lessons/{lesson_id}/lesson.md"))
        if not matches:
            raise AppError(404, "Lesson not found", {"lesson_id": lesson_id})
        if len(matches) > 1:
            raise AppError(409, "Lesson id is not unique", {"lesson_id": lesson_id, "matches": [str(path) for path in matches]})
        return matches[0]

    def _extract_code_blocks(self, markdown: str) -> list[dict[str, str]]:
        blocks = []
        for index, match in enumerate(re.finditer(r"```(python|py)\n(.*?)```", markdown, re.DOTALL | re.IGNORECASE), start=1):
            blocks.append({"id": f"code-{index}", "language": "python", "code": match.group(2).strip()})
        return blocks

    def _read_optional(self, path: Path) -> str:
        if not path.exists():
            return ""
        return path.read_text(encoding="utf-8")
