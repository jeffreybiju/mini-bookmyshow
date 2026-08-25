from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client = AsyncIOMotorClient(settings.MONGO_URI)
db = client.get_default_database()
events_collection = db["events"]
bookings_collection = db["bookings"]