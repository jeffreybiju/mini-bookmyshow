import jwt
import httpx
from fastapi import FastAPI, Request, Response, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings

app = FastAPI(title="API Gateway")

# 1. Central CORS Configuration
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,  # Crucial for sending/receiving HTTP-Only Cookies
    allow_methods=["*"],
    allow_headers=["*"],
)

# Shared HTTPX Async Client for proxying requests downstream
client = httpx.AsyncClient()

@app.on_event("shutdown")
async def shutdown_event():
    await client.aclose()

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "gateway"}

# 2. Ingress Router and Proxy Logic
@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
async def gateway_proxy(request: Request, path: str):
    # Construct target URL based on route pattern
    if path.startswith("auth/"):
        target_service_url = f"{settings.AUTH_SERVICE_URL}/{path}"
    elif path.startswith("api/v1/bookings"):
        target_service_url = f"{settings.BOOKING_SERVICE_URL}/{path}"
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Route not found")

    # Define public / bypass endpoints that do NOT require access token verification
    public_paths = [
        "auth/signup",
        "auth/login",
        "auth/refresh"
    ]

    headers = dict(request.headers)
    headers.pop("host", None)  # Remove original host header to prevent downstream routing conflicts

    # 3. JWT Perimeter Verification for Protected Endpoints
    if path not in public_paths:
        access_token = request.cookies.get("access_token")
        if not access_token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Access token missing")

        try:
            payload = jwt.decode(access_token, settings.JWT_SECRET, algorithms=["HS256"])
            if payload.get("type") != "access":
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

            # Inject trusted identity headers downstream
            headers["X-User-Id"] = str(payload.get("sub"))
            headers["X-User-Email"] = str(payload.get("email"))

        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Access token expired")
        except jwt.PyJWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token signature")

    # 4. Forward Request to Downstream Microservice using httpx
    body = await request.body()
    
    try:
        proxy_response = await client.request(
            method=request.method,
            url=target_service_url,
            headers=headers,
            content=body,
            params=request.query_params,
            cookies=request.cookies
        )
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Downstream service unavailable: {str(exc)}"
        )

    # 5. Mirror Downstream Response Headers & Cookies back to Client
    response = Response(
        content=proxy_response.content,
        status_code=proxy_response.status_code,
        headers=dict(proxy_response.headers)
    )

    # Set-Cookie headers need explicit pass-through for auth actions
    for header_name, header_value in proxy_response.headers.multi_items():
        if header_name.lower() == "set-cookie":
            response.headers.append("Set-Cookie", header_value)

    return response