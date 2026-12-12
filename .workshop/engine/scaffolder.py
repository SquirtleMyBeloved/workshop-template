#!/usr/bin/env python3

import hashlib
import re
import shutil
import sys
import uuid
from pathlib import Path

try:
    from .config import WorkshopError
except ImportError:
    from config import WorkshopError


def _escape_md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def build_dockerfile_content(repo_root: Path, config: dict) -> str:
    env = config["environment"]
    template_name = env["dockerfile_template"]

    template_path = (
        repo_root / ".workshop" / "dockerfiles" / f"{template_name}.Dockerfile"
    )
    content = template_path.read_text(encoding="utf-8")

    base_image = env.get("base_image", "ubuntu:24.04")
    apt_list = env.get("dependencies", {}).get("apt", [])
    pip_list = env.get("dependencies", {}).get("pip", [])

    content = content.replace("{{BASE_IMAGE}}", base_image)

    if apt_list:
        apt_str = " \\\n    ".join(apt_list)
        content = content.replace("{{APT_PACKAGES}}", apt_str)
    else:
        content = re.sub(r"\n[ \t]*\{\{APT_PACKAGES\}\}[ \t]*\\", "", content)

    if pip_list:
        pip_str = " \\\n    ".join(pip_list)
        content = content.replace("{{PIP_PACKAGES}}", pip_str)
    else:
        content = re.sub(
            r"\n*RUN pip3 install[^\n]*\\\n[ \t]*\{\{PIP_PACKAGES\}\}\n*",
            "\n\n",
            content,
        )

    return content


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def render_dockerfile(repo_root: Path, config: dict, *, force: bool = False) -> Path:
    output_path = repo_root / "Dockerfile"
    hash_path = repo_root / ".workshop" / ".dockerfile.sha256"
    rendered = build_dockerfile_content(repo_root, config)

    if output_path.exists() and not force:
        existing = output_path.read_text(encoding="utf-8")
        expected_hash = (
            hash_path.read_text(encoding="utf-8").strip()
            if hash_path.is_file()
            else None
        )

        # If we have a recorded hash, only block when manual edits changed
        # Dockerfile away from what we last generated.
        if expected_hash is not None:
            if _sha256_text(existing) != expected_hash and existing != rendered:
                raise WorkshopError(
                    "Dockerfile has local modifications; re-run with --force to overwrite."
                )
        elif existing != rendered:
            raise WorkshopError(
                "Dockerfile has local modifications; re-run with --force to overwrite."
            )

    output_path.write_text(rendered, encoding="utf-8")
    hash_path.parent.mkdir(parents=True, exist_ok=True)
    hash_path.write_text(_sha256_text(rendered), encoding="utf-8")
    return output_path


def _sync_reordered_dirs(repo_root: Path, config: dict) -> list[str]:
    """Rename existing exercises/NN-<id> directories when exercises have been reordered."""
    exercises_root = repo_root / "exercises"
    if not exercises_root.is_dir():
        return []

    pattern = re.compile(r"^\d{2}-([a-z0-9-]+)$")
    existing_by_id: dict[str, Path] = {}

    for entry in exercises_root.iterdir():
        if entry.is_dir():
            match = pattern.match(entry.name)
            if match:
                existing_by_id[match.group(1)] = entry

    moves: list[tuple[Path, Path]] = []
    for idx, ex in enumerate(config["exercises"], start=1):
        ex_id = ex["id"]
        target = exercises_root / f"{idx:02d}-{ex_id}"
        current = existing_by_id.get(ex_id)
        if current and current != target and not target.exists():
            moves.append((current, target))

    if not moves:
        return []

    staged: list[tuple[Path, Path, str]] = []
    token = uuid.uuid4().hex[:8]
    for src, dst in moves:
        tmp = exercises_root / f".tmp-rename-{token}-{src.name}"
        src.rename(tmp)
        staged.append((tmp, dst, src.name))

    renamed_notes: list[str] = []
    for tmp, dst, old_name in staged:
        tmp.rename(dst)
        renamed_notes.append(f"{old_name} -> {dst.name}")

    return renamed_notes


def _copy_common_files(repo_root: Path, ex_dir: Path, *, force: bool = False) -> None:
    common_dir = repo_root / ".workshop" / "commonfiles"
    if not common_dir.is_dir():
        return

    for src in common_dir.rglob("*"):
        if src.name == ".gitkeep":
            continue
        rel = src.relative_to(common_dir)
        dst = ex_dir / rel
        if src.is_dir():
            dst.mkdir(parents=True, exist_ok=True)
        elif src.is_file() and (not dst.exists() or force):
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)


def _write_extra_files(
    repo_root: Path, ex_dir: Path, extra_files: list[dict], *, force: bool = False
) -> None:
    for entry in extra_files:
        rel_path = entry["path"]
        dst = (ex_dir / rel_path).resolve()
        if ex_dir not in dst.parents:
            raise WorkshopError(f"Path traversal blocked in extra_files: '{rel_path}'")

        if dst.exists() and not force:
            continue

        dst.parent.mkdir(parents=True, exist_ok=True)
        if "template" in entry:
            tpl_src = (repo_root / entry["template"]).resolve()
            shutil.copy2(tpl_src, dst)
        else:
            dst.write_text(entry.get("content", ""), encoding="utf-8")


def scaffold_exercises(
    repo_root: Path, config: dict, *, force: bool = False
) -> list[Path]:
    created_dirs: list[Path] = []
    exercises_root = (repo_root / "exercises").resolve()
    exercises_root.mkdir(parents=True, exist_ok=True)

    for idx, ex in enumerate(config["exercises"], start=1):
        folder_name = f"{idx:02d}-{ex['id']}"
        ex_dir = (exercises_root / folder_name).resolve()

        if ex_dir.parent != exercises_root:
            raise WorkshopError(
                f"Invalid exercise path escaped exercises directory: {ex_dir}"
            )

        ex_dir.mkdir(parents=True, exist_ok=True)
        created_dirs.append(ex_dir)

        _copy_common_files(repo_root, ex_dir, force=force)

        for rel_dir in ex.get("extra_dirs", []):
            sub_dir = (ex_dir / rel_dir).resolve()
            if ex_dir not in sub_dir.parents:
                raise WorkshopError(
                    f"Path traversal blocked in extra_dirs: '{rel_dir}'"
                )
            sub_dir.mkdir(parents=True, exist_ok=True)

        _write_extra_files(repo_root, ex_dir, ex.get("extra_files", []), force=force)

        readme_path = ex_dir / "README.md"
        if not readme_path.exists():
            summary_line = f"\n{ex['summary']}\n" if ex.get("summary") else ""
            readme_content = (
                f"# Exercise {idx:02d}: {ex['title']}\n"
                f"{summary_line}\n"
                f"## Instructions\n\n"
                f"<!-- Add exercise steps here -->\n"
            )
            readme_path.write_text(readme_content, encoding="utf-8")

    return created_dirs


def update_root_readme(repo_root: Path, config: dict) -> Path:
    readme_path = repo_root / "README.md"
    start_marker = "<!-- WORKSHOP_EXERCISES_START -->"
    end_marker = "<!-- WORKSHOP_EXERCISES_END -->"

    rows = [
        start_marker,
        "| # | Exercise | Goal |",
        "| :--- | :--- | :--- |",
    ]

    for idx, ex in enumerate(config["exercises"], start=1):
        folder_name = f"{idx:02d}-{ex['id']}"
        title = _escape_md_cell(ex["title"])
        goal = _escape_md_cell(ex.get("summary", ""))
        rows.append(f"| {idx:02d} | [{title}](./exercises/{folder_name}/) | {goal} |")
    rows.append(end_marker)
    index_block = "\n".join(rows)

    if not readme_path.exists():
        meta = config["metadata"]
        initial_content = (
            f"# {meta['title']}\n\n"
            f"{meta['description']}\n\n"
            f"## Exercises\n\n"
            f"{index_block}\n"
        )
        readme_path.write_text(initial_content, encoding="utf-8")
        return readme_path

    content = readme_path.read_text(encoding="utf-8")
    if start_marker in content and end_marker in content:
        before = content.split(start_marker, 1)[0]
        after = content.split(end_marker, 1)[1]
        readme_path.write_text(f"{before}{index_block}{after}", encoding="utf-8")
    elif start_marker in content or end_marker in content:
        print(
            f"Warning: {readme_path.name} has an incomplete exercise marker pair; skipping update.",
            file=sys.stderr,
        )
    else:
        separator = "\n\n" if content.strip() else ""
        updated_content = (
            f"{content.rstrip()}{separator}## Exercises\n\n{index_block}\n"
        )
        readme_path.write_text(updated_content, encoding="utf-8")

    return readme_path


def scaffold(repo_root: Path, config: dict, *, force: bool = False) -> None:
    dockerfile = render_dockerfile(repo_root, config, force=force)
    dirs = scaffold_exercises(repo_root, config, force=force)
    readme = update_root_readme(repo_root, config)
    print(
        f"Generated {dockerfile.name}, {len(dirs)} exercise directories, and {readme.name}."
    )


def update(repo_root: Path, config: dict, *, force: bool = False) -> None:
    renamed = _sync_reordered_dirs(repo_root, config)
    dockerfile = render_dockerfile(repo_root, config, force=force)
    dirs = scaffold_exercises(repo_root, config, force=force)
    readme = update_root_readme(repo_root, config)
    rename_msg = f" (renamed: {', '.join(renamed)})" if renamed else ""
    print(
        f"Updated {dockerfile.name}, synced {len(dirs)} exercises{rename_msg}, and refreshed {readme.name}."
    )
