import uuid
from datetime import datetime
from typing import Optional, List
from app.models import ArtistSearchResponse, SongModel, TransactionModel
from app.services import redis_service, dynamodb_service, genius_service


class CacheManager:
    """Gerencia a lógica de cache entre Redis, DynamoDB e Genius API"""
    
    async def get_artist_songs(
        self, 
        artist_name: str, 
        use_cache: bool = True
    ) -> ArtistSearchResponse:
        """
        Busca as músicas de um artista seguindo a lógica:
        1. Verifica cache Redis (se use_cache=True)
        2. Verifica DynamoDB
        3. Consulta API Genius
        4. Salva resultados no Redis e DynamoDB
        """
        
        # 1. Verifica cache Redis primeiro (se habilitado)
        if use_cache:
            cached_data = await redis_service.get_cached_data(artist_name)
            if cached_data:
                return ArtistSearchResponse(
                    transaction_id=cached_data.get("transaction_id"),
                    artist_name=cached_data.get("artist_name"),
                    songs=[SongModel(**song) for song in cached_data.get("songs", [])],
                    timestamp=cached_data.get("timestamp"),
                    from_cache=True
                )
        
        # 2. Verifica DynamoDB se não encontrou no Redis
        db_transaction = await dynamodb_service.get_transaction(artist_name)
        if db_transaction and use_cache and db_transaction.get("cache_enabled", True):
            # Reconstrói os dados do DynamoDB e coloca no Redis
            songs = [SongModel(**song) for song in db_transaction.get("songs", [])]
            
            response_data = ArtistSearchResponse(
                transaction_id=db_transaction.get("transaction_id"),
                artist_name=db_transaction.get("artist_name"),
                songs=songs,
                timestamp=db_transaction.get("timestamp"),
                from_cache=True
            )
            
            # Recoloca no Redis para próximas consultas
            await self._cache_response_data(artist_name, response_data)
            
            return response_data
        
        # 3. Consulta API Genius (nova consulta ou cache desabilitado)
        return await self._fetch_from_genius_and_save(artist_name, use_cache)
    
    async def clear_artist_cache(self, artist_name: str) -> bool:
        """Remove o cache de um artista e atualiza DynamoDB"""
        # Remove do Redis
        redis_cleared = await redis_service.clear_cache(artist_name)
        
        # Atualiza preferência de cache no DynamoDB
        db_updated = await dynamodb_service.update_cache_preference(artist_name, False)
        
        return redis_cleared and db_updated
    
    async def _fetch_from_genius_and_save(
        self, 
        artist_name: str, 
        cache_enabled: bool = True
    ) -> ArtistSearchResponse:
        """Busca dados do Genius API e salva no Redis e DynamoDB"""
        
        # Gera novo ID de transação
        transaction_id = str(uuid.uuid4())
        
        # Busca músicas no Genius
        songs = await genius_service.get_top_songs(artist_name, limit=10)
        
        if not songs:
            # Retorna resposta vazia se não encontrou o artista
            return ArtistSearchResponse(
                transaction_id=transaction_id,
                artist_name=artist_name,
                songs=[],
                from_cache=False
            )
        
        # Cria resposta
        response_data = ArtistSearchResponse(
            transaction_id=transaction_id,
            artist_name=artist_name,
            songs=songs,
            from_cache=False
        )
        
        # Salva no Redis (se cache habilitado)
        if cache_enabled:
            await self._cache_response_data(artist_name, response_data)
        
        # Salva transação no DynamoDB
        transaction = TransactionModel(
            transaction_id=transaction_id,
            artist_name=artist_name,
            songs=[song.dict() for song in songs],
            timestamp=datetime.now().isoformat(),
            cache_enabled=cache_enabled
        )
        
        await dynamodb_service.save_transaction(transaction)
        
        return response_data
    
    async def _cache_response_data(
        self, 
        artist_name: str, 
        response_data: ArtistSearchResponse
    ) -> bool:
        """Salva dados de resposta no Redis"""
        cache_data = {
            "transaction_id": response_data.transaction_id,
            "artist_name": response_data.artist_name,
            "songs": [song.dict() for song in response_data.songs],
            "timestamp": response_data.timestamp.isoformat() if response_data.timestamp else None,
            "from_cache": True
        }
        
        return await redis_service.cache_data(artist_name, cache_data)


# Instância global do gerenciador de cache
cache_manager = CacheManager()