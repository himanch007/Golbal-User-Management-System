from pymongo import MongoClient
from core.settings import DATABASE_NAME, MONGODB_CONNECTION

conn = MongoClient(MONGODB_CONNECTION)[DATABASE_NAME]
