# FastAPIMongoAPI

A FastAPI REST API with dynamic MongoDB collection access. JSON objects are saved as-is without Pydantic models.

## Run locally
```bash
python -m venv .venv
. .venv/Scripts/activate  # PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Docs: `http://localhost:8000/docs`

## Endpoints
- GET `/{entity}`
- GET `/{entity}/{item_id}`
- POST `/{entity}`
- PUT `/{entity}/{item_id}`
- GET `/{entity}/filter?key=value&...`
- DELETE `/{entity}/{item_id}`

## Push to GitHub (repo: test-8)
```bash
git config --global credential.helper manager-core
git init
git remote set-url origin https://github.com/nuwanhw/test-8.git
git add .
git commit -m "Initial commit from Cursor AI" || echo "Nothing to commit, skipping"
git branch -M main && git push -u origin main
```

## Deploy on Render
- Build: `pip install -r requirements.txt`
- Start: `python main.py`
- Port: `8000`
