from core.database import conn
from bson import ObjectId
from bson.errors import InvalidId
import datetime
from pydantic import validate_arguments
from typing import Optional

db = conn['User']


class UserManager:
    @validate_arguments
    async def find_user(self, email: Optional[str] = None, user_id: Optional[str] = None):
        user_data = {}
        if email:
            user_data = db.find_one({"email": email})
        if user_id:
            try:
                user_data = db.find_one({"_id": ObjectId(user_id)})
            except InvalidId:
                return {}

        return user_data

    @validate_arguments
    async def list_users(self, organization_id: Optional[str] = None):
        query = {}
        if organization_id:
            query["organization_id"] = organization_id

        return list(db.find(query))

    @validate_arguments
    async def add_user(self, user: dict):
        user['metadata']= {
            'createdOn': datetime.datetime.now()
        }

        result = db.insert_one(user)
        return db.find_one({"_id": result.inserted_id})

    @validate_arguments
    async def update_user_role_ids(self, user_id: str, role_ids: list[str]):
        db.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"role_ids": role_ids}}
        )

    async def count_users(self):
        return db.count_documents({})
