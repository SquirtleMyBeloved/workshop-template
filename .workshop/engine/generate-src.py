#!/usr/bin/env python3
"""Move exercise contents into solution/ and regenerate src/ from scratch.

Re-run behavior for src/:
- On every run, any existing `src/` directory is deleted and recreated from
  `solution/` (excluding files named `program`).
- All files and subdirectories (including nested subfolders) are moved into
  `solution/`, leaving only `solution/` and `src/` inside each exercise folder.
- Any file that can be decoded as UTF-8 is scanned for start/end markers;
  unclosed start markers raise a ValueError with file path and line number.
"""

import re
import shutil
from pathlib import Path

exercises = Path("../../exercises")
excluded_names = {"program"}

start_re = re.compile(r"<!--\s*SOLUTION_START\s*-->")
end_re = re.compile(r"<!--\s*SOLUTION_END\s*-->")
solution_start_line = "//Solution starts here"


def get_newline(line: str) -> str:
    if line.endswith("\r\n"):
        return "\r\n"
    if line.endswith("\n"):
        return "\n"
    return ""


def _remove_empty_dirs(root: Path) -> None:
    for path in sorted(root.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if path.is_dir():
            try:
                path.rmdir()
            except OSError:
                pass


def move_all_to_solution(exercise_dir: Path, solution_dir: Path, src_dir: Path) -> None:
    solution_dir.mkdir(parents=True, exist_ok=True)
    protected = {
        solution_dir.resolve(),
        src_dir.resolve(),
    }

    for item in exercise_dir.iterdir():
        if item.resolve() in protected:
            continue

        target = solution_dir / item.name
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            for child in item.rglob("*"):
                rel = child.relative_to(item)
                dest = target / rel
                if child.is_dir():
                    dest.mkdir(parents=True, exist_ok=True)
                elif child.is_file():
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    if dest.exists():
                        dest.unlink()
                    shutil.move(str(child), str(dest))
            _remove_empty_dirs(item)
            try:
                item.rmdir()
            except OSError:
                pass
        elif item.is_file():
            if target.exists():
                target.unlink()
            shutil.move(str(item), str(target))


def copy_solution_to_src(solution_dir: Path, src_dir: Path) -> None:
    # Regenerate src/ cleanly so removed solution/ files do not linger.
    if src_dir.exists():
        shutil.rmtree(src_dir)
    src_dir.mkdir(parents=True, exist_ok=True)

    for src_item in solution_dir.rglob("*"):
        if src_item.is_file() and src_item.name in excluded_names:
            continue
        relative_path = src_item.relative_to(solution_dir)
        target = src_dir / relative_path
        if src_item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        elif src_item.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_item, target)


def get_placeholder_line(file_path: Path, line: str) -> str:
    indent_match = re.match(r"^[ \t]*", line)
    indent = indent_match.group(0) if indent_match else ""
    newline = get_newline(line)

    if file_path.suffix == ".py":
        comment_prefix = "#"
    elif file_path.suffix in {".c", ".h", ".cpp", ".cc", ".cxx", ".hpp", ".hxx", ".rs"}:
        comment_prefix = "//"
    else:
        # Fallback for non-code/markdown/other text files
        comment_prefix = "#"

    return f"{indent}{comment_prefix} TODO: your solution here{newline}"


def strip_markers_from_file(file_path: Path) -> None:
    try:
        raw_text = file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        # Skip binary files (images, compiled blobs, archives, etc.).
        return

    lines = raw_text.splitlines(keepends=True)
    output_lines: list[str] = []
    in_block = False
    start_line_no: int | None = None
    changed = False

    for line_no, line in enumerate(lines, start=1):
        if not in_block:
            if start_re.search(line):
                changed = True
                output_lines.append(get_placeholder_line(file_path, line))
                if not end_re.search(line):
                    in_block = True
                    start_line_no = line_no
            else:
                output_lines.append(line)
        else:
            changed = True
            if end_re.search(line):
                in_block = False
                start_line_no = None

    if in_block:
        raise ValueError(
            f"Unclosed START marker in {file_path} at line {start_line_no}"
        )

    if changed:
        file_path.write_text("".join(output_lines), encoding="utf-8")


def main() -> None:
    if not exercises.is_dir():
        return

    for exercise_dir in sorted(exercises.iterdir()):
        if not exercise_dir.is_dir():
            continue

        solution_dir = exercise_dir / "solution"
        src_dir = exercise_dir / "src"

        move_all_to_solution(exercise_dir, solution_dir, src_dir)
        copy_solution_to_src(solution_dir, src_dir)

        for file_path in src_dir.rglob("*"):
            if file_path.is_file():
                strip_markers_from_file(file_path)


if __name__ == "__main__":
    main()
