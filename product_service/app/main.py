
from fastapi import FastAPI
from app.controllers.product_controller import product_router
from app.helpers.tortoise_config import lifespan
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow these origins to make requests
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allow all headers
)

@app.get("/health")
async def is_running():
    return {
        "success":True,"message":"Yes working"
    }


app.include_router(product_router, prefix="/product")



