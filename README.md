# FastAPIMongoAPI

Dynamic FastAPI + MongoDB REST API. Collections are selected via `/{entity}` and JSON is saved as-is.

## Features
- Dynamic entity routing
- Endpoints: GET all, GET by id, POST save, PUT update, GET filter, DELETE by id
- `_id` serialized to string
- CORS enabled

## Local Run
```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

## Endpoints
- GET `/{entity}`
- GET `/{entity}/{item_id}`
- POST `/{entity}`
- PUT `/{entity}/{item_id}`
- GET `/{entity}/filter?key=value`
- DELETE `/{entity}/{item_id}`

## Deploy on Render
- Build: `pip install -r requirements.txt`
- Start: `python main.py`

## Push to GitHub
```bash
git config --global credential.helper manager-core

git init
git remote set-url origin https://github.com/nuwanhw/test-8.git

git add .
git commit -m "Initial commit from Cursor AI" || echo "Nothing to commit, skipping"

git branch -M main && git push -u origin main
```
