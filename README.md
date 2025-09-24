# Genius API - FastAPI + Redis + DynamoDB

Uma API REST em Python que consome a API do Genius para buscar as 10 músicas mais populares de artistas, com sistema de cache inteligente usando Redis e persistência no DynamoDB.

## 🚀 Funcionalidades

- **🎵 Busca de músicas**: Busca as top 10 músicas mais populares de qualquer artista
- **💾 Cache inteligente**: Sistema de cache em camadas (Redis → DynamoDB → Genius API)
- **📊 Persistência**: Salva transações no DynamoDB com UUID v4 único
- **🔄 Controle de cache**: Parâmetro `cache` para forçar atualização
- **⏰ TTL**: Cache expira automaticamente em 7 dias
- **🐳 Docker**: Containerização completa com docker-compose
- **📝 Documentação**: Swagger UI automática disponível

## 📁 Estrutura do Projeto

```
genius-api/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Ponto de entrada FastAPI
│   ├── config.py              # Configurações da aplicação
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py         # Modelos Pydantic
│   ├── services/
│   │   ├── __init__.py
│   │   ├── redis_service.py   # Cliente Redis
│   │   ├── dynamodb_service.py # Cliente DynamoDB
│   │   ├── genius_service.py  # Cliente Genius API
│   │   └── cache_manager.py   # Lógica de cache
│   └── api/
│       ├── __init__.py
│       └── routes.py          # Endpoints da API
├── scripts/
│   ├── check_table.py     # Verificar se a tabela foi criada 
│   ├── main.py           # Testar se ta salvando transação
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

## 🛠️ Pré-requisitos

### 1. Obter Token da API Genius

1. Acesse [Genius API](https://genius.com/api-clients)
2. Faça login e crie uma nova aplicação
3. Copie o **Client Access Token**

### 2. Configurar AWS (Opcional)

Para usar DynamoDB, você precisa:

1. Conta AWS (free tier disponível em: https://aws.amazon.com/pt/free/)
2. Criar um usuário IAM com permissões para DynamoDB
3. Obter `AWS_ACCESS_KEY_ID` e `AWS_SECRET_ACCESS_KEY`

**Permissões necessárias no IAM:**
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "dynamodb:CreateTable",
                "dynamodb:GetItem",
                "dynamodb:PutItem",
                "dynamodb:UpdateItem",
                "dynamodb:DescribeTable"
            ],
            "Resource": "arn:aws:dynamodb:*:*:table/genius_transactions"
        }
    ]
}
```

## 🚀 Instalação e Execução

### Opção 1: Docker (Recomendado)

1. **Clone e configure o projeto:**
```bash
cd genius-api
cp .env.example .env
```

2. **Configure as variáveis de ambiente no arquivo `.env`:**
```env
# API Configuration - OBRIGATÓRIO
GENIUS_API_TOKEN=seu_token_genius_aqui

# AWS Configuration - OPCIONAL (comentar se não usar)
AWS_ACCESS_KEY_ID=sua_aws_access_key
AWS_SECRET_ACCESS_KEY=sua_aws_secret_key
AWS_REGION=us-east-1
DYNAMODB_TABLE_NAME=genius_transactions

# Redis Configuration - AUTOMÁTICO com Docker
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Application Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
```

3. **Execute com Docker:**
```bash
# Builda e sobe todos os serviços
docker-compose up --build

# Ou em background
docker-compose up -d --build
```

4. **Acesse a aplicação:**
- API: http://localhost:8000
- Documentação: http://localhost:8000/docs
- Redis: localhost:6379

### Opção 2: Execução Local

1. **Instale as dependências:**
```bash
# Instalar Python 3.11+
pip install -r requirements.txt
```

2. **Configure variáveis de ambiente:**
```bash
cp .env.example .env
# Edite o arquivo .env com suas configurações
```

3. **Instale e execute Redis localmente:**
```bash
# Windows (com Chocolatey)
choco install redis-64

# Ubuntu/Debian
sudo apt install redis-server

# macOS (com Homebrew)
brew install redis

# Inicie o Redis
redis-server
```

4. **Execute a aplicação:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📖 Como Usar a API

### Endpoint Principal

```http
GET /api/v1/artist/{artist_name}/top-songs?cache={true|false}
```

### Exemplos de Uso

#### 1. Buscar músicas (com cache)
```bash
curl "http://localhost:8000/api/v1/artist/eminem/top-songs"
```

#### 2. Buscar músicas (forçar atualização)
```bash
curl "http://localhost:8000/api/v1/artist/eminem/top-songs?cache=false"
```

#### 3. Verificar status da API
```bash
curl "http://localhost:8000/health"
```

### Resposta da API

```json
{
  "transaction_id": "123e4567-e89b-12d3-a456-426614174000",
  "artist_name": "Eminem",
  "songs": [
    {
      "id": 378195,
      "title": "Lose Yourself",
      "artist": "Eminem",
      "url": "https://genius.com/Eminem-lose-yourself-lyrics",
      "release_date": "2002-10-28"
    }
  ],
  "timestamp": "2025-09-22T14:30:00.000Z",
  "from_cache": false
}
```

## 🔧 Configurações Avançadas

### Variáveis de Ambiente

| Variável | Obrigatório | Padrão | Descrição |
|----------|-------------|--------|-----------|
| `GENIUS_API_TOKEN` | ✅ | - | Token da API Genius |
| `AWS_ACCESS_KEY_ID` | ❌ | - | Chave de acesso AWS |
| `AWS_SECRET_ACCESS_KEY` | ❌ | - | Chave secreta AWS |
| `AWS_REGION` | ❌ | us-east-1 | Região AWS |
| `DYNAMODB_TABLE_NAME` | ❌ | genius_transactions | Nome da tabela DynamoDB |
| `REDIS_HOST` | ❌ | localhost | Host do Redis |
| `REDIS_PORT` | ❌ | 6379 | Porta do Redis |
| `REDIS_PASSWORD` | ❌ | - | Senha do Redis |
| `REDIS_DB` | ❌ | 0 | Database do Redis |
| `API_HOST` | ❌ | 0.0.0.0 | Host da API |
| `API_PORT` | ❌ | 8000 | Porta da API |
| `DEBUG` | ❌ | True | Modo debug |

### Comportamento do Cache

1. **Cache habilitado (`cache=true` ou não informado):**
   - Verifica Redis primeiro
   - Se não encontrar, verifica DynamoDB
   - Se não encontrar, consulta Genius API
   - Salva resultado no Redis e DynamoDB

2. **Cache desabilitado (`cache=false`):**
   - Limpa cache do Redis
   - Atualiza DynamoDB com `cache_enabled=false`
   - Força nova consulta na Genius API

3. **TTL do Cache:**
   - Redis: 7 dias (configurável via `REDIS_TTL`)
   - DynamoDB: Permanente (histórico de transações)

## 🐳 Docker

### Comandos Úteis

```bash
# Visualizar logs
docker-compose logs -f

# Parar serviços
docker-compose down

# Remover volumes (limpa dados do Redis)
docker-compose down -v

# Rebuild apenas a API
docker-compose build genius-api

# Executar comando dentro do container
docker-compose exec genius-api bash
```

### Volumes

- `redis_data`: Persiste dados do Redis entre restarts

## 🧪 Testes

### Testando a API

1. **Verificar saúde:**
```bash
curl http://localhost:8000/health
```

2. **Buscar artista existente:**
```bash
curl "http://localhost:8000/api/v1/artist/taylor%20swift/top-songs"
```

3. **Buscar artista inexistente:**
```bash
curl "http://localhost:8000/api/v1/artist/artistainexistente123/top-songs"
```

4. **Forçar atualização:**
```bash
curl "http://localhost:8000/api/v1/artist/eminem/top-songs?cache=false"
```

### Verificar Cache Redis

```bash
# Conectar ao Redis via Docker
docker-compose exec redis redis-cli

# Listar chaves
keys *

# Ver dados de um artista
get "artist_songs:eminem"
```

## 📊 Monitoramento

### Logs

A aplicação produz logs estruturados:

```
🚀 Starting Genius API...
✅ Redis connection OK
✅ DynamoDB connection OK
✅ Genius API started successfully!
```

### Health Check

Endpoint `/health` retorna status dos serviços:

```json
{
  "status": "healthy",
  "services": {
    "redis": "connected",
    "genius_api": "configured", 
    "dynamodb": "available"
  },
  "cache_ttl_days": 7
}
```

## 🛠️ Troubleshooting

### Problemas Comuns

#### 1. "Genius API token not configured"
**Solução:** Configure a variável `GENIUS_API_TOKEN` no arquivo `.env`

#### 2. "Redis not available"
**Solução:** Verifique se o Redis está rodando:
```bash
# Docker
docker-compose ps

# Local
redis-cli ping
```

#### 3. "DynamoDB not available"
**Solução:** Verifique credenciais AWS ou comente as variáveis AWS no `.env`

#### 4. "No songs found for artist"
**Solução:** Verifique se o nome do artista está correto

### Debug

Para debug detalhado, configure `DEBUG=True` no `.env` e verifique logs:

```bash
docker-compose logs -f genius-api
```

## 🔒 Segurança

### Recomendações para Produção

1. **Variáveis de ambiente:** Use secrets manager ao invés de arquivos `.env`
2. **CORS:** Configure `allow_origins` específicos no `main.py`
3. **Rate limiting:** Adicione middleware de rate limiting
4. **HTTPS:** Use proxy reverso (nginx) com SSL
5. **Logs:** Configure log aggregation (ELK, CloudWatch)

## 📚 Documentação da API

Após iniciar a aplicação, acesse:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **OpenAPI JSON:** http://localhost:8000/openapi.json

## 🤝 Contribuição

1. Faça fork do projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

--

## 🆘 Suporte

Se encontrar problemas ou tiver dúvidas:

1. Verifique a seção **Troubleshooting**
2. Consulte os logs da aplicação
3. Abra uma issue no repositório

**Desenvolvido com usando FastAPI, Redis e DynamoDB**