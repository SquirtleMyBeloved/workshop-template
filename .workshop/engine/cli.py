import argparse
import sys
from pathlib import Path

try:
    from .config import WorkshopError, get_config
    from .scaffolder import scaffold, update
except ImportError:
    from config import WorkshopError, get_config
    from scaffolder import scaffold, update

DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "workshop.yaml"


def main() -> int:
    parser = argparse.ArgumentParser(description="Workshop management CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    for cmd in ("scaffold", "update"):
        sub = subparsers.add_parser(cmd)
        sub.add_argument(
            "--config",
            type=Path,
            default=DEFAULT_CONFIG,
            help=f"Path to workshop.yaml (default: {DEFAULT_CONFIG})",
        )
        sub.add_argument(
            "--force",
            action="store_true",
            help="Overwrite Dockerfile even if it has local modifications",
        )

    args = parser.parse_args()
    config_path = args.config.resolve()
    repo_root = config_path.parent

    try:
        config = get_config(config_path)
        if args.command == "scaffold":
            scaffold(repo_root, config, force=args.force)
        elif args.command == "update":
            update(repo_root, config, force=args.force)
    except WorkshopError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

