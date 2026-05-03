# Agent Workflow

This repository teaches an external coding agent how to author a local, file-backed course. It is not an autonomous course generator.

This document expands the repository contract in `AGENTS.md`. Use it when authoring, updating, tutoring from locators, or validating a course.

## 1. Create A Course

Interview first. Ask only questions that change the plan:

- Current background and prerequisites
- Target outcome
- Time budget and desired pace
- Preferred theory/code/project ratio
- Math comfort
- Domain constraints, tools, or exams

Then produce files in this order:

1. `course/research.md`
2. `course/plan.md`
3. `course/locator-index.md`
4. `course/course.md`
5. First module `module.md`
6. First lesson `lesson.md`, `quiz.md`, `assignment.md`, `references.md`

Do not generate a full course in one pass unless the user explicitly asks.

## 2. Incrementally Update A Course

When adding or rewriting content:

- Preserve existing locators unless the user asks for a breaking rewrite.
- Add new locator rows to `course/locator-index.md`.
- Keep `references.md` with every lesson.
- Update `course/plan.md` when the scope changes.
- Run validation before handoff.

## 3. Answer From A Locator

When the user provides a marker such as `【02-mini-backtest#core-idea】`:

1. Normalize it by removing brackets.
2. Search:

```bash
rg -n "tutor:02-mini-backtest#core-idea|locator: \"lesson:02-mini-backtest\"|02-mini-backtest#core-idea" course
```

3. Read the enclosing section from that marker until the next `<!-- tutor:... -->` marker or major heading.
4. Also read the lesson front matter, nearby examples, `quiz.md`, `assignment.md`, `references.md`, and relevant `course/runs/*.md` if code execution matters.
5. Answer from retrieved context. If missing, report the exact search and ask for a better marker.

## 4. Validate Handoff

Always run:

```bash
python3 scripts/validate_course.py course
```

Validation checks:

- Required root files
- Required front matter
- Required lesson locators
- Quiz/assignment locators
- References files and URLs
- Locator index coverage
- Duplicate locators
- Unresolved placeholders

If validation fails, fix the course files and rerun.

## Authoring Quality Bar

Lessons should be short but complete:

- Motivation
- Core idea
- Worked example
- Runnable code when useful
- Common mistakes
- Recap
- Quiz
- Assignment
- References

The course should be readable in Markdown and through the frontend. Avoid generated filler and keep every external claim traceable through `references.md` or `research.md`.
