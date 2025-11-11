from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response
import httpx
import os
import logging

# Add logging to debug
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="API Gateway")

# Use async HTTP client - REMOVE the requests library completely
client = httpx.AsyncClient(timeout=30.0)

# Service registry - Use INTERNAL ports (5000), not external ports
SERVICES = {
    "auth": os.getenv("AUTH_SERVICE_URL", "http://auth_service:5000"),
    "product": os.getenv("PRODUCT_SERVICE_URL", "http://product_service:5000"), 
    "order": os.getenv("ORDER_SERVICE_URL", "http://order_service:5000"),
}

# Debug endpoint to test network - Fix this too
@app.get("/test-connection")
async def test_connection():
    """Test connection to auth service"""
    try:
        response = await client.get("http://product_service:5000/health", timeout=10.0)  # Use port 5000
        
        return {
            "status": "success",
            "product_service_status": response.status_code,
            "product_service_response": response.json()
        }
    except Exception as e:
        return {
            "status": "failed",
            "error": str(e),
            "url_tried": "http://product_service:5000/health"
        }


# Protected routes
PROTECTED_ROUTES = {
    "auth": [],
    "product": ["create", "update", "delete"],
    "order": ["*"],
}

def is_route_protected(service: str, path: str) -> bool:
    """Check if route needs authentication"""
    if service not in PROTECTED_ROUTES:
        return False
    
    protected = PROTECTED_ROUTES[service]
    if "*" in protected:
        return True
    
    return any(path.startswith(route) for route in protected)

async def verify_token(token: str):
    """Verify token ONCE at gateway and get user data"""
    try:
        response = await client.get(
            f"{SERVICES['auth']}/auth/verify",
            headers={"Authorization": f"Bearer {token}"}
        )
        return response.json() if response.status_code == 200 else None
    except:
        return None

@app.api_route("/{service}/{path:path}", methods=["GET", "POST", "PUT", "DELETE","Patch","Options"])
async def gateway(service: str, path: str, request: Request):
    """Gateway with single token verification"""
    
    if service not in SERVICES:
        raise HTTPException(404, f"Service '{service}' not found")
    
    # Check if route needs protection
    user_data = None
    if is_route_protected(service, path):
        auth_header = request.headers.get("authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(401, "Token required")
        
        token = auth_header.split(" ")[1]
        user_data = await verify_token(token)
        
        if not user_data:
            raise HTTPException(401, "Invalid token")
    
    # Prepare headers - REMOVE original Authorization
    headers = dict(request.headers)
    headers.pop("host", None)
    headers.pop("authorization", None)
    
    # Add decoded user data to headers (if authenticated)
    if user_data:
        headers["X-User-ID"] = str(user_data.get("user_id", ""))
        headers["X-User-Email"] = user_data.get("email", "")
        headers["X-User-Role"] = user_data.get("role", "user")
        headers["X-User-Name"] = user_data.get("name", "")
    
    # Build target URL - FIXED: Use service name, not {service} in path
    url = f"{SERVICES[service]}/{service}/{path}"  # Removed duplicate service name
    print(f"Sending request internally {url}")
    try:
        response = await client.request(
            request.method,
            url,
            headers=headers,
            content=await request.body(),
            params=request.query_params
        )
        
        return Response(
            response.content,
            response.status_code,
            headers=dict(response.headers)
        )
    except httpx.RequestError as e:
        raise HTTPException(503, f"Service '{service}' unavailable: {str(e)}")

