# LLM Tutor Course Contract

This repository is a local, file-backed MOOC runtime. The website is not a course generator. An external agent such as Codex or Claude Code authors the course by writing Markdown files under `course/`.

For the full workflow, read `docs/agent-workflow.md`. This file is the short authoritative contract.

## Required Workflow

1. Interview the learner before writing course content.
2. Research the topic and write `course/research.md`.
3. Write `course/plan.md`.
4. Design `course/locator-index.md` before writing lesson content.
5. Generate course files incrementally, starting with the first module and first lesson unless the user asks for more.
6. Keep all course content and learner-visible state as Markdown files. Do not introduce a hidden database for course content.
7. Before handoff, run:

```bash
python3 scripts/validate_course.py course
```

Do not claim the course is ready if validation fails.

## File Contract

```text
course/
  course.md
  plan.md
  research.md
  locator-index.md
  modules/
    01-module-slug/
      module.md
      lessons/
        01-lesson-slug/
          lesson.md
          quiz.md
          assignment.md
          references.md
  progress/
  runs/
```

## Front Matter

`course.md`:

```markdown
---
title: "Course title"
summary: "One sentence summary"
locator: "course:main"
---
```

`module.md`:

```markdown
---
title: "Module title"
summary: "One sentence summary"
locator: "module:01-module-slug"
---
```

`lesson.md`:

```markdown
---
title: "Lesson title"
objective: "What the learner should be able to do"
estimated_minutes: 45
status: draft
locator: "lesson:01-lesson-slug"
---
```

## Locator Contract

Every important lesson block must have a stable locator comment immediately before it:

```markdown
<!-- tutor:01-returns#core-idea -->
## Core Idea
```

User-facing marker:

```text
【01-returns#core-idea】
```

Minimum `lesson.md` locators:

- `why-it-matters`
- `core-idea`
- `worked-example`
- `common-mistakes`
- `recap`
- `code-*` immediately before every runnable Python block

`quiz.md` and `assignment.md` each need at least one locator.

When answering a learner question with a locator, search `course/`, read the enclosing section plus nearby lesson files, then answer from that context.
