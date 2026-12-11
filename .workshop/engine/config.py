import re
from pathlib import Path

import yaml


class WorkshopError(Exception):
    """Expected user or configuration error (bad YAML, missing file, etc.)."""


def _validate_str_list(items: object, field_name: str) -> list[str]:
    if not isinstance(items, list) or not all(
        isinstance(item, str) and item.strip() for item in items
    ):
        raise WorkshopError(f"'{field_name}' must be a list of non-empty strings.")
    return items


def _validate_extra_files(
    items: object, field_name: str, repo_root: Path
) -> list[dict]:
    if not isinstance(items, list):
        raise WorkshopError(f"'{field_name}' must be a list of file definitions.")

    resolved_root = repo_root.resolve()
    validated: list[dict] = []

    for idx, entry in enumerate(items, start=1):
        if not isinstance(entry, dict):
            raise WorkshopError(f"'{field_name}[{idx}]' must be a mapping with 'path'.")

        rel_path = entry.get("path")
        if not isinstance(rel_path, str) or not rel_path.strip():
            raise WorkshopError(
                f"'{field_name}[{idx}].path' must be a non-empty string."
            )

        if Path(rel_path).is_absolute():
            raise WorkshopError(
                f"'{field_name}[{idx}].path' must be a relative path: '{rel_path}'"
            )

        has_content = "content" in entry
        has_template = "template" in entry
        if has_content and has_template:
            raise WorkshopError(
                f"'{field_name}[{idx}]' cannot specify both 'content' and 'template'."
            )

        if has_content and not isinstance(entry["content"], str):
            raise WorkshopError(f"'{field_name}[{idx}].content' must be a string.")

        if has_template:
            tpl = entry["template"]
            if not isinstance(tpl, str) or not tpl.strip():
                raise WorkshopError(
                    f"'{field_name}[{idx}].template' must be a non-empty string."
                )
            tpl_path = (repo_root / tpl).resolve()
            if resolved_root not in tpl_path.parents or not tpl_path.is_file():
                raise WorkshopError(
                    f"'{field_name}[{idx}].template' not found inside repository: '{tpl}'"
                )

        validated.append(entry)

    return validated


def load_config(config_path: Path) -> dict:
    try:
        with open(config_path, "r", encoding="utf-8") as file:
            data = yaml.safe_load(file)
    except FileNotFoundError:
        raise WorkshopError(f"Configuration file not found: {config_path}")
    except yaml.YAMLError as err:
        raise WorkshopError(f"Invalid YAML syntax in {config_path}:\n{err}")

    if not isinstance(data, dict):
        raise WorkshopError(
            f"{config_path} is empty or does not contain a YAML mapping."
        )

    return data


def validate_config(data: dict, repo_root: Path) -> dict:
    metadata = data.get("metadata")
    if not isinstance(metadata, dict):
        raise WorkshopError(
            "Metadata section is missing or empty in configuration file."
        )

    for metadata_field in ("title", "description"):
        value = metadata.get(metadata_field)
        if not isinstance(value, str) or not value.strip():
            raise WorkshopError(
                f"'metadata.{metadata_field}' must be a non-empty string."
            )

    environment = data.get("environment")
    if not isinstance(environment, dict):
        raise WorkshopError(
            "Environment section is missing or empty in configuration file."
        )

    template_name = environment.get("dockerfile_template")
    if not isinstance(template_name, str) or not template_name.strip():
        raise WorkshopError(
            "'environment.dockerfile_template' must be a non-empty string."
        )

    if "/" in template_name or "\\" in template_name or ".." in template_name:
        raise WorkshopError(f"Invalid dockerfile_template name: '{template_name}'")

    template_path = (
        repo_root / ".workshop" / "dockerfiles" / f"{template_name}.Dockerfile"
    )
    if not template_path.is_file():
        raise WorkshopError(
            f"Dockerfile template '{template_name}' not found at: {template_path}"
        )

    base_image = environment.get("base_image", "ubuntu:24.04")
    if not isinstance(base_image, str) or not base_image.strip():
        raise WorkshopError("'environment.base_image' must be a non-empty string.")
    environment["base_image"] = base_image

    deps = environment.setdefault("dependencies", {})
    if not isinstance(deps, dict):
        raise WorkshopError("'environment.dependencies' must be a mapping.")
    deps["apt"] = _validate_str_list(
        deps.get("apt", []), "environment.dependencies.apt"
    )
    deps["pip"] = _validate_str_list(
        deps.get("pip", []), "environment.dependencies.pip"
    )

    exercises = data.get("exercises")
    if not isinstance(exercises, list) or len(exercises) == 0:
        raise WorkshopError(
            "Exercises section is missing or empty in configuration file."
        )

    seen_ids: set[str] = set()

    for i, ex in enumerate(exercises, start=1):
        if not isinstance(ex, dict):
            raise WorkshopError(
                f"Exercise #{i} is missing or empty in configuration file."
            )

        ex_id = ex.get("id")
        if not isinstance(ex_id, str) or not ex_id.strip():
            raise WorkshopError(f"Exercise #{i} is missing a valid 'id' field.")

        if not re.match(r"^[a-z0-9-]+$", ex_id):
            raise WorkshopError(
                f"Exercise #{i} id '{ex_id}' must contain only lowercase letters, numbers, and hyphens."
            )

        if ex_id in seen_ids:
            raise WorkshopError(
                f"Duplicate exercise id '{ex_id}' found at Exercise #{i}."
            )
        seen_ids.add(ex_id)

        title = ex.get("title")
        if not isinstance(title, str) or not title.strip():
            raise WorkshopError(
                f"Exercise #{i} ('{ex_id}') must have a non-empty string 'title'."
            )

        summary = ex.get("summary", "")
        if not isinstance(summary, str):
            raise WorkshopError(
                f"Exercise #{i} ('{ex_id}') 'summary' must be a string."
            )
        ex["summary"] = summary

        ex["extra_dirs"] = _validate_str_list(
            ex.get("extra_dirs", []), f"exercises[{i}].extra_dirs"
        )
        ex["extra_files"] = _validate_extra_files(
            ex.get("extra_files", []), f"exercises[{i}].extra_files", repo_root
        )

    return data


def get_config(config_path: Path) -> dict:
    repo_root = config_path.resolve().parent
    raw_data = load_config(config_path)
    return validate_config(raw_data, repo_root)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    cfg = get_config(root / "workshop.yaml")
    print(
        f"OK: Loaded '{cfg['metadata']['title']}' ({len(cfg['exercises'])} exercises)"
    )

