from __future__ import annotations

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import Settings, get_settings
from .schemas import CodeRunCreate, LessonPatch, ProgressPatch
from .services.code_execution import CodeExecutionService
from .services.course_files import CourseFileService
from .utils import AppError

app = FastAPI(title="LLM Tutor Course Base", version="0.2.0")


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"error": exc.message, "details": exc.details})


@app.exception_handler(Exception)
async def generic_error_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"error": "Internal server error", "details": {"reason": str(exc)}})


def get_course_service(settings: Settings = Depends(get_settings)) -> CourseFileService:
    return CourseFileService(settings)


def get_code_service(settings: Settings = Depends(get_settings)) -> CodeExecutionService:
    return CodeExecutionService(settings)


settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://127.0.0.1:5173", "http://localhost:5173"],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/config/status")
def config_status(settings: Settings = Depends(get_settings)) -> dict[str, object]:
    return {
        "course_dir": str(settings.course_dir),
        "code_execution": "full-local-python",
        "code_execution_warning": "Lesson code runs with normal local machine permissions and network access.",
        "generation_model": "external-agent",
        "storage": "markdown-files",
    }


@app.get("/api/course")
def get_course(service: CourseFileService = Depends(get_course_service)):
    return service.course_index()


@app.get("/api/lessons/{lesson_id}")
def get_lesson(lesson_id: str, service: CourseFileService = Depends(get_course_service)):
    return service.lesson_detail(lesson_id)


@app.patch("/api/lessons/{lesson_id}")
def patch_lesson(lesson_id: str, payload: LessonPatch, service: CourseFileService = Depends(get_course_service)):
    if payload.markdown is None:
        return service.lesson_detail(lesson_id)
    return service.update_lesson_markdown(lesson_id, payload.markdown)


@app.patch("/api/lessons/{lesson_id}/progress")
def patch_progress(lesson_id: str, payload: ProgressPatch, service: CourseFileService = Depends(get_course_service)):
    return service.set_progress(lesson_id, payload.completed)


@app.post("/api/code-runs")
def run_code(payload: CodeRunCreate, service: CodeExecutionService = Depends(get_code_service)):
    return service.run_python(payload.code, payload.lesson_id)
