"""CLI entrypoint for OpenAPI export, config checks, and demo seeding."""

import argparse
import json
from pathlib import Path

from app.api.main import create_app
from app.infrastructure.settings import get_settings


def _export_openapi(out_path: Path) -> None:
    app = create_app()
    schema = app.openapi()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    subparsers = parser.add_subparsers(dest="command", required=True)

    export_parser = subparsers.add_parser("export-openapi", help="Write FastAPI OpenAPI JSON.")
    export_parser.add_argument("--out", type=Path, required=True)

    subparsers.add_parser("check-config", help="Validate environment settings.")
    subparsers.add_parser("seed-demo", help="Seed deterministic demo data (implemented in M1).")

    args = parser.parse_args()
    if args.command == "export-openapi":
        _export_openapi(args.out)
    elif args.command == "check-config":
        settings = get_settings()
        print(
            f"Config OK: app={settings.APP_NAME} "
            f"mode={settings.APP_MODE} env={settings.ENVIRONMENT}"
        )
    elif args.command == "seed-demo":
        raise SystemExit("seed-demo will be implemented in M1.")


if __name__ == "__main__":
    main()
