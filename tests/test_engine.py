import shutil
import sys
from pathlib import Path

import pytest

ENGINE_DIR = Path(__file__).resolve().parents[1] / ".workshop" / "engine"
sys.path.insert(0, str(ENGINE_DIR))

from config import WorkshopError, get_config
from scaffolder import scaffold, update


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    repo_root = Path(__file__).resolve().parents[1]

    src_template = repo_root / ".workshop" / "dockerfiles" / "mixed.Dockerfile"
    dst_dockerfiles = tmp_path / ".workshop" / "dockerfiles"
    dst_dockerfiles.mkdir(parents=True)
    shutil.copy(src_template, dst_dockerfiles / "mixed.Dockerfile")

    dst_common = tmp_path / ".workshop" / "commonfiles"
    dst_common.mkdir(parents=True)
    (dst_common / "Makefile").write_text("all:\n\t@true\n", encoding="utf-8")
    (dst_common / ".gitkeep").write_text("", encoding="utf-8")

    return tmp_path


def test_validation_rejects_string_lists(workspace: Path) -> None:
    cfg_file = workspace / "workshop.yaml"
    cfg_file.write_text(
        """
metadata:
  title: "Test"
  description: "Desc"
environment:
  dockerfile_template: "mixed"
  dependencies:
    apt: "gdb"
exercises:
  - id: "ex-one"
    title: "One"
""",
        encoding="utf-8",
    )
    with pytest.raises(WorkshopError, match="environment.dependencies.apt"):
        get_config(cfg_file)


def test_validation_rejects_string_extra_dirs(workspace: Path) -> None:
    cfg_file = workspace / "workshop.yaml"
    cfg_file.write_text(
        """
metadata:
  title: "Test"
  description: "Desc"
environment:
  dockerfile_template: "mixed"
exercises:
  - id: "ex-one"
    title: "One"
    extra_dirs: "src"
""",
        encoding="utf-8",
    )
    with pytest.raises(WorkshopError, match="extra_dirs"):
        get_config(cfg_file)


def test_validation_rejects_invalid_extra_files(workspace: Path) -> None:
    cfg_file = workspace / "workshop.yaml"
    cfg_file.write_text(
        """
metadata:
  title: "Test"
  description: "Desc"
environment:
  dockerfile_template: "mixed"
exercises:
  - id: "ex-one"
    title: "One"
    extra_files:
      - path: "/abs/path.c"
        content: "int main() {}"
""",
        encoding="utf-8",
    )
    with pytest.raises(WorkshopError, match="relative path"):
        get_config(cfg_file)


def test_scaffold_common_files_extra_files_and_empty_deps(workspace: Path) -> None:
    tpl_dir = workspace / ".workshop" / "templates"
    tpl_dir.mkdir(parents=True)
    (tpl_dir / "starter.py").write_text("print('from template')\n", encoding="utf-8")

    cfg_file = workspace / "workshop.yaml"
    cfg_file.write_text(
        r"""
metadata:
  title: "Demo Workshop"
  description: "Testing commonfiles, extra_files, and empty deps"
environment:
  dockerfile_template: "mixed"
exercises:
  - id: "intro"
    title: "Intro | Setup"
    summary: "First | step"
    extra_dirs: ["src"]
    extra_files:
      - path: "src/main.c"
        content: "int main(void) { return 0; }\n"
      - path: "run.py"
        template: ".workshop/templates/starter.py"
""",
        encoding="utf-8",
    )
    (workspace / "README.md").write_text("# Custom Header\n", encoding="utf-8")

    cfg = get_config(cfg_file)
    scaffold(workspace, cfg)

    dockerfile = (workspace / "Dockerfile").read_text(encoding="utf-8")
    assert "FROM ubuntu:24.04" in dockerfile
    assert "{{APT_PACKAGES}}" not in dockerfile
    assert "pip3 install" not in dockerfile

    ex_dir = workspace / "exercises" / "01-intro"
    assert (ex_dir / "Makefile").is_file()
    assert not (ex_dir / ".gitkeep").exists()
    assert (ex_dir / "src" / "main.c").read_text(encoding="utf-8") == (
        "int main(void) { return 0; }\n"
    )
    assert (ex_dir / "run.py").read_text(encoding="utf-8") == "print('from template')\n"

    ex_readme = ex_dir / "README.md"
    ex_readme.write_text("Custom instructions\n", encoding="utf-8")
    (ex_dir / "src" / "main.c").write_text("// student solution\n", encoding="utf-8")

    update(workspace, cfg)
    assert ex_readme.read_text(encoding="utf-8") == "Custom instructions\n"
    assert (ex_dir / "src" / "main.c").read_text(
        encoding="utf-8"
    ) == "// student solution\n"

    root_readme = (workspace / "README.md").read_text(encoding="utf-8")
    assert "# Custom Header" in root_readme
    assert (
        r"| 01 | [Intro \| Setup](./exercises/01-intro/) | First \| step |"
        in root_readme
    )


def test_dockerfile_overwrite_requires_force(workspace: Path) -> None:
    cfg_file = workspace / "workshop.yaml"
    cfg_file.write_text(
        """
metadata:
  title: "Demo"
  description: "Desc"
environment:
  dockerfile_template: "mixed"
exercises:
  - id: "alpha"
    title: "Alpha"
""",
        encoding="utf-8",
    )
    cfg = get_config(cfg_file)
    scaffold(workspace, cfg)

    dockerfile_path = workspace / "Dockerfile"
    dockerfile_path.write_text("FROM custom:latest\n", encoding="utf-8")

    with pytest.raises(WorkshopError, match="--force"):
        update(workspace, cfg)

    update(workspace, cfg, force=True)
    assert "FROM ubuntu:24.04" in dockerfile_path.read_text(encoding="utf-8")


def test_update_reorders_exercises(workspace: Path) -> None:
    cfg_file = workspace / "workshop.yaml"
    cfg_file.write_text(
        """
metadata:
  title: "Demo"
  description: "Desc"
environment:
  dockerfile_template: "mixed"
exercises:
  - id: "alpha"
    title: "Alpha"
  - id: "beta"
    title: "Beta"
""",
        encoding="utf-8",
    )
    scaffold(workspace, get_config(cfg_file))
    (workspace / "exercises" / "01-alpha" / "notes.txt").write_text(
        "alpha-data", encoding="utf-8"
    )
    (workspace / "exercises" / "02-beta" / "notes.txt").write_text(
        "beta-data", encoding="utf-8"
    )

    cfg_file.write_text(
        """
metadata:
  title: "Demo"
  description: "Desc"
environment:
  dockerfile_template: "mixed"
exercises:
  - id: "beta"
    title: "Beta"
  - id: "alpha"
    title: "Alpha"
""",
        encoding="utf-8",
    )
    update(workspace, get_config(cfg_file))

    assert (workspace / "exercises" / "01-beta" / "notes.txt").read_text(
        encoding="utf-8"
    ) == "beta-data"
    assert (workspace / "exercises" / "02-alpha" / "notes.txt").read_text(
        encoding="utf-8"
    ) == "alpha-data"
