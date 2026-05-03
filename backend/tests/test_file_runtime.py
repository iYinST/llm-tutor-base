from pathlib import Path
import shutil
import subprocess
import sys

from backend.app.config import Settings
from backend.app.services.code_execution import CodeExecutionService
from backend.app.services.course_files import CourseFileService


def write_sample_course(root: Path) -> None:
    lesson_dir = root / "modules" / "01-foundations" / "lessons" / "01-returns"
    lesson_dir.mkdir(parents=True)
    (root / "course.md").write_text(
        """---
title: "Test Course"
summary: "A file-backed course."
---

# Test Course
""",
        encoding="utf-8",
    )
    (root / "modules" / "01-foundations" / "module.md").write_text(
        """---
title: "Foundations"
summary: "Basics."
---
""",
        encoding="utf-8",
    )
    (lesson_dir / "lesson.md").write_text(
        """---
title: "Returns"
objective: "Compute returns"
estimated_minutes: 20
status: ready
---

# Returns

<!-- tutor:01-returns#core-idea -->
## Core Idea

```python
print("hello")
```
""",
        encoding="utf-8",
    )
    (lesson_dir / "quiz.md").write_text("# Quiz\n", encoding="utf-8")


def test_course_files_scan_markdown_contract(tmp_path: Path):
    write_sample_course(tmp_path)
    service = CourseFileService(Settings(course_dir=tmp_path))

    course = service.course_index()
    lesson = service.lesson_detail("01-returns")

    assert course["title"] == "Test Course"
    assert course["modules"][0]["title"] == "Foundations"
    assert course["modules"][0]["lessons"][0]["id"] == "01-returns"
    assert lesson["title"] == "Returns"
    assert lesson["code_blocks"][0]["code"] == 'print("hello")'
    assert lesson["quiz_markdown"] == "# Quiz\n"


def test_code_execution_writes_markdown_log(tmp_path: Path):
    (tmp_path / "runs").mkdir()
    service = CodeExecutionService(Settings(course_dir=tmp_path, code_execution_timeout_seconds=5))

    result = service.run_python("print('hello')\n", lesson_id="01-returns")

    assert result["status"] == "completed"
    assert result["stdout"].strip() == "hello"
    assert result["path"].endswith(".md")
    assert Path(result["path"]).read_text(encoding="utf-8").startswith("# Code Run")


def test_lesson_markdown_contains_locator_marker(tmp_path: Path):
    write_sample_course(tmp_path)
    service = CourseFileService(Settings(course_dir=tmp_path))

    lesson = service.lesson_detail("01-returns")

    assert "<!-- tutor:01-returns#core-idea -->" in lesson["markdown"]


def test_validate_course_success_on_repository_course():
    result = subprocess.run([sys.executable, "scripts/validate_course.py", "course"], capture_output=True, text=True)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Course validation passed" in result.stdout


def test_validate_course_success_on_example_course():
    result = subprocess.run([sys.executable, "scripts/validate_course.py", "examples/quant-finance-starter"], capture_output=True, text=True)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Course validation passed" in result.stdout


def test_validate_course_failure_on_missing_locator(tmp_path: Path):
    shutil.copytree("course", tmp_path / "course")
    lesson = tmp_path / "course/modules/01-foundations/lessons/01-returns/lesson.md"
    lesson.write_text(lesson.read_text(encoding="utf-8").replace("locator: \"lesson:01-returns\"\n", ""), encoding="utf-8")

    result = subprocess.run([sys.executable, "scripts/validate_course.py", str(tmp_path / "course")], capture_output=True, text=True)

    assert result.returncode == 1
    assert "lesson locator must be" in result.stdout
