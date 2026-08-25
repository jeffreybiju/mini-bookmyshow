import asyncio
import httpx
import sys

BASE_URL = "http://localhost:8000/api"

async def book_seat(client: httpx.AsyncClient, event_id: str, seat_id: str, user_index: int):
    payload = {
        "event_id": event_id,
        "seat_ids": [seat_id],
        "user_name": f"User {user_index}",
        "user_email": f"user{user_index}@example.com"
    }
    try:
        response = await client.post(f"{BASE_URL}/bookings", json=payload)
        return response.status_code, response.json()
    except Exception as e:
        return 500, {"error": str(e)}

async def run_concurrency_test():
    async with httpx.AsyncClient() as client:
        # 1. Fetch available events
        events_resp = await client.get(f"{BASE_URL}/events")
        if events_resp.status_code != 200 or not events_resp.json():
            print("❌ Failed to fetch events. Ensure backend is running and seeded.")
            sys.exit(1)

        events = events_resp.json()
        target_event = events[0]
        event_id = target_event["id"]
        
        # Target a specific seat (e.g., "C5")
        target_seat = "C5"

        print(f"\n🚀 Launching 10 SIMULTANEOUS booking requests for Seat '{target_seat}'...")
        print(f"Target Event: '{target_event['title']}' (ID: {event_id})\n")

        # 2. Fire 10 requests at the exact same millisecond
        tasks = [
            book_seat(client, event_id, target_seat, i + 1)
            for i in range(10)
        ]
        
        results = await asyncio.gather(*tasks)

        # 3. Analyze Results
        success_count = 0
        conflict_count = 0
        other_count = 0

        for idx, (status_code, body) in enumerate(results, 1):
            if status_code == 201:
                success_count += 1
                print(f" Request #{idx:02d}: ✅ 201 Created   -> Seat successfully booked! Booking ID: {body.get('id')}")
            elif status_code == 409:
                conflict_count += 1
                print(f" Request #{idx:02d}: ❌ 409 Conflict  -> {body.get('detail')}")
            else:
                other_count += 1
                print(f" Request #{idx:02d}: ⚠️ {status_code} Error    -> {body}")

        print("\n" + "="*50)
        print("CONCURRENCY TEST RESULTS:")
        print(f"  Total Requests : {len(results)}")
        print(f"  Success (201)  : {success_count}")
        print(f"  Conflicts (409): {conflict_count}")
        print(f"  Other Errors   : {other_count}")
        print("="*50)

        # 4. Assert correctness
        if success_count == 1 and conflict_count == 9:
            print("\n🎉 TEST PASSED! Exactly 1 user claimed the seat, and 9 were blocked with HTTP 409 Conflict.")
        else:
            print("\n❌ TEST FAILED! Race condition occurred or unexpected status codes returned.")

if __name__ == "__main__":
    asyncio.run(run_concurrency_test())