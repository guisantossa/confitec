from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.api import router
from app.services import dynamodb_service, redis_service, genius_service

# Cria a aplicação FastAPI
app = FastAPI(
    title="Genius API",
    description="""
    ## Genius Songs API    
    Esta API consome a API do Genius para buscar as 10 músicas mais populares de artistas.
    
    ### Funcionalidades:
    - 🎵 Busca top 10 músicas por artista
    - 💾 Cache inteligente com Redis (7 dias de TTL)
    - 📊 Persistência de transações no DynamoDB  
    - 🔄 Controle de cache via query parameter
    - 🆔 ID único (UUID v4) para cada transação
    
    ### Fluxo de Cache:
    1. **Redis** → Dados em cache (se disponível)
    2. **DynamoDB** → Dados persistidos (se Redis não disponível)
    3. **Genius API** → Busca nova (se não encontrado em cache)
    
    ### Parâmetros de Cache:
    - `cache=true` (padrão): Usa dados em cache
    - `cache=false`: Força nova consulta e limpa cache
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

@app.on_event("startup")
async def startup_event():
    await dynamodb_service.create_table_if_not_exists()
    
# Configuração CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especificar domínios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclui as rotas da API
app.include_router(router, prefix="/api/v1", tags=["Artists"])


@app.get("/", tags=["Health"])
async def root():
    """Endpoint de status da API"""
    return {
        "message": "Genius API is running!",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "healthy"
    }

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )