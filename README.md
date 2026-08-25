# 🎟️ Mini-BookMyShow Concurrent Seat Reservation Engine

A full-stack, thread-safe event ticket booking application built with **FastAPI** (Python) and **React + TypeScript** (Vite). Includes atomic transaction locks for strict double-booking prevention, real-time seat status visualization, and cancellation capabilities.

---

## 🚀 System Architecture & Key Features

- **Double-Booking Prevention**: Utilizes SQLite's write-ahead transaction boundaries combined with FastAPI row-level checking. Atomic validation guarantees that simultaneous booking requests for identical seats result in exactly one successful commit and a `409 Conflict` HTTP response for all conflicting attempts.
- **Interactive Seat Layout**: Visual grid with state indicators (Green = Available, Red = Booked, Blue = Selected).
- **Lookup & Cancellation Engine**: Search active bookings by email address and instantly cancel reservations, automatically releasing seats back to the available inventory pool.

---

## 🛠️ Project Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── database.py       # SQLite connection setup & initial schema creation
│   │   ├── main.py           # FastAPI app & CORS middleware setup
│   │   ├── models.py         # Pydantic data models
│   │   ├── routes.py         # REST endpoints for events, seats, & bookings
│   │   └── seed.py           # Pre-seeds events (Movies, Concerts, Standup) and seats
│   ├── requirements.txt      # FastAPI, Uvicorn, Pydantic dependencies
│   └── test_concurrent.py    # Multi-threaded stress test script
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── BookingModal.tsx # Checkout modal & 409 error banner handling
│   │   │   ├── EventDetail.tsx  # Event wrapper & layout state
│   │   │   ├── EventList.tsx    # Browsable grid of upcoming events
│   │   │   ├── MyBookings.tsx   # Email lookup & cancellation interface
│   │   │   └── SeatMap.tsx      # Interactive visual seat grid
│   │   ├── services/
│   │   │   └── api.ts           # Axios endpoints client
│   │   ├── App.tsx              # Application layout & navigation
│   │   ├── index.css            # Responsive styles & seat indicators
│   │   ├── main.tsx             # Vite entry point
│   │   └── types.ts             # TypeScript interfaces
│   └── package.json
└── README.md


# Microservices Architecture: API Gateway, Microservices, & Dual-Token Auth

An enterprise-ready microservice architecture featuring an API Gateway perimeter, dual-token HttpOnly authentication, isolated internal networks, and atomic seat reservation concurrency controls.

## System Architecture Overview

* **React Frontend (`:3000`)**: Adapts Assignment 4 context, using Axios interceptors for single-retry silent token refresh (`/auth/refresh`).
* **API Gateway (`:8000`)**: Single entry point handling CORS, perimeter JWT validation, public path routing, and downstream header injection (`X-User-Id`, `X-User-Email`).
* **Auth Microservice (`:8001`)**: Isolated service handling registration, login, dual-token issuance (Access + Refresh cookies), and session tracking (`current_session_id`, `last_session_id`).
* **Booking Microservice (`:8002`)**: Isolated domain service utilizing trusted Gateway headers and MongoDB atomic operators (`$elemMatch`, `find_one_and_update`) to eliminate race conditions.
* **MongoDB (`:27017`)**: Shared persistent storage accessible exclusively within the internal Docker bridge network.

---

## Getting Started

### Prerequisites
* Docker Engine `^20.10.0`
* Docker Compose `^2.0.0`
* Python `3.11+` (for local test runner)

### Step 1: Environment Configuration
Create a `.env` file in the root directory:

```env
JWT_SECRET=super_secret_access_key_change_me_in_prod
JWT_REFRESH_SECRET=super_secret_refresh_key_change_me_in_prod
COOKIE_SECURE=false