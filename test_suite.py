import asyncio
import uuid
import httpx


# =========================================================
# CONFIGURATION
# =========================================================

GATEWAY_URL = "http://localhost:8000"
BOOKING_INTERNAL_URL = "http://localhost:8002"


# =========================================================
# TEST 1 — PERIMETER ISOLATION
# =========================================================

def test_perimeter_isolation():
    """
    Verify that the Booking Service cannot be accessed
    directly from the host machine.
    """

    try:
        response = httpx.get(
            f"{BOOKING_INTERNAL_URL}/health",
            timeout=1.5
        )

        raise AssertionError(
            "SECURITY BREACH: Booking Service is directly "
            f"reachable from host. Status: {response.status_code}"
        )

    except httpx.RequestError:
        print(
            "✔ PASS: Downstream Booking service is isolated "
            "from Host network."
        )


# =========================================================
# TEST 2 — COOKIE PRIVACY
# =========================================================

def test_cookie_flags_on_signup():
    """
    Verify signup creates access_token and refresh_token
    as protected HttpOnly cookies.
    """

    unique_email = (
        f"security_{uuid.uuid4().hex[:8]}@example.com"
    )

    payload = {
        "name": "Security Test User",
        "email": unique_email,
        "password": "SecurePassword123"
    }

    with httpx.Client(
        base_url=GATEWAY_URL,
        follow_redirects=True
    ) as client:

        response = client.post(
            "/auth/signup",
            json=payload
        )

        assert response.status_code == 201, (
            f"Signup failed: "
            f"{response.status_code} - {response.text}"
        )

        cookie_headers = response.headers.get_list(
            "set-cookie"
        )

        combined_headers = "\n".join(
            cookie_headers
        ).lower()

        assert "access_token=" in combined_headers, (
            "Missing access_token cookie"
        )

        assert "refresh_token=" in combined_headers, (
            "Missing refresh_token cookie"
        )

        assert "httponly" in combined_headers, (
            "HttpOnly flag missing"
        )

        assert "samesite=lax" in combined_headers, (
            "SameSite=Lax flag missing"
        )

        print(
            "✔ PASS: Signup issued access_token and "
            "refresh_token with HttpOnly cookies."
        )


# =========================================================
# TEST 3 — GATEWAY 401 PROTECTION
# =========================================================

def test_gateway_blocks_unauthenticated():
    """
    Verify the Gateway rejects protected booking
    requests without authentication.
    """

    with httpx.Client(
        base_url=GATEWAY_URL
    ) as client:

        response = client.post(
            "/api/v1/bookings",
            json={
                "event_id": "fake_id",
                "seat_number": "A1"
            }
        )

        assert response.status_code == 401, (
            f"Expected 401 Unauthorized, "
            f"got {response.status_code}: {response.text}"
        )

        print(
            "✔ PASS: Gateway successfully rejected "
            "unauthenticated route."
        )


# =========================================================
# TEST 4 — COMPLETE AUTH LIFECYCLE
# =========================================================

def test_auth_lifecycle():
    """
    Test:

    Signup
       ↓
    /auth/me
       ↓
    Refresh
       ↓
    Logout
       ↓
    /auth/me → 401
    """

    unique_email = (
        f"lifecycle_{uuid.uuid4().hex[:8]}@example.com"
    )

    payload = {
        "name": "Lifecycle User",
        "email": unique_email,
        "password": "SecurePassword123"
    }

    with httpx.Client(
        base_url=GATEWAY_URL,
        follow_redirects=True
    ) as client:

        # -------------------------------------------------
        # SIGNUP
        # -------------------------------------------------

        signup_response = client.post(
            "/auth/signup",
            json=payload
        )

        assert signup_response.status_code == 201, (
            f"Signup failed: "
            f"{signup_response.status_code} - "
            f"{signup_response.text}"
        )

        print(
            "✔ PASS: Signup successful."
        )

        # -------------------------------------------------
        # AUTH/ME
        # -------------------------------------------------

        me_response = client.get(
            "/auth/me"
        )

        assert me_response.status_code == 200, (
            f"/auth/me failed: "
            f"{me_response.status_code} - "
            f"{me_response.text}"
        )

        user_data = me_response.json()

        assert "id" in user_data, (
            "Missing user id"
        )

        assert "email" in user_data, (
            "Missing email"
        )

        assert "current_session_id" in user_data, (
            "Missing current_session_id"
        )

        print(
            "✔ PASS: /auth/me returned authenticated user."
        )

        # -------------------------------------------------
        # REFRESH
        # -------------------------------------------------

        refresh_response = client.post(
            "/auth/refresh"
        )

        assert refresh_response.status_code == 200, (
            f"Token refresh failed: "
            f"{refresh_response.status_code} - "
            f"{refresh_response.text}"
        )

        print(
            "✔ PASS: Access token refresh successful."
        )

        # -------------------------------------------------
        # LOGOUT
        # -------------------------------------------------

        logout_response = client.post(
            "/auth/logout"
        )

        assert logout_response.status_code == 200, (
            f"Logout failed: "
            f"{logout_response.status_code} - "
            f"{logout_response.text}"
        )

        print(
            "✔ PASS: Logout successful."
        )

        # -------------------------------------------------
        # VERIFY LOGOUT
        # -------------------------------------------------

        post_logout_response = client.get(
            "/auth/me"
        )

        assert post_logout_response.status_code == 401, (
            f"Expected 401 after logout, "
            f"got {post_logout_response.status_code}"
        )

        print(
            "✔ PASS: /auth/me rejected request "
            "after logout."
        )


# =========================================================
# TEST 5 — ATOMIC CONCURRENCY BOOKING
# =========================================================

async def simulate_race_condition():
    """
    Create a 50-seat theatre event and send 10
    simultaneous requests for the SAME seat.

    Theatre layout:

    A1 A2 A3 A4 A5
    B1 B2 B3 B4 B5
    C1 C2 C3 C4 C5
    D1 D2 D3 D4 D5
    E1 E2 E3 E4 E5
    F1 F2 F3 F4 F5
    G1 G2 G3 G4 G5
    H1 H2 H3 H4 H5
    I1 I2 I3 I4 I5
    J1 J2 J3 J4 J5

    Expected:
        1 successful booking
        9 conflicts
    """

    unique_email = (
        f"racer_{uuid.uuid4().hex[:8]}@example.com"
    )

    async with httpx.AsyncClient(
        base_url=GATEWAY_URL,
        follow_redirects=True
    ) as client:

        # -------------------------------------------------
        # CREATE TEST USER
        # -------------------------------------------------

        signup_response = await client.post(
            "/auth/signup",
            json={
                "name": "Concurrency Tester",
                "email": unique_email,
                "password": "Password123"
            }
        )

        assert signup_response.status_code == 201, (
            f"Concurrency signup failed: "
            f"{signup_response.status_code} - "
            f"{signup_response.text}"
        )

        print(
            "✔ PASS: Concurrency test user created."
        )

        # -------------------------------------------------
        # CREATE 50-SEAT TEST EVENT
        # -------------------------------------------------

        event_response = await client.post(
            "/api/v1/bookings/events",
            json={
                "title": "Assignment 6 Concurrency Test",
                "total_seats": 50
            }
        )

        assert event_response.status_code == 201, (
            f"Event creation failed: "
            f"{event_response.status_code} - "
            f"{event_response.text}"
        )

        event_data = event_response.json()

        event_id = event_data["event_id"]

        # IMPORTANT:
        # Current theatre layout uses A1-J5.
        target_seat = "A1"

        print(
            f"✔ PASS: 50-seat test event created."
        )

        print(
            f"   Test Event ID: {event_id}"
        )

        print(
            f"   Target Seat: {target_seat}"
        )

        # -------------------------------------------------
        # 10 SIMULTANEOUS REQUESTS
        # -------------------------------------------------

        payload = {
            "event_id": event_id,
            "seat_number": target_seat
        }

        tasks = [
            client.post(
                "/api/v1/bookings",
                json=payload
            )
            for _ in range(10)
        ]

        responses = await asyncio.gather(
            *tasks,
            return_exceptions=True
        )

        # -------------------------------------------------
        # COUNT RESULTS
        # -------------------------------------------------

        successes = [
            response
            for response in responses
            if getattr(response, "status_code", None) == 200
        ]

        conflicts = [
            response
            for response in responses
            if getattr(response, "status_code", None) == 409
        ]

        print(
            "\n--- Concurrency Execution Summary ---"
        )

        print(
            f"Total Requests: {len(responses)}"
        )

        print(
            f"Successful Bookings: {len(successes)}"
        )

        print(
            f"Conflict Rejections (409): {len(conflicts)}"
        )

        # -------------------------------------------------
        # VERIFY ATOMIC LOCK
        # -------------------------------------------------

        assert len(successes) == 1, (
            "Concurrency Failure: "
            f"Expected exactly 1 successful booking, "
            f"got {len(successes)}"
        )

        assert len(conflicts) == 9, (
            "Concurrency Failure: "
            f"Expected exactly 9 conflicts, "
            f"got {len(conflicts)}"
        )

        print(
            "✔ PASS: MongoDB atomic update prevented "
            "double-booking under concurrent requests."
        )


# =========================================================
# MAIN TEST RUNNER
# =========================================================

if __name__ == "__main__":

    print(
        "\n=============================================="
    )

    print(
        "       ASSIGNMENT 6 VERIFICATION SUITE"
    )

    print(
        "==============================================\n"
    )

    # Test 1
    test_perimeter_isolation()

    # Test 2
    test_cookie_flags_on_signup()

    # Test 3
    test_gateway_blocks_unauthenticated()

    # Test 4
    test_auth_lifecycle()

    # Test 5
    print(
        "\nStarting Concurrency Lock Verification..."
    )

    asyncio.run(
        simulate_race_condition()
    )

    print(
        "\n=============================================="
    )

    print(
        "       ALL ASSIGNMENT 6 TESTS PASSED"
    )

    print(
        "==============================================\n"
    )