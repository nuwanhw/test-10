from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from pymongo import MongoClient
from bson import ObjectId
from typing import Any, Dict, List
import os
import uvicorn


# MongoDB configuration
MONGODB_URI = "mongodb+srv://nuwanwp:zXi15ByhNUNFEOOD@cluster0.gjas8wj.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
MONGODB_DB = "fastapi_mongo_api"


app = FastAPI(title="FastAPIMongoAPI")


# CORS middleware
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


# Mongo client and database
mongo_client: MongoClient = MongoClient(MONGODB_URI)
db = mongo_client[MONGODB_DB]


def serialize_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    if doc is None:
        return doc
    result = dict(doc)
    if "_id" in result and isinstance(result.get("_id"), ObjectId):
        result["_id"] = str(result["_id"])
    return result


def serialize_docs(documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [serialize_doc(doc) for doc in documents]


def get_collection(entity: str):
    return db[entity]


@app.get("/{entity}")
def get_all(entity: str):
    collection = get_collection(entity)
    items = list(collection.find())
    return serialize_docs(items)


@app.get("/{entity}/{item_id}")
def get_by_id(entity: str, item_id: str):
    collection = get_collection(entity)
    try:
        object_id = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ObjectId")
    item = collection.find_one({"_id": object_id})
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return serialize_doc(item)


@app.post("/{entity}")
async def save_new(entity: str, request: Request):
    collection = get_collection(entity)
    try:
        payload: Dict[str, Any] = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Request body must be a JSON object")
    result = collection.insert_one(payload)
    saved = collection.find_one({"_id": result.inserted_id})
    return serialize_doc(saved)


@app.put("/{entity}/{item_id}")
async def update_item(entity: str, item_id: str, request: Request):
    collection = get_collection(entity)
    try:
        object_id = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ObjectId")
    try:
        update_fields: Dict[str, Any] = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")
    if not isinstance(update_fields, dict):
        raise HTTPException(status_code=400, detail="Request body must be a JSON object")
    result = collection.update_one({"_id": object_id}, {"$set": update_fields})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    updated = collection.find_one({"_id": object_id})
    return serialize_doc(updated)


@app.get("/{entity}/filter")
def get_filtered(entity: str, request: Request):
    collection = get_collection(entity)
    query_params = dict(request.query_params.multi_items())
    mongo_filter: Dict[str, Any] = {}
    for key, value in query_params.items():
        if key == "_id":
            try:
                mongo_filter["_id"] = ObjectId(value)
            except Exception:
                return []
        else:
            mongo_filter[key] = value
    items = list(collection.find(mongo_filter))
    return serialize_docs(items)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)


