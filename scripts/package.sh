#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

PLUGIN_DIR="."
DIFY_CLI="${DIFY_CLI:-dify}"

if ! command -v "$DIFY_CLI" >/dev/null 2>&1; then
  echo "dify CLI not found. Set DIFY_CLI or install dify-plugin-daemon." >&2
  exit 1
fi

VERSION="$(awk '/^version:/{gsub(/"/, "", $2); print $2; exit}' "$PLUGIN_DIR/manifest.yaml")"
mkdir -p "$PLUGIN_DIR/dist"

(
  cd "$PLUGIN_DIR"
  "$DIFY_CLI" plugin package . -o "dist/tiangang-ai-${VERSION}.difypkg"
)

echo "Package: $PLUGIN_DIR/dist/tiangang-ai-${VERSION}.difypkg"
