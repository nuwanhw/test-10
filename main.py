from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient, ReturnDocument
from bson import ObjectId
from typing import Any, Dict, List
import os
import uvicorn


MONGODB_URI = "mongodb+srv://nuwanwp:zXi15ByhNUNFEOOD@cluster0.gjas8wj.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
MONGODB_DB = "fastapi_mongo_api"


def serialize_doc(document: Dict[str, Any]) -> Dict[str, Any]:
    if not document:
        return document
    doc = dict(document)
    if "_id" in doc and isinstance(doc["_id"], ObjectId):
        doc["_id"] = str(doc["_id"])
    return doc


def serialize_docs(documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [serialize_doc(doc) for doc in documents]


def infer_type(value: str):
    lower = value.lower()
    if lower == "true":
        return True
    if lower == "false":
        return False
    try:
        if value.isdigit() or (value.startswith("-") and value[1:].isdigit()):
            return int(value)
    except Exception:
        pass
    try:
        return float(value)
    except Exception:
        return value


app = FastAPI(title="FastAPIMongoAPI")

# Global CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_cors_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response


client = MongoClient(MONGODB_URI)
db = client[MONGODB_DB]


@app.get("/{entity}")
async def get_all(entity: str):
    collection = db[entity]
    items = list(collection.find({}))
    return serialize_docs(items)


@app.get("/{entity}/id/{item_id}")
async def get_by_id(entity: str, item_id: str):
    try:
        oid = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ObjectId")

    collection = db[entity]
    doc = collection.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="Item not found")
    return serialize_doc(doc)


@app.post("/{entity}")
async def save_new(entity: str, request: Request):
    body = await request.json()
    if not isinstance(body, dict):
        raise HTTPException(status_code=400, detail="Body must be a JSON object")

    collection = db[entity]
    result = collection.insert_one(body)
    created = collection.find_one({"_id": result.inserted_id})
    return serialize_doc(created)


@app.put("/{entity}/{item_id}")
async def update_item(entity: str, item_id: str, request: Request):
    try:
        oid = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ObjectId")

    body = await request.json()
    if not isinstance(body, dict):
        raise HTTPException(status_code=400, detail="Body must be a JSON object")

    collection = db[entity]
    updated = collection.find_one_and_update(
        {"_id": oid},
        {"$set": body},
        return_document=ReturnDocument.AFTER,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Item not found")
    return serialize_doc(updated)


@app.get("/{entity}/filter")
async def get_filtered(entity: str, request: Request):
    # Build filters from query params with type inference
    filters: Dict[str, Any] = {}
    for key, value in request.query_params.multi_items():
        if key == "_id":
            filters[key] = value  # keep as string per requirement
        else:
            filters[key] = infer_type(value)

    collection = db[entity]
    docs = list(collection.find(filters))
    return serialize_docs(docs)


@app.delete("/{entity}/{item_id}")
async def delete_by_id(entity: str, item_id: str):
    try:
        oid = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ObjectId")

    collection = db[entity]
    deleted = collection.find_one_and_delete({"_id": oid})
    if not deleted:
        raise HTTPException(status_code=404, detail="Item not found")
    return serialize_doc(deleted)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)


