#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../apps/web"
if ! command -v npm >/dev/null 2>&1; then
  echo "npm not found. Install Node.js 18+."; exit 1
fi
echo "NEXT_PUBLIC_API_BASE=http://localhost:8080" > .env.local
npm i
npm run dev
