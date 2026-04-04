"""CLI entry point for ohmyfeed."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent.parent


def main():
    parser = argparse.ArgumentParser(
        prog="ohmyfeed",
        description="Personal intelligent feed aggregation",
    )
    subparsers = parser.add_subparsers(dest="command")

    # fetch command
    fetch_parser = subparsers.add_parser("fetch", help="Fetch all configured sources")
    fetch_parser.add_argument(
        "--date", default=date.today().isoformat(), help="Date string (YYYY-MM-DD)"
    )
    fetch_parser.add_argument(
        "--config", default=str(ROOT_DIR / "feeds.yaml"), help="Path to feeds.yaml"
    )
    fetch_parser.add_argument(
        "--data-dir", default=str(ROOT_DIR / "data"), help="Path to data directory"
    )

    # serve command
    serve_parser = subparsers.add_parser("serve", help="Start local HTTP server")
    serve_parser.add_argument(
        "--port", type=int, default=8080, help="Port number"
    )
    serve_parser.add_argument(
        "--output-dir", default=str(ROOT_DIR / "output"), help="Output directory"
    )

    # kb command
    kb_parser = subparsers.add_parser("kb", help="Knowledge base operations")
    kb_sub = kb_parser.add_subparsers(dest="kb_command")

    kb_compile = kb_sub.add_parser("compile", help="Compile raw/ into kb/")
    kb_compile.add_argument(
        "--date", default=date.today().isoformat(), help="Date to compile (YYYY-MM-DD)"
    )

    kb_ingest = kb_sub.add_parser("ingest", help="Process clipped/ inbox")

    kb_rebuild = kb_sub.add_parser("rebuild-index", help="Rebuild kb/_index.md")

    args = parser.parse_args()

    if args.command == "fetch":
        cmd_fetch(args)
    elif args.command == "serve":
        cmd_serve(args)
    elif args.command == "kb":
        cmd_kb(args)
    else:
        parser.print_help()


def cmd_fetch(args):
    """Execute fetch pipeline."""
    from ohmyfeed.config import load_feeds_config
    from ohmyfeed.fetch_pipeline import run_fetch_pipeline

    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: config file not found: {config_path}")
        sys.exit(1)

    config = load_feeds_config(config_path)
    print(f"[ohmyfeed] Loaded {len(config.sources)} sources, {len(config.interests)} interests")

    result = run_fetch_pipeline(
        config,
        data_dir=Path(args.data_dir),
        date_str=args.date,
    )
    print(f"[ohmyfeed] Done. {len(result.items)} items saved to data/raw/{args.date}/items.json")


def cmd_serve(args):
    """Start local HTTP server for browsing output."""
    from ohmyfeed.serve import start_server
    start_server(output_dir=Path(args.output_dir), port=args.port)


def cmd_kb(args):
    """Knowledge base operations."""
    if args.kb_command == "rebuild-index":
        from ohmyfeed.kb import rebuild_index
        path = rebuild_index()
        print(f"[ohmyfeed] Index rebuilt: {path}")
    elif args.kb_command == "compile":
        from ohmyfeed.kb.ingest import scan_raw_items, scan_clipped_items
        raw_dir = ROOT_DIR / "raw"
        items = scan_raw_items(raw_dir, date_str=args.date)
        clipped = scan_clipped_items(raw_dir)
        print(f"[ohmyfeed] Found {len(items)} raw items + {len(clipped)} clipped items to compile")
    elif args.kb_command == "ingest":
        from ohmyfeed.kb.ingest import scan_clipped_items
        raw_dir = ROOT_DIR / "raw"
        clipped = scan_clipped_items(raw_dir)
        print(f"[ohmyfeed] Found {len(clipped)} un-ingested clipped items")
        for item in clipped:
            print(f"  - {item.get('title', 'Untitled')} ({item.get('url', 'no url')})")
    else:
        print("Usage: ohmyfeed kb {compile|ingest|rebuild-index}")


if __name__ == "__main__":
    main()
