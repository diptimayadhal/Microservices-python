from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.gateway import forward_request, USER_SERVICE_URL, PRODUCT_SERVICE_URL

app = FastAPI(title="API Gateway")


@app.api_route(
    "/users/{path:path}",
    methods=["GET", "POST", "PUT", "DELETE"],
    include_in_schema=False
)

async def route_user_service(path: str, request: Request):
    response = await forward_request(request, USER_SERVICE_URL)
    return JSONResponse(
        status_code=response.status_code,
        content=response.json()
    )


@app.api_route(
    "/products/{path:path}",
    methods=["GET", "POST", "PUT", "DELETE"],
    include_in_schema=False
)

async def route_product_service(path: str, request: Request):
    response = await forward_request(request, PRODUCT_SERVICE_URL)
    return JSONResponse(
        status_code=response.status_code,
        content=response.json()
    )


@app.get("/")
def health():
    return {"status": "API Gateway Running"}
