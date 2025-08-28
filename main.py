import os
from typing import Any, Dict, List

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware  # noqa: F401  (import required by spec)

from bson import ObjectId
from pymongo import MongoClient


# Configuration (hardcoded per spec)
MONGODB_URI = "mongodb+srv://nuwanwp:zXi15ByhNUNFEOOD@cluster0.gjas8wj.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
MONGODB_DB = "fastapi_mongo_api"


def get_database_client() -> MongoClient:
    client = MongoClient(MONGODB_URI)
    return client


client = get_database_client()
db = client[MONGODB_DB]


def serialize_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    if doc is None:
        return doc
    if "_id" in doc and isinstance(doc["_id"], ObjectId):
        doc["_id"] = str(doc["_id"])
    return doc


def serialize_docs(docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [serialize_doc(d) for d in docs]


def coerce_query_value(key: str, value: str) -> Any:
    # Best-effort coercion for common types
    if key in {"_id", "id"}:
        try:
            return ObjectId(value)
        except Exception:
            return value
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    try:
        if "." in value:
            return float(value)
        return int(value)
    except Exception:
        return value


app = FastAPI(title="FastAPIMongoAPI")


# CORS middleware (per spec)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Custom middleware to always include CORS headers (per spec)
@app.middleware("http")
async def add_cors_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response


@app.get("/{entity}")
def get_all(entity: str):
    collection = db[entity]
    items = list(collection.find())
    return serialize_docs(items)


@app.get("/{entity}/{item_id}")
def get_by_id(entity: str, item_id: str):
    collection = db[entity]
    try:
        oid = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ObjectId")
    item = collection.find_one({"_id": oid})
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return serialize_doc(item)


@app.post("/{entity}")
def save_new(entity: str, body: Dict[str, Any] = Body(...)):
    collection = db[entity]
    # Save exactly as received
    result = collection.insert_one(body)
    saved = collection.find_one({"_id": result.inserted_id})
    return serialize_doc(saved)


@app.put("/{entity}/{item_id}")
def update_by_id(entity: str, item_id: str, body: Dict[str, Any] = Body(...)):
    collection = db[entity]
    try:
        oid = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ObjectId")
    # Update with provided fields only
    result = collection.update_one({"_id": oid}, {"$set": body})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    updated = collection.find_one({"_id": oid})
    return serialize_doc(updated)


@app.get("/{entity}/filter")
def get_filtered(entity: str, request: Request):
    collection = db[entity]
    # Convert query params to dict and coerce common types
    query: Dict[str, Any] = {}
    for key, value in request.query_params.multi_items():
        # If repeated keys, prefer last occurrence (simple strategy)
        query[key] = coerce_query_value(key, value)
    items = list(collection.find(query))
    return serialize_docs(items)


@app.delete("/{entity}/{item_id}")
def delete_by_id(entity: str, item_id: str):
    collection = db[entity]
    try:
        oid = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ObjectId")
    result = collection.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"deleted": True, "_id": item_id}


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)


