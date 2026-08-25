import os
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongodb:27017")
DB_NAME = os.getenv("DB_NAME", "seat_booking_db")

client = AsyncIOMotorClient(MONGO_URL)
database = client[DB_NAME]

def get_database():
    return database