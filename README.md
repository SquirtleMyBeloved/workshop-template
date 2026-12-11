# workshop-template

Declarative template repository for building containerized coding workshops from a single `workshop.yaml` configuration.

## Requirements

- **Python 3.10+** with `PyYAML` (`pip install -r requirements.txt`)
- **Docker** (for building and running the workshop environment)
- **GNU Make** (optional, for shortcut targets)

## Quick Start

1. Fork or clone this repository.
2. Edit `workshop.yaml` to define your workshop metadata, container dependencies, and exercises.
3. Generate the `Dockerfile`, exercise folders, and exercise index:
   ```bash
   make scaffold
   ```
4. Generate the input files, src folders, reference files
5. Build and enter the workshop container:
   ```bash
   make build && make shell
   ```

## Repository Layout

```text
├── workshop.yaml              # Declarative workshop specification
├── Dockerfile                 # Generated from .workshop/dockerfiles/<template>.Dockerfile
├── Makefile                   # Entry points (scaffold, update, build, shell)
├── 01-<exercise-id>/          # Generated exercise directories (with commonfiles + extra_files)
│   └── README.md
└── .workshop/
    ├── commonfiles/           # Shared starter files copied into every exercise
    ├── dockerfiles/           # Base Dockerfile templates (mixed.Dockerfile)
    └── engine/                # Validation, CLI, and scaffolding engine
```

## Exercises

<!-- WORKSHOP_EXERCISES_START -->
<!-- WORKSHOP_EXERCISES_END -->

