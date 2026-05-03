from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

from ..config import Settings
from ..utils import new_id, now_iso


class CodeExecutionService:
    def __init__(self, settings: Settings):
        self.settings = settings

    def run_python(self, code: str, lesson_id: str | None = None) -> dict[str, Any]:
        run_id = new_id()
        course_dir = self.settings.course_dir.resolve()
        run_dir = course_dir / "runs" / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        script_path = run_dir / "main.py"
        script_path.write_text(code, encoding="utf-8")
        status = "completed"
        exit_code = 0
        stdout = ""
        stderr = ""
        try:
            proc = subprocess.run(
                [sys.executable, str(script_path)],
                cwd=run_dir,
                capture_output=True,
                text=True,
                timeout=self.settings.code_execution_timeout_seconds,
            )
            stdout = proc.stdout
            stderr = proc.stderr
            exit_code = proc.returncode
            status = "completed" if proc.returncode == 0 else "failed"
        except subprocess.TimeoutExpired as exc:
            status = "timeout"
            exit_code = 124
            stdout = exc.stdout or ""
            stderr = (exc.stderr or "") + f"\nTimed out after {self.settings.code_execution_timeout_seconds} seconds."
        artifacts = [str(path) for path in run_dir.iterdir() if path.is_file() and path.name != "main.py"]
        created_at = now_iso()
        markdown = self._format_run_markdown(run_id, lesson_id, code, stdout, stderr, exit_code, status, artifacts, created_at)
        run_log_path = course_dir / "runs" / f"{lesson_id or 'ad-hoc'}-{run_id}.md"
        run_log_path.write_text(markdown, encoding="utf-8")
        result = {
            "id": run_id,
            "log_id": run_log_path.stem,
            "path": str(run_log_path),
            "lesson_id": lesson_id,
            "code": code,
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": exit_code,
            "status": status,
            "artifacts": artifacts,
            "created_at": created_at,
            "markdown": markdown,
        }
        return result

    def _format_run_markdown(
        self,
        run_id: str,
        lesson_id: str | None,
        code: str,
        stdout: str,
        stderr: str,
        exit_code: int,
        status: str,
        artifacts: list[str],
        created_at: str,
    ) -> str:
        artifact_lines = "\n".join(f"- `{path}`" for path in artifacts) or "- None"
        return f"""# Code Run

- run_id: `{run_id}`
- lesson_id: `{lesson_id or 'ad-hoc'}`
- status: `{status}`
- exit_code: `{exit_code}`
- created_at: `{created_at}`

## Code

```python
{code}
```

## Stdout

```text
{stdout}
```

## Stderr

```text
{stderr}
```

## Artifacts

{artifact_lines}
"""
