#!/usr/bin/env bash
set -e

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TOOL="/home/vaibhav/tools/tailwind-cli/node_modules/.bin/tailwindcss"

"$TOOL" -i "$ROOT/design/landing.css" -o "$ROOT/public/css/landing.css" --minify
"$TOOL" -i "$ROOT/design/demo-login.css" -o "$ROOT/public/css/demo-login.css" --minify
