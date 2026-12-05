from pathlib import Path
from config import WorkshopError

def render_dockerfile(repo_root: Path, config: dict) -> Path:
    env = config["environment"]
    template_name = env["dockerfile_template"]

    template_path = repo_root / ".workshop" / "dockerfiles" / f"{template_name}.Dockerfile"
    content = template_path.read_text(encoding="utf-8")

    base_image = env.get("base_image", "ubuntu:24:04")
    apt_list = env.get("dependencies", {}).get("apt", [])
    pip_list = env.get("dependencies", {}).get("pip", [])

    apt_str = " \\\n    ".join(apt_list)
    pip_str = " \\\n    ".join(pip_list) if pip_list else "pip"

    content = (
        content
        .replace("{{BASE_IMAGE}}", base_image)
        .replace("{{APT_PACKAGES}}", apt_str)
        .replace("{{PIP_PACKAGES}}", pip_str)
    )

    output_path = repo_root / "Dockerfile"
    output_path.write_text(content, encoding = "UTF-8")

    return output_path

def scaffold_exercises(repo_root: Path, config: dict) -> list[Path]:
    created_dirs: list[Path] = []
    resolved_root = repo_root.resolve()

    for idx, ex in enumerate(config["exercises"], start=1):
        folder_name = f"{idx:02d}-{ex['id']}"
        ex_dir = (repo_root / folder_name).resolve()

        #check if target remains in target repo_root
        if ex_dir.parent != resolved_root:
            raise WorkshopError(f"Invalid exercise path escaped repo root: {ex_dir}")

        ex_dir.mkdir(parents=True, exist_ok=True)
        created_dirs.append(ex_dir)

        for rel_dir in ex.get("extra_dirs", []):
            sub_dir = (ex_dir / rel_dir).resolve()
            if resolved_root not in sub_dir.parents:
                raise WorkshopError(f"Path traversal blocked in extra_dirs: '{rel_dir}'")
            sub_dir.mkdir(parents=True, exist_ok=True)

        readme_path = ex_dir / "README.md"
        if not readme_path.exists():
            readme_content = (
                f"# Exercise {idx:02d}: {ex['title']}\n"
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
        rows.append(f"| {idx:02d} | [{ex['title']}](./{folder_name}/) |")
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

    return readme_path

def scaffold(repo_root: Path, config: dict) -> None:
    dockerfile = render_dockerfile(repo_root, config)
    dirs = scaffold_exercises(repo_root, config)
    readme = update_root_readme(repo_root, config)
    print(f"Generated {dockerfile.name}, {len(dirs)} exercise directories, and {readme.name}.")


def update(repo_root: Path, config: dict) -> None:
    dockerfile = render_dockerfile(repo_root, config)
    dirs = scaffold_exercises(repo_root, config)
    readme = update_root_readme(repo_root, config)
    print(f"Updated {dockerfile.name}, synced {len(dirs)} exercises, and refreshed {readme.name}.")

