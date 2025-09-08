# PowerShell
Set-Location "$PSScriptRoot\..\apps\api"
# Uses py launcher if available, otherwise python
if (Get-Command py -ErrorAction SilentlyContinue) {
  py -3 -m venv .venv
} else {
  python -m venv .venv
}
. .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
