#!/usr/bin/env python3

from pathlib import Path
import re
import shutil

exercises = Path("../../exercises")
extensions = {".c", ".rs", ".py"}
allowed_names = {"Makefile", "README.md"}

start_re = re.compile(r"<!--\s*(?:WORKSHOP_EXERCISES_)?START\s*-->")
end_re = re.compile(r"<!--\s*(?:WORKSHOP_EXERCISES_)?END\s*-->")
solution_start_line = "//Solution starts here"


def get_newline(line: str) -> str:
    if line.endswith("\r\n"):
        return "\r\n"
    if line.endswith("\n"):
        return "\n"
    return ""


def is_allowed_file(file_path: Path) -> bool:
    return file_path.name in allowed_names or file_path.suffix in extensions


def copy_solution_to_src(solution_dir: Path, src_dir: Path) -> None:
    src_dir.mkdir(parents=True, exist_ok=True)
    for file_path in solution_dir.rglob("*"):
        if file_path.is_file() and is_allowed_file(file_path):
            relative_path = file_path.relative_to(solution_dir)
            target = src_dir / relative_path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file_path, target)


def strip_markers_from_file(file_path: Path) -> None:
    lines = file_path.read_text(encoding="utf-8").splitlines(keepends=True)
    output_lines: list[str] = []
    in_block = False
    changed = False

    for line in lines:
        if not in_block:
            if start_re.search(line):
                changed = True
                output_lines.append(f"{solution_start_line}{get_newline(line)}")
                if not end_re.search(line):
                    in_block = True
            else:
                output_lines.append(line)
        else:
            changed = True
            if end_re.search(line):
                in_block = False

    if changed:
        file_path.write_text("".join(output_lines), encoding="utf-8")


def main() -> None:
    if not exercises.is_dir():
        return

    for exercise_dir in exercises.iterdir():
        if not exercise_dir.is_dir():
            continue

        solution_dir = exercise_dir / "solution"
        if not solution_dir.is_dir():
            continue

        src_dir = exercise_dir / "src"
        copy_solution_to_src(solution_dir, src_dir)

        for file_path in src_dir.rglob("*"):
            if file_path.is_file() and file_path.suffix in extensions:
                strip_markers_from_file(file_path)


if __name__ == "__main__":
    main()

