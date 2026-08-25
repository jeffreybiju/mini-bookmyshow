# 🎟️ Mini-BookMyShow – Concurrent Seat Reservation System

A full-stack event ticket booking system built using **FastAPI, React, TypeScript, MongoDB, Docker, and JWT authentication**.

The system is designed to handle **concurrent seat booking requests** and prevent double booking using MongoDB atomic operations.

---

## 🚀 Key Features

- User signup and login
- JWT-based authentication
- Access Token + Refresh Token authentication
- HttpOnly cookies for token storage
- API Gateway as the single entry point
- Auth Microservice
- Booking Microservice
- MongoDB-based persistence
- Concurrent seat booking protection
- Automatic `409 Conflict` response when a seat is already booked
- Event and seat management
- Booking lookup by email
- Booking cancellation
- React-based interactive seat selection
- Dockerized services
- Internal service-to-service communication

---

## 🏗️ System Architecture

```text
                    ┌─────────────────────┐
                    │   React Frontend    │
                    │   TypeScript/Vite   │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    API Gateway      │
                    │       :8000         │
                    └──────────┬──────────┘
                               │
                ┌──────────────┴──────────────┐
                │                             │
                ▼                             ▼
       ┌─────────────────┐          ┌─────────────────┐
       │  Auth Service   │          │ Booking Service │
       │      :8001      │          │      :8002      │
       └────────┬────────┘          └────────┬────────┘
                │                            │
                └──────────────┬─────────────┘
                               ▼
                    ┌─────────────────────┐
                    │      MongoDB        │
                    │      :27017         │
                    └─────────────────────┘