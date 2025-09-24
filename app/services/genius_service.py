import requests
from typing import List, Optional, Dict, Any
from app.config import settings
from app.models import SongModel


class GeniusAPIService:
    """Serviço para consumir a API do Genius"""
    
    def __init__(self):
        self.base_url = settings.GENIUS_BASE_URL
        self.api_token = settings.GENIUS_API_TOKEN
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "User-Agent": "GeniusAPI/1.0"
        }
    
    async def search_artist(self, artist_name: str) -> Optional[int]:
        """Busca um artista e retorna seu ID"""
        if not self.api_token:
            raise Exception("Genius API token not configured")
        
        try:
            url = f"{self.base_url}/search"
            params = {"q": artist_name}
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("response", {}).get("hits"):
                # Procura pelo artista mais relevante
                for hit in data["response"]["hits"]:
                    if hit.get("result", {}).get("primary_artist"):
                        artist = hit["result"]["primary_artist"]
                        # Verifica se o nome do artista é similar
                        if artist_name.lower() in artist["name"].lower() or \
                           artist["name"].lower() in artist_name.lower():
                            return artist["id"]
                
                # Se não encontrou match exato, pega o primeiro resultado
                first_hit = data["response"]["hits"][0]
                if first_hit.get("result", {}).get("primary_artist"):
                    return first_hit["result"]["primary_artist"]["id"]
            
            return None
        except requests.RequestException as e:
            print(f"❌ Error searching artist in Genius API: {e}")
            return None
    
    async def get_artist_songs(self, artist_id: int, per_page: int = 50) -> List[Dict[str, Any]]:
        """Busca as músicas de um artista"""
        try:
            url = f"{self.base_url}/artists/{artist_id}/songs"
            params = {
                "per_page": per_page,
                "sort": "popularity"
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("response", {}).get("songs"):
                return data["response"]["songs"]
            
            return []
        except requests.RequestException as e:
            print(f"❌ Error getting artist songs from Genius API: {e}")
            return []
    
    async def get_top_songs(self, artist_name: str, limit: int = 10) -> List[SongModel]:
        """Busca as top músicas de um artista"""
        # Primeiro, busca o artista
        artist_id = await self.search_artist(artist_name)
        
        if not artist_id:
            return []
        
        # Busca as músicas do artista
        songs_data = await self.get_artist_songs(artist_id)
        
        # Converte para lista de SongModel
        songs = []
        for song_data in songs_data[:limit]:
            try:
                song = SongModel(
                    id=song_data.get("id", 0),
                    title=song_data.get("title", "Unknown"),
                    artist=song_data.get("primary_artist", {}).get("name", artist_name),
                    url=song_data.get("url", ""),
                    release_date=song_data.get("release_date_for_display")
                )
                songs.append(song)
            except Exception as e:
                print(f"⚠️ Error parsing song data: {e}")
                continue
        
        return songs
    
    def is_configured(self) -> bool:
        """Verifica se o serviço está configurado corretamente"""
        return bool(self.api_token)


# Instância global do serviço
genius_service = GeniusAPIService()