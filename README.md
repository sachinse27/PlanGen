# PlanGen (SQLite local)

## Quick start (macOS/Linux, zsh/bash)
1. Run API:
   ```bash
   ./scripts/run_api_mac.sh
   ```
   Health check: http://localhost:8080/health

2. Create a workspace (new terminal):
   ```bash
   curl -X POST 'http://localhost:8080/workspaces?name=Local%20Workspace'
   ```

3. Run Web (new terminal):
   ```bash
   ./scripts/run_web_mac.sh
   ```
   Open http://localhost:3000/dashboard

## Windows (PowerShell)
1. API:
   ```powershell
   .\scriptsun_api_win.ps1
   ```
2. Web (PowerShell, in `apps\web`):
   ```powershell
   npm i
   echo NEXT_PUBLIC_API_BASE=http://localhost:8080 > .env.local
   npm run dev
   ```

> No Docker and no Postgres needed. If you don't set `OPENAI_API_KEY` in `infra/example.env`, the API returns stub cards for end-to-end testing.
