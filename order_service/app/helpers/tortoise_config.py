import os
from fastapi import FastAPI
from tortoise import Tortoise
import asyncio
from dotenv import load_dotenv

# Load env vars from .env
load_dotenv()


DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not set in .env")

# Tortoise ORM config
TORTOISE_ORM = {
    "connections": {
        "default": DATABASE_URL
    },
    "apps": {
        "models": {
            "models": ["app.models", "app.models.order"],
            "default_connection": "default",
        }
    }
}


async def lifespan(app: FastAPI):
    max_retries = 15
    for i in range(max_retries):
        try:
            await Tortoise.init(config=TORTOISE_ORM)
            await Tortoise.generate_schemas()
            break
        except Exception as e:
            print(f"DB connection failed ({e}), retrying {i+1}/{max_retries}...")
            await asyncio.sleep(5)
    else:
        raise RuntimeError("Could not connect to the DB after retries")

    yield
    await Tortoise.close_connections()
    
    
    
    
    
    
    
    
    
