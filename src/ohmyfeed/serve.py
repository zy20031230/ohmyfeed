"""Local HTTP server for browsing ohmyfeed output."""

from __future__ import annotations

import http.server
import functools
from pathlib import Path


class OhmyfeedHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP handler that serves from the output directory."""

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, format, *args):
        print(f"[ohmyfeed serve] {args[0]}")


def start_server(output_dir: Path, port: int = 8080) -> None:
    """Start a local HTTP server serving the output directory."""
    output_dir.mkdir(parents=True, exist_ok=True)

    handler = functools.partial(OhmyfeedHandler, directory=str(output_dir))
    server = http.server.HTTPServer(("127.0.0.1", port), handler)

    print(f"[ohmyfeed] Serving output at http://localhost:{port}")
    print(f"[ohmyfeed] Directory: {output_dir}")
    print("[ohmyfeed] Press Ctrl+C to stop")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[ohmyfeed] Server stopped")
        server.server_close()
