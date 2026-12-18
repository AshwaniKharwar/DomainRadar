"""CLI entrypoint for OpenAPI export, config checks, and demo seeding."""

import argparse
import asyncio
import json
from pathlib import Path

from app.api.main import create_app
from app.composition import build_container
from app.infrastructure.settings import get_settings
from app.seed import seed_demo_catalog


def _export_openapi(out_path: Path) -> None:
    app = create_app()
    schema = app.openapi()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")


async def _run_seed_demo() -> None:
    settings = get_settings()
    if settings.APP_MODE != "demo":
        raise SystemExit("Refusing to seed demo data when APP_MODE != demo.")
    container = build_container(settings, use_null_pool=True)
    try:
        summary = await seed_demo_catalog(container.session_factory)
        print(f"Demo seed complete: {summary}")
    finally:
        await container.close()


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    subparsers = parser.add_subparsers(dest="command", required=True)

    export_parser = subparsers.add_parser("export-openapi", help="Write FastAPI OpenAPI JSON.")
    export_parser.add_argument("--out", type=Path, required=True)

    subparsers.add_parser("check-config", help="Validate environment settings.")
    subparsers.add_parser("seed-demo", help="Seed deterministic demo data (APP_MODE=demo).")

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
        asyncio.run(_run_seed_demo())


if __name__ == "__main__":
    main()
