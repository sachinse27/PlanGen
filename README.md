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

## Technical Documentation

### Recent Updates & Critical Fixes (September 2025)
- **[Technical Updates 2025](TECHNICAL_UPDATES_2025.md)** - Critical bug fixes and reliability improvements
- **[Async Migration Summary](ASYNC_MIGRATION_SUMMARY.md)** - 3x performance improvement with async/await patterns
- **[Chunked Processing Optimizations](CHUNKED_PROCESSING_OPTIMIZATIONS.md)** - 70%+ reduction in processing time

### Key Features
- **MCAT Flashcard Generation**: AI-powered flashcard creation for medical education
- **Multi-Subject Analysis**: Automatic content analysis and subject detection
- **Export Support**: Anki APKG format with intelligent image selection
- **Performance Optimized**: Async processing and chunked content handling
- **Local Development**: SQLite-based with no external dependencies required
