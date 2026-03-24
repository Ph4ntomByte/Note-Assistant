from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.config_service import ConfigService

router = APIRouter(prefix="/config", tags=["config"])


class ConfigUpdateRequest(BaseModel):
    chunk_size: int
    overlap: int


@router.get("/")
async def get_config():
    return ConfigService().get()


@router.patch("/")
async def update_config(body: ConfigUpdateRequest):
    try:
        return ConfigService().update(body.chunk_size, body.overlap)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))