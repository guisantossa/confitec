import redis
import json
from typing import Optional, Dict, Any
from app.config import settings


class RedisService:
    """Serviço para interagir com Redis"""
    
    def __init__(self):
        try:
            self.redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
                db=settings.REDIS_DB,
                decode_responses=True
            )
            # Testa a conexão
            self.redis_client.ping()
            print("✅ Conectado ao Redis com sucesso")
        except Exception as e:
            print(f"⚠️ Falha na conexão com Redis: {e}")
            self.redis_client = None
    
    def _get_cache_key(self, artist_name: str) -> str:
        """Gera a chave do cache para um artista"""
        return f"artist_songs:{artist_name.lower()}"
    
    async def get_cached_data(self, artist_name: str) -> Optional[Dict[str, Any]]:
        """Busca dados do cache Redis"""
        if not self.redis_client:
            return None
        
        try:
            cache_key = self._get_cache_key(artist_name)
            cached_data = self.redis_client.get(cache_key)
            
            if cached_data:
                return json.loads(cached_data)
            return None
        except Exception as e:
            print(f"❌ Erro ao buscar dados do Redis: {e}")
            return None
    
    async def cache_data(self, artist_name: str, data: Dict[str, Any]) -> bool:
        """Salva dados no cache Redis com TTL de 7 dias"""
        if not self.redis_client:
            return False
        
        try:
            cache_key = self._get_cache_key(artist_name)
            serialized_data = json.dumps(data, default=str)
            
            # Define TTL para 7 dias
            self.redis_client.setex(
                cache_key,
                settings.REDIS_TTL,
                serialized_data
            )
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar dados no Redis: {e}")
            return False
    
    async def clear_cache(self, artist_name: str) -> bool:
        """Remove dados do cache Redis"""
        if not self.redis_client:
            return False
        
        try:
            cache_key = self._get_cache_key(artist_name)
            result = self.redis_client.delete(cache_key)
            return result > 0
        except Exception as e:
            print(f"❌ Erro ao limpar cache do Redis: {e}")
            return False
    
    async def check_connection(self) -> bool:
        """Verifica se a conexão com Redis está ativa"""
        if not self.redis_client:
            return False
        
        try:
            self.redis_client.ping()
            return True
        except Exception:
            return False


# Instância global do serviço
redis_service = RedisService()