import asyncio
from app.database import get_database

async def seed_events():
    db = get_database()
    
    # Check if events already exist
    existing = await db.events.count_documents({})
    if existing > 0:
        print("Database already seeded.")
        return

    sample_events = [
        {
            "title": "Christopher Nolan Film Screening: Inception",
            "datetime": "2026-09-15 19:00",
            "venue": "IMAX Grand Theater, Screen 1",
            "seats": [
                {
                    "seat_id": f"{r}{n}",
                    "row": r,
                    "number": n,
                    "status": "available",
                    "category": "Premium" if r in ["A", "B"] else "Standard",
                    "price": 250.0 if r in ["A", "B"] else 150.0
                }
                for r in ["A", "B", "C", "D", "E"]
                for n in range(1, 11)
            ]
        },
        {
            "title": "Live Acoustic Night: Coldplay Tribute",
            "datetime": "2026-09-20 20:30",
            "venue": "The Blue Note Arena",
            "seats": [
                {
                    "seat_id": f"{r}{n}",
                    "row": r,
                    "number": n,
                    "status": "available",
                    "category": "Premium" if r in ["A", "B"] else "Standard",
                    "price": 300.0 if r in ["A", "B"] else 180.0
                }
                for r in ["A", "B", "C", "D", "E"]
                for n in range(1, 11)
            ]
        }
    ]

    await db.events.insert_many(sample_events)
    print("Successfully seeded 2 sample events into MongoDB!")

if __name__ == "__main__":
    asyncio.run(seed_events())