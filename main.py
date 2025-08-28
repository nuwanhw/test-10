import os
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware  # noqa: F401 (required by spec)
from pymongo import MongoClient
from bson import ObjectId


MONGODB_URI = "mongodb+srv://nuwanwp:zXi15ByhNUNFEOOD@cluster0.gjas8wj.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
MONGODB_DB = "fastapi_mongo_api"


client = MongoClient(MONGODB_URI)
db = client[MONGODB_DB]


app = FastAPI(title="FastAPIMongoAPI")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_cors_headers(request, call_next):
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response


def serialize_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    if "_id" in doc and isinstance(doc["_id"], ObjectId):
        doc["_id"] = str(doc["_id"])
    return doc


def parse_object_id(item_id: str) -> ObjectId:
    try:
        return ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ObjectId")


@app.get("/{entity}")
async def get_all(entity: str) -> List[Dict[str, Any]]:
    collection = db[entity]
    docs = list(collection.find())
    return [serialize_doc(doc) for doc in docs]


@app.get("/{entity}/{item_id}")
async def get_by_id(entity: str, item_id: str) -> Dict[str, Any]:
    collection = db[entity]
    oid = parse_object_id(item_id)
    doc = collection.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="Item not found")
    return serialize_doc(doc)


@app.post("/{entity}")
async def save_new(entity: str, request: Request) -> Dict[str, Any]:
    body = await request.json()
    if not isinstance(body, dict):
        raise HTTPException(status_code=400, detail="Body must be a JSON object")
    collection = db[entity]
    result = collection.insert_one(body)
    body["_id"] = str(result.inserted_id)
    return body


@app.put("/{entity}/{item_id}")
async def update_item(entity: str, item_id: str, request: Request) -> Dict[str, Any]:
    body = await request.json()
    if not isinstance(body, dict):
        raise HTTPException(status_code=400, detail="Body must be a JSON object")
    collection = db[entity]
    oid = parse_object_id(item_id)
    update_result = collection.update_one({"_id": oid}, {"$set": body})
    if update_result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    doc = collection.find_one({"_id": oid})
    return serialize_doc(doc)


@app.get("/{entity}/filter")
async def get_filtered(entity: str, request: Request) -> List[Dict[str, Any]]:
    collection = db[entity]
    # Convert query params to dict; simple equality filters only
    filters: Dict[str, Any] = dict(request.query_params)
    # Remove reserved FastAPI path params if present
    filters.pop("entity", None)
    # Convert any potential _id filter to ObjectId when valid
    if "_id" in filters:
        try:
            filters["_id"] = ObjectId(filters["_id"])
        except Exception:
            # If invalid _id, no results should match
            return []
    docs = list(collection.find(filters))
    return [serialize_doc(doc) for doc in docs]


@app.delete("/{entity}/{item_id}")
async def delete_by_id(entity: str, item_id: str) -> Dict[str, Any]:
    collection = db[entity]
    oid = parse_object_id(item_id)
    delete_result = collection.delete_one({"_id": oid})
    if delete_result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"deleted": True, "_id": item_id}


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)


