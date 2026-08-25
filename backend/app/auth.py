import os
import uuid
import datetime
import bcrypt

from fastapi import APIRouter, HTTPException, Response, Request, status
from jose import jwt, JWTError
from bson import ObjectId

from app.database import get_database
from app.models import UserSignupModel, UserLoginModel, UserResponseModel


router = APIRouter(prefix="/auth", tags=["Auth"])


JWT_SECRET = os.getenv("JWT_SECRET")
ALGORITHM = "HS256"


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=ALGORITHM)


# ============================================================
# JWT AUTHENTICATION DEPENDENCY
# ============================================================

async def get_current_user(request: Request):
    token = request.cookies.get("access_token")

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. No token provided."
        )

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")
        token_sid = payload.get("sid")

        if not user_id or not token_sid or not ObjectId.is_valid(user_id):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload."
            )

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token."
        )

    db = get_database()

    user = await db.users.find_one(
        {"_id": ObjectId(user_id)}
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists."
        )

    # Verify that this JWT still belongs to the active session
    if user.get("current_session_id") != token_sid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session invalidated or expired."
        )

    return user


# ============================================================
# SIGNUP
# ============================================================

@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(payload: UserSignupModel):
    db = get_database()

    existing = await db.users.find_one(
        {"email": payload.email}
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Email is already registered"
        )

    salt = bcrypt.gensalt()

    hashed_password = bcrypt.hashpw(
        payload.password.encode("utf-8"),
        salt
    ).decode("utf-8")

    user_doc = {
        "name": payload.name,
        "email": payload.email,
        "password_hash": hashed_password,
        "current_session_id": None,
        "last_session_id": None,
        "created_at": datetime.datetime.utcnow()
    }

    result = await db.users.insert_one(user_doc)

    return {
        "message": "User registered successfully",
        "id": str(result.inserted_id)
    }


# ============================================================
# LOGIN
# ============================================================

@router.post("/login")
async def login(
    payload: UserLoginModel,
    response: Response
):
    db = get_database()

    user = await db.users.find_one(
        {"email": payload.email}
    )

    if not user or not bcrypt.checkpw(
        payload.password.encode("utf-8"),
        user["password_hash"].encode("utf-8")
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    user_id = str(user["_id"])

    # Generate a new session
    new_session_id = str(uuid.uuid4())

    # Save previous session
    existing_current = user.get("current_session_id")

    # Update session information
    await db.users.update_one(
        {"_id": user["_id"]},
        {
            "$set": {
                "last_session_id": (
                    existing_current
                    or user.get("last_session_id")
                ),
                "current_session_id": new_session_id
            }
        }
    )

    # Create JWT containing user ID and session ID
    token = create_access_token({
        "sub": user_id,
        "sid": new_session_id,
        "email": user["email"]
    })

    # Store JWT in HTTP-only cookie
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax",
        secure=False
    )

    return {
        "message": "Login successful",
        "user": {
            "id": user_id,
            "name": user["name"],
            "email": user["email"],
            "current_session_id": new_session_id,
            "last_session_id": (
                existing_current
                or user.get("last_session_id")
            )
        }
    }


# ============================================================
# LOGOUT
# ============================================================

@router.post("/logout")
async def logout(
    request: Request,
    response: Response
):
    token = request.cookies.get("access_token")

    if token:
        try:
            payload = jwt.decode(
                token,
                JWT_SECRET,
                algorithms=[ALGORITHM]
            )

            user_id = payload.get("sub")

            if user_id and ObjectId.is_valid(user_id):

                db = get_database()

                user = await db.users.find_one(
                    {"_id": ObjectId(user_id)}
                )

                if user:
                    active_session = user.get(
                        "current_session_id"
                    )

                    await db.users.update_one(
                        {"_id": user["_id"]},
                        {
                            "$set": {
                                "last_session_id": active_session,
                                "current_session_id": None
                            }
                        }
                    )

        except JWTError:
            pass

    # Delete JWT cookie
    response.delete_cookie(
        key="access_token"
    )

    return {
        "message": "Logged out successfully"
    }


# ============================================================
# CURRENT USER
# ============================================================

@router.get(
    "/me",
    response_model=UserResponseModel
)
async def get_me(request: Request):

    token = request.cookies.get("access_token")

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")
        token_sid = payload.get("sid")

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    if not user_id or not ObjectId.is_valid(user_id):
        raise HTTPException(
            status_code=401,
            detail="Invalid user ID"
        )

    db = get_database()

    user = await db.users.find_one(
        {"_id": ObjectId(user_id)}
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    # Verify JWT session against active database session
    if user.get("current_session_id") != token_sid:
        raise HTTPException(
            status_code=401,
            detail="Session expired or invalidated"
        )

    return {
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "current_session_id": user.get(
            "current_session_id"
        ),
        "last_session_id": user.get(
            "last_session_id"
        )
    }