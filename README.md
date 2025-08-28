## FastAPIMongoAPI

FastAPI REST API with MongoDB Atlas. Dynamic collection/entity via path parameter. JSON bodies are stored as-is (no models). All responses serialize `_id` to string.

### Endpoints
- `GET /{entity}`: Fetch all documents
- `GET /{entity}/id/{item_id}`: Fetch document by ObjectId
- `POST /{entity}`: Save new JSON object as-is
- `PUT /{entity}/{item_id}`: Update document by ObjectId
- `GET /{entity}/filter`: Fetch documents by dynamic query params with type inference
- `DELETE /{entity}/{item_id}`: Delete by ObjectId

### Run locally
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

MongoDB connection is configured in `main.py` using MongoDB Atlas.

### Deploy to Render
1. Push this repo to GitHub (e.g., `https://github.com/nuwanhw/test-10`).
2. Create a new Render Web Service:
   - Build command: `pip install -r requirements.txt`
   - Start command: `python main.py`
3. Set environment as needed. The app listens on `PORT` env var for Render.

### Notes
- Filter endpoint type inference converts `"true"/"false"` to booleans, numbers to `int`/`float`, keeps `_id` as string.
- CORS is enabled for all origins, headers, and methods, with an HTTP middleware adding headers on every response.


