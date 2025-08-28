## FastAPIMongoAPI

FastAPI REST API with MongoDB Atlas integration. Collections/entities are dynamic and chosen via the URL path. Documents are stored as-is (no Pydantic models). ObjectIds are serialized to strings in responses.

### Endpoints
- `GET /{entity}`: Fetch all documents
- `GET /{entity}/{item_id}`: Fetch by MongoDB ObjectId
- `POST /{entity}`: Save a new JSON object (stored as-is)
- `PUT /{entity}/{item_id}`: Update fields of an existing document
- `GET /{entity}/filter?key=value&...`: Filter by query params (equality match)

### Run locally
```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell
pip install -r requirements.txt
python main.py
# visit http://localhost:8000/docs
```

### Push to GitHub (`test-6`)
```bash
git init
git remote set-url origin https://github.com/nuwanhw/test-6.git
git add .
git commit -m "Initial commit from Cursor AI"
git branch -M main
git push -u origin main
```

### Deploy on Render
- New Web Service from your GitHub repo (`nuwanhw/test-6`)
- Build Command: `pip install -r requirements.txt`
- Start Command: `python main.py`


