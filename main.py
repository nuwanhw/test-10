from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from bson import ObjectId
from typing import Any, Dict, List
import os
import uvicorn


# MongoDB configuration
MONGODB_URI = "mongodb+srv://nuwanwp:zXi15ByhNUNFEOOD@cluster0.gjas8wj.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
MONGODB_DB = "fastapi_mongo_api"


# Initialize FastAPI app
app = FastAPI(title="FastAPIMongoAPI")


# CORS - allow all
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Mongo client and db
mongo_client: MongoClient = MongoClient(MONGODB_URI)
db = mongo_client[MONGODB_DB]


def convert_object_id_in_document(document: Dict[str, Any]) -> Dict[str, Any]:
    if not document:
        return document
    result = dict(document)
    if "_id" in result and isinstance(result["_id"], ObjectId):
        result["_id"] = str(result["_id"])
    return result


def convert_object_id_in_documents(documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [convert_object_id_in_document(doc) for doc in documents]


def get_collection(entity: str):
    return db[entity]


@app.get("/{entity}")
def get_all(entity: str):
    collection = get_collection(entity)
    items = list(collection.find())
    return convert_object_id_in_documents(items)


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
    return convert_object_id_in_document(item)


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
    return convert_object_id_in_document(saved)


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
    return convert_object_id_in_document(updated)


@app.delete("/{entity}/{item_id}")
def delete_item(entity: str, item_id: str):
    collection = get_collection(entity)
    try:
        object_id = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ObjectId")
    result = collection.delete_one({"_id": object_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"deleted": True, "_id": item_id}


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
    return convert_object_id_in_documents(items)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)


