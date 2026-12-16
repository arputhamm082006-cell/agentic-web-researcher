#!/usr/bin/env python3
"""Generate OpenAPI schema and TypeScript types from FastAPI app.

Usage:
    python scripts/export_openapi.py
    python scripts/export_openapi.py --output api-types.ts
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Ensure apps/api is importable
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.openapi.utils import get_openapi
from app.main import app as fastapi_app


def export_openapi(
    output: Path | None = None,
    title: str | None = None,
    version: str | None = None,
) -> dict:
    """Generate and optionally write the OpenAPI schema."""
    openapi_schema = get_openapi(
        title=title or fastapi_app.title,
        version=version or fastapi_app.version,
        description=fastapi_app.description,
        routes=fastapi_app.routes,
    )

    if output:
        output.write_text(json.dumps(openapi_schema, indent=2), encoding="utf-8")
        print(f"OpenAPI schema written to {output}")

    return openapi_schema


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export OpenAPI schema from the FastAPI app."
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=ROOT / "apps/web/src/types/openapi.json",
        help="Output path for the OpenAPI JSON schema.",
    )
    parser.add_argument(
        "--title",
        type=str,
        help="Override OpenAPI title.",
    )
    parser.add_argument(
        "--version",
        type=str,
        help="Override OpenAPI version.",
    )
    args = parser.parse_args(argv)

    export_openapi(
        output=args.output,
        title=args.title,
        version=args.version,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
