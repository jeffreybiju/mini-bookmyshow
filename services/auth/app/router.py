from fastapi import APIRouter, HTTPException, Response, Request, status
from app.database import users_collection
from app.models import UserSignup, UserLogin, UserResponse
from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    decode_access_token
)
from app.config import settings
import uuid

router = APIRouter(prefix="/auth", tags=["Auth Microservice"])


def set_auth_cookies(response: Response, user_id: str, email: str):
    token_data = {"sub": user_id, "email": email}

    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/"
    )

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/"
    )


@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(user_data: UserSignup, response: Response):
    existing_user = await users_collection.find_one({"email": user_data.email})

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_session_id = str(uuid.uuid4())

    user_doc = {
        "name": user_data.name,
        "email": user_data.email,
        "password_hash": hash_password(user_data.password),
        "current_session_id": new_session_id,
        "last_session_id": None
    }

    result = await users_collection.insert_one(user_doc)
    user_id = str(result.inserted_id)

    set_auth_cookies(response, user_id, user_data.email)

    return {
        "message": "User registered successfully",
        "user": {
            "id": user_id,
            "name": user_data.name,
            "email": user_data.email,
            "current_session_id": new_session_id,
            "last_session_id": None
        }
    }


@router.post("/login")
async def login(credentials: UserLogin, response: Response):
    user = await users_collection.find_one({"email": credentials.email})

    if not user or not verify_password(
        credentials.password,
        user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    user_id = str(user["_id"])

    new_session_id = str(uuid.uuid4())
    last_session_id = user.get("current_session_id")

    await users_collection.update_one(
        {"_id": user["_id"]},
        {
            "$set": {
                "current_session_id": new_session_id,
                "last_session_id": last_session_id
            }
        }
    )

    set_auth_cookies(response, user_id, user["email"])

    return {
        "message": "Login successful",
        "user": {
            "id": user_id,
            "name": user.get("name", ""),
            "email": user["email"],
            "current_session_id": new_session_id,
            "last_session_id": last_session_id
        }
    }


@router.post("/refresh")
async def refresh(request: Request, response: Response):
    refresh_token = request.cookies.get("refresh_token")

    if not refresh_token:
        raise HTTPException(
            status_code=401,
            detail="Refresh token missing"
        )

    payload = decode_refresh_token(refresh_token)

    if not payload:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )

    user_id = payload.get("sub")
    email = payload.get("email")

    set_auth_cookies(response, user_id, email)

    return {"message": "Access token refreshed"}


@router.get("/me")
async def get_me(request: Request):
    access_token = request.cookies.get("access_token")

    if not access_token:
        raise HTTPException(
            status_code=401,
            detail="Access token missing"
        )

    payload = decode_access_token(access_token)

    if not payload:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token"
        )

    user = await users_collection.find_one(
        {"email": payload.get("email")}
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "id": str(user["_id"]),
        "name": user.get("name", ""),
        "email": user["email"],
        "current_session_id": user.get("current_session_id"),
        "last_session_id": user.get("last_session_id")
    }


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=True,
        samesite="lax"
    )

    response.delete_cookie(
        key="refresh_token",
        path="/",
        httponly=True,
        samesite="lax"
    )

    return {"message": "Successfully logged out"}