import httpx
from fastapi import Request, HTTPException

USER_SERVICE_URL = "http://user-service:8001"
PRODUCT_SERVICE_URL = "http://product-service:8002"

async def forward_request(request: Request, service_url: str):
    async with httpx.AsyncClient() as client:
        url = f"{service_url}{request.url.path}"

        response = await client.request(
            request.method,
            url,
            headers=request.headers.raw,
            content=await request.body(),
            params=request.query_params
        )

        return response
