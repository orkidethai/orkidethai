#!/usr/bin/env bash
# Preview the site locally, built the same way GitHub Pages builds it
# (GitHub's own Jekyll image), at http://localhost:4000
#
# Rebuilds automatically when a file changes; reload the browser to see it.
# Stop with Ctrl+C. Needs podman.
set -euo pipefail
cd "$(dirname "$0")/.."

exec podman run --rm --init -p 127.0.0.1:4000:4000 \
  -v "$PWD":/src:ro,Z \
  --entrypoint jekyll \
  ghcr.io/actions/jekyll-build-pages:v1.0.13 \
  serve --source /src --destination /tmp/site \
  --host 0.0.0.0 --port 4000 --watch --force_polling
