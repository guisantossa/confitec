from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid


class SongModel(BaseModel):
    """Modelo para uma música"""
    id: int
    title: str
    artist: str
    url: str
    release_date: Optional[str] = None


class ArtistSearchResponse(BaseModel):
    """Resposta da busca de artista"""
    transaction_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    artist_name: str
    songs: List[SongModel]
    timestamp: datetime = Field(default_factory=datetime.now)
    from_cache: bool = False


class TransactionModel(BaseModel):
    """Modelo para salvar no DynamoDB"""
    transaction_id: str
    artist_name: str
    songs: List[dict]
    timestamp: str
    cache_enabled: bool = True


class ErrorResponse(BaseModel):
    """Modelo para respostas de erro"""
    error: str
    message: str
    timestamp: datetime = Field(default_factory=datetime.now)