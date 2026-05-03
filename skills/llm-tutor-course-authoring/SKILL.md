---
name: llm-tutor-course-authoring
description: Use when authoring or updating an LLM-Tutor markdown course, answering learner questions from locator markers, or validating course handoff. Covers creating courses, incremental course updates, locator-based tutoring, and delivery validation for file-backed local MOOC courses.
---

# LLM Tutor Course Authoring

Use this skill for repositories based on LLM-Tutor Base. The website is a runtime only; the external agent authors Markdown files under `course/`.

First read the repository contract:

- `AGENTS.md`
- `docs/agent-workflow.md`

## Workflow 1: Create A Course

1. Interview the learner before writing lessons.
2. Research the topic and write `course/research.md`.
3. Write `course/plan.md`.
4. Design `course/locator-index.md`.
5. Create `course/course.md`, the first module, and the first lesson set.
6. Run `python3 scripts/validate_course.py course`.
7. Hand off only after validation passes.

Start small unless the user asks for a full course: research, plan, locator index, course overview, first module, first lesson.

## Workflow 2: Incrementally Update A Course

When adding lessons or rewriting content:

- Preserve existing locators.
- Add new locators to `course/locator-index.md`.
- Keep `lesson.md`, `quiz.md`, `assignment.md`, and `references.md` together.
- Update `course/plan.md` when scope changes.
- Run validation before handoff.

## Workflow 3: Answer From A Locator

When the learner gives a marker such as `【02-mini-backtest#core-idea】`:

1. Strip brackets.
2. Search `course/` with `rg`.
3. Read the enclosing section, lesson front matter, nearby lesson files, and relevant `course/runs/*.md`.
4. Answer from the located context.
5. If not found, say exactly what was searched.

## Workflow 4: Validate Delivery

Always run:

```bash
python3 scripts/validate_course.py course
```

Fix all failures before saying the course is ready.

## File And Locator Rules

- Course content and learner-visible state must remain Markdown/file-backed.
- Do not add a hidden database for course content.
- Every lesson needs `locator: "lesson:<lesson-id>"`.
- Every major section needs `<!-- tutor:<lesson-id>#<semantic-position> -->`.
- Every Python code block needs a `code-*` locator immediately before it.
- `quiz.md` and `assignment.md` each need at least one locator.

For detailed examples, compare `templates/` with `examples/quant-finance-starter/`.
