from datetime import datetime
from bson import ObjectId
from typing import List, Optional, Dict
from .db import db

class UserDAO:
    collection_name = "users"

    @classmethod
    async def create_user(cls, name: str, initial_age: int, baseline_markers: Dict):
        user = {
            "name": name,
            "initial_age": initial_age,
            "baseline_markers": baseline_markers,
            "created_at": datetime.utcnow()
        }
        result = await db.db[cls.collection_name].insert_one(user)
        return str(result.inserted_id)

    @classmethod
    async def get_user(cls, user_id: str):
        return await db.db[cls.collection_name].find_one({"_id": ObjectId(user_id)})

    @classmethod
    async def get_user_by_name(cls, name: str):
        return await db.db[cls.collection_name].find_one({"name": name})

class RecordDAO:
    collection_name = "records"

    @classmethod
    async def add_record(cls, user_id: str, markers: Dict, roa: float, dividend: float, initial_age: float, duration: int):
        record = {
            "user_id": ObjectId(user_id),
            "timestamp": datetime.utcnow(),
            "markers": markers,
            "calculated_roa": roa,
            "dividend_years": dividend,
            "initial_age": initial_age,
            "duration": duration
        }
        result = await db.db[cls.collection_name].insert_one(record)
        return str(result.inserted_id)

    @classmethod
    async def get_history(cls, user_id: str, limit: int = 50):
        cursor = db.db[cls.collection_name].find({"user_id": ObjectId(user_id)}).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)
