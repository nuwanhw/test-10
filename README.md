# FastAPIMongoAPI

FastAPI REST API with MongoDB Atlas integration. Collections/entities are dynamic and chosen via the URL path. Documents are stored as-is (no Pydantic models). ObjectIds are serialized to strings in responses.

## Endpoints

- `GET /{entity}`: Fetch all documents
- `GET /{entity}/{item_id}`: Fetch by MongoDB ObjectId
- `POST /{entity}`: Save a new JSON object (stored as-is)
- `PUT /{entity}/{item_id}`: Update fields of an existing document
- `GET /{entity}/filter?key=value&...`: Filter by query params (equality match)

## Run locally

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell
pip install -r requirements.txt
```

2. Start the server:

```bash
python main.py
# or
uvicorn main:app --host 0.0.0.0 --port 8000
```

3. Open `http://localhost:8000/docs` for interactive Swagger UI.

## GitHub

This project is configured to push to the repository `nuwanhw/test-6`.

```bash
git init
git remote set-url origin https://github.com/nuwanhw/test-6.git
git add .
git commit -m "Initial commit from Cursor AI"
git branch -M main
git push -u origin main
```

## Deploy on Render

1. Create a new Web Service on Render.
2. Use your GitHub repo (`nuwanhw/test-6`).
3. Set Runtime to Python.
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `python main.py`
6. Add environment variables if needed (not required for current hard-coded URI).


