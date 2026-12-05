from config import get_config
from pathlib import Path
import argparse
import sys
from config import get_config, WorkshopError
from scaffolder import scaffold, update

def main() -> int:
    parser = argparse.ArgumentParser(description="Workshop management CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    for cmd in ("scaffold", "update"):
        sub = subparsers.add_parser(cmd)
        sub.add_argument(
            "--config",
            default="workshop.yaml",
            help="Path to workshop.yaml (default: workshop.yaml)",
        )

    args = parser.parse_args()
    config_path = Path(args.config).resolve()
    repo_root = config_path.parent

    try:
        config = get_config(config_path)
        if args.command == "scaffold":
            scaffold(repo_root, config)
        elif args.command == "update":
            update(repo_root, config)
    except WorkshopError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())