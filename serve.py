#!/usr/bin/env python3
"""Minimal HTTP server for the Storage Encryption UI."""

import http.server
import os
import sys

PORT = 8765

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    handler = http.server.SimpleHTTPRequestHandler
    with http.server.HTTPServer(("", PORT), handler) as httpd:
        print(f"Serving on http://localhost:{PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down.")
            sys.exit(0)

if __name__ == "__main__":
    main()
