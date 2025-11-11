from fastapi import FastAPI
from app.controllers.order_controler import order_router 
from app.helpers.tortoise_config import lifespan



app = FastAPI(lifespan=lifespan)
app.include_router(order_router, prefix="/auth")
