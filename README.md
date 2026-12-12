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
4. Generate the input files
   ```bash
   make inputs
   ```
5. Write and solve the exercises.
   Note: -python and rust projects need a source file named 'main'.
         -All source files should be in the root of the exercises directory.
6. Generate solution and src directories. Create reference texts.
   ```bash
   make src
   ```

   Note: src files are regenerated whenever 'make src' is run.

   ```bash
   make reference
   ```

7. Run the checker
   ```bash
   make check
   ```

8. Build and enter the workshop container:
   ```bash
   make build && make shell
   ```

## Repository Layout

```text
├── workshop.yaml              # Declarative workshop specification
├── Dockerfile                 # Generated from .workshop/dockerfiles/<template>.Dockerfile
├── Makefile                   # Entry points (scaffold, update, build, shell)
├── exercises/                 # Generated exercise directories (with commonfiles + extra_files)
│   ├── 01-<exercise-id>/
│   │   ├── solution/
│   │   └── src/
│   └── 02-<exercise-id>/
│       ├── solution/
│       └── src/
├── inputs/                    # Generated input directories
│   ├── 01-<exercise-id>/
│   │   └── input.txt
│   └── 02-<exercise-id>/
│       └── input.txt
└── .workshop/
    ├── commonfiles/           # Shared starter files copied into every exercise
    ├── dockerfiles/           # Base Dockerfile templates (mixed.Dockerfile)
    └── engine/                # Validation, CLI, and scaffolding engine
```

## Exercises

<!-- WORKSHOP_EXERCISES_START -->
| # | Exercise | Goal |
| :--- | :--- | :--- |
| 01 | [Environment & Build Sanity Check](./exercises/01-setup-check/) | Verify compiler, Python runtime, and tool setup. |
| 02 | [Custom Arena Allocator](./exercises/02-memory-allocator/) | Implement a fixed-block arena allocator in C++. |
| 03 | [Python-to-C++ Pipe Bridge](./exercises/03-ipc-pipeline/) | Stream data from a Python producer to a C++ consumer. |
<!-- WORKSHOP_EXERCISES_END -->
