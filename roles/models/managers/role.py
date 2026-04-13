from bson import ObjectId
from bson.errors import InvalidId
from pydantic import validate_arguments
from typing import Optional

from core.database import conn

db = conn['Role']


class RoleManager:
    @validate_arguments
    async def create_role(self, role: dict):
        result = db.insert_one(role)
        return db.find_one({"_id": result.inserted_id})

    @validate_arguments
    async def find_role(
        self,
        role_id: Optional[str] = None,
        key: Optional[str] = None,
        organization_id: Optional[str] = None
    ):
        query = {}

        if role_id:
            query["_id"] = ObjectId(role_id)

        if key:
            query["key"] = key

        if organization_id:
            query["organization_id"] = organization_id

        if not query:
            return None

        return db.find_one(query)

    @validate_arguments
    async def list_roles(self, organization_id: Optional[str] = None):
        query = {}
        if organization_id:
            query["organization_id"] = organization_id

        return list(db.find(query))

    @validate_arguments
    async def get_roles_by_ids(self, role_ids: list[str]):
        object_ids = []
        try:
            for role_id in role_ids:
                object_ids.append(ObjectId(role_id))
        except InvalidId:
            return []

        return list(db.find({"_id": {"$in": object_ids}}))

    async def count_roles(self):
        return db.count_documents({})
