#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n?", re.DOTALL)
LOCATOR_RE = re.compile(r"<!--\s*tutor:([a-zA-Z0-9_.-]+#[a-zA-Z0-9_.-]+)\s*-->")
PLACEHOLDER_RE = re.compile(r"(lesson-slug|NN-module-slug|TODO locator|tutor:<lesson-id>)")


@dataclass
class Finding:
    path: Path
    message: str


def parse_front_matter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER_RE.match(text)
    if not match:
        return {}
    meta: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        if ":" not in raw_line:
            continue
        key, value = raw_line.split(":", 1)
        meta[key.strip()] = value.strip().strip('"').strip("'")
    return meta


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def validate(course_dir: Path) -> list[Finding]:
    findings: list[Finding] = []
    if not course_dir.exists():
        return [Finding(course_dir, "course directory does not exist")]

    required_root = ["course.md", "plan.md", "research.md", "locator-index.md"]
    for name in required_root:
        path = course_dir / name
        if not path.exists():
            findings.append(Finding(path, "required root file is missing"))

    course_md = course_dir / "course.md"
    if course_md.exists():
        meta = parse_front_matter(course_md)
        if meta.get("locator") != "course:main":
            findings.append(Finding(course_md, 'course.md must include locator: "course:main"'))

    modules_dir = course_dir / "modules"
    if not modules_dir.exists():
        findings.append(Finding(modules_dir, "modules directory is missing"))
        return findings

    seen_locators: dict[str, Path] = {}
    lessons = list(modules_dir.glob("*/lessons/*/lesson.md"))
    if not lessons:
        findings.append(Finding(modules_dir, "no lessons found under modules/*/lessons/*/lesson.md"))

    for module_md in modules_dir.glob("*/module.md"):
        meta = parse_front_matter(module_md)
        module_id = module_md.parent.name
        expected = f"module:{module_id}"
        if meta.get("locator") != expected:
            findings.append(Finding(module_md, f'module locator must be "{expected}"'))

    for lesson_md in lessons:
        lesson_dir = lesson_md.parent
        lesson_id = lesson_dir.name
        meta = parse_front_matter(lesson_md)
        expected_locator = f"lesson:{lesson_id}"
        if meta.get("locator") != expected_locator:
            findings.append(Finding(lesson_md, f'lesson locator must be "{expected_locator}"'))
        for key in ["title", "objective", "estimated_minutes", "status"]:
            if key not in meta:
                findings.append(Finding(lesson_md, f"front matter missing required key: {key}"))

        text = read(lesson_md)
        locators = LOCATOR_RE.findall(text)
        if len(locators) < 5:
            findings.append(Finding(lesson_md, "lesson must include at least 5 tutor locators"))
        required_suffixes = ["why-it-matters", "core-idea", "worked-example", "common-mistakes", "recap"]
        for suffix in required_suffixes:
            locator = f"{lesson_id}#{suffix}"
            if locator not in locators:
                findings.append(Finding(lesson_md, f"missing required locator: {locator}"))
        if "```python" in text and not any(value.startswith(f"{lesson_id}#code-") for value in locators):
            findings.append(Finding(lesson_md, "python code block must have a code locator immediately before it"))

        for locator in locators:
            if not locator.startswith(f"{lesson_id}#"):
                findings.append(Finding(lesson_md, f"locator must start with lesson id '{lesson_id}#': {locator}"))
            record_locator(locator, lesson_md, seen_locators, findings)

        for optional_name in ["quiz.md", "assignment.md"]:
            optional_path = lesson_dir / optional_name
            if not optional_path.exists():
                findings.append(Finding(optional_path, f"{optional_name} is missing"))
                continue
            optional_text = read(optional_path)
            optional_locators = LOCATOR_RE.findall(optional_text)
            if not optional_locators:
                findings.append(Finding(optional_path, f"{optional_name} must include at least one tutor locator"))
            for locator in optional_locators:
                if not locator.startswith(f"{lesson_id}#"):
                    findings.append(Finding(optional_path, f"locator must start with lesson id '{lesson_id}#': {locator}"))
                record_locator(locator, optional_path, seen_locators, findings)

        references_path = lesson_dir / "references.md"
        if not references_path.exists():
            findings.append(Finding(references_path, "references.md is missing"))
        elif not re.search(r"https?://", read(references_path)):
            findings.append(Finding(references_path, "references.md should include at least one URL"))

    locator_index = course_dir / "locator-index.md"
    if locator_index.exists():
        index_text = read(locator_index)
        for locator in seen_locators:
            marker = f"【{locator}】"
            if marker not in index_text:
                findings.append(Finding(locator_index, f"locator-index missing marker: {marker}"))
        for lesson_md in lessons:
            marker = f"【lesson:{lesson_md.parent.name}】"
            if marker not in index_text:
                findings.append(Finding(locator_index, f"locator-index missing whole-lesson marker: {marker}"))

    for path in course_dir.rglob("*.md"):
        text = read(path)
        if PLACEHOLDER_RE.search(text):
            findings.append(Finding(path, "unresolved placeholder found"))

    return findings


def record_locator(locator: str, path: Path, seen: dict[str, Path], findings: list[Finding]) -> None:
    if locator in seen and seen[locator] != path:
        findings.append(Finding(path, f"duplicate locator also used in {seen[locator]}: {locator}"))
    seen[locator] = path


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an LLM Tutor markdown course.")
    parser.add_argument("course_dir", nargs="?", default="course", type=Path)
    args = parser.parse_args()

    findings = validate(args.course_dir)
    if findings:
        print("Course validation failed:")
        for finding in findings:
            print(f"- {finding.path}: {finding.message}")
        return 1
    print(f"Course validation passed: {args.course_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
