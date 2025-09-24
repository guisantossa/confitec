from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from app.models import ArtistSearchResponse, ErrorResponse
from app.services import cache_manager, genius_service

router = APIRouter()


@router.get(
    "/artist/{artist_name}/top-songs",
    response_model=ArtistSearchResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Busca top 10 músicas de um artista",
    description="Busca as 10 músicas mais populares de um artista usando a API do Genius. Use cache=false para forçar nova consulta."
)
async def get_artist_top_songs(
    artist_name: str,
    cache: Optional[bool] = Query(
        default=True,
        description="Se deve usar dados em cache. Use false para forçar nova consulta à API."
    )
) -> ArtistSearchResponse:
    """Busca as 10 músicas mais populares de um artista"""
    
    try:
        # Verifica se o Genius API está configurado
        if not genius_service.is_configured():
            raise HTTPException(
                status_code=500,
                detail="Genius API token not configured. Please check your environment variables."
            )
        
        # Se cache=False, limpa o cache antes da busca
        if not cache:
            await cache_manager.clear_artist_cache(artist_name)
        
        # Busca as músicas do artista
        result = await cache_manager.get_artist_songs(artist_name, use_cache=cache)
        
        # Verifica se encontrou resultados
        if not result.songs:
            raise HTTPException(
                status_code=404,
                detail=f"No songs found for artist '{artist_name}'. Please check the artist name and try again."
            )
        
        return result
        
    except HTTPException:
        # Re-lança HTTPExceptions
        raise
    except Exception as e:
        # Captura outros erros
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )