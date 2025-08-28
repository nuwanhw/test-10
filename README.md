## FastAPIMongoAPI

FastAPI REST API with MongoDB Atlas. Collections are dynamic via `{entity}` in the path. JSON bodies are stored as-is (no Pydantic). ObjectIds are returned as strings.

### Endpoints
- `GET /{entity}`: Get all documents
- `GET /{entity}/{item_id}`: Get document by ObjectId
- `POST /{entity}`: Create new document (body stored as-is)
- `PUT /{entity}/{item_id}`: Update document fields
- `GET /{entity}/filter?key=value&...`: Filter by query params (equality)
- `DELETE /{entity}/{item_id}`: Delete by ObjectId

### Run locally
```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell
pip install -r requirements.txt
python main.py
# visit http://localhost:8000/docs
```

### Push to GitHub (`test-3`)
```bash
git init
git remote set-url origin https://github.com/nuwanhw/test-3.git
git add .
git commit -m "Initial commit from Cursor AI"
git branch -M main
git push -u origin main
```

### Deploy on Render
- New Web Service from your GitHub repo
- Build Command: `pip install -r requirements.txt`
- Start Command: `python main.py`

