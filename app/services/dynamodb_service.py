import boto3
import json
from datetime import datetime
from typing import Optional, Dict, Any
from botocore.exceptions import ClientError, NoCredentialsError
from app.config import settings
from app.models import TransactionModel


class DynamoDBService:
    """Serviço para interagir com DynamoDB"""
    
    def __init__(self):
        try:
            self.dynamodb = boto3.resource(
                'dynamodb',
                region_name=settings.AWS_REGION,
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
            )
            self.table = self.dynamodb.Table(settings.DYNAMODB_TABLE_NAME)
        except NoCredentialsError:
            print("⚠️ Credenciais AWS não encontradas. DynamoDB não estará disponível.")
            self.dynamodb = None
            self.table = None
        except Exception as e:
            print(f"⚠️ Erro ao conectar ao DynamoDB: {e}")
            self.dynamodb = None
            self.table = None
    
    async def create_table_if_not_exists(self) -> bool:
        """Cria a tabela se ela não existir"""
        if not self.dynamodb:
            return False
        
        try:
            # Verifica se a tabela existe
            self.table.load()
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                # Cria a tabela
                try:
                    table = self.dynamodb.create_table(
                        TableName=settings.DYNAMODB_TABLE_NAME,
                        KeySchema=[
                            {
                                'AttributeName': 'artist_name',
                                'KeyType': 'HASH'
                            }
                        ],
                        AttributeDefinitions=[
                            {
                                'AttributeName': 'artist_name',
                                'AttributeType': 'S'
                            }
                        ],
                        BillingMode='PAY_PER_REQUEST'
                    )
                    table.wait_until_exists()
                    print(f"✅ Tabela {settings.DYNAMODB_TABLE_NAME} criada com sucesso")
                    return True
                except Exception as create_error:
                    print(f"❌ Erro ao criar tabela: {create_error}")
                    return False
            else:
                print(f"❌ Erro ao verificar tabela: {e}")
                return False
    
    async def save_transaction(self, transaction: TransactionModel) -> bool:
        """Salva uma transação no DynamoDB"""
        if not self.table:
            return False
        
        try:
            item = {
                'artist_name': transaction.artist_name,
                'transaction_id': transaction.transaction_id,
                'songs': json.dumps(transaction.songs),
                'timestamp': transaction.timestamp,
                'cache_enabled': transaction.cache_enabled
            }
            
            import asyncio
            response = await asyncio.to_thread(self.table.put_item, Item=item)
            print(f"⤓ DynamoDB put_item - item: {item}")
            print(f"✅ DynamoDB put_item response HTTPStatusCode: {response.get('ResponseMetadata',{}).get('HTTPStatusCode')}")
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar transação no DynamoDB: {e}")
            return False
    
    async def get_transaction(self, artist_name: str) -> Optional[Dict[str, Any]]:
        """Busca uma transação no DynamoDB pelo nome do artista"""
        if not self.table:
            return None
        
        try:
            import asyncio
            response = await asyncio.to_thread(
                self.table.get_item,
                Key={'artist_name': artist_name}
            )
            
            if 'Item' in response:
                item = response['Item']
                
                # Verifica se 'songs' existe e não é None antes de fazer o parse
                if 'songs' in item and item['songs'] is not None:
                    try:
                        item['songs'] = json.loads(item['songs'])
                    except (json.JSONDecodeError, TypeError) as json_error:
                        print(f"⚠️ Erro ao fazer parse do JSON de músicas para {artist_name}: {json_error}")
                        item['songs'] = []  # Valor padrão em caso de erro
                else:
                    print(f"⚠️ Campo 'songs' não encontrado ou é None para {artist_name}")
                    item['songs'] = []  # Valor padrão
                
                return item
            return None
        except Exception as e:
            print(f"❌ Erro ao buscar transação no DynamoDB: {e}")
            return None
    
    async def update_cache_preference(self, artist_name: str, cache_enabled: bool) -> bool:
        """Atualiza a preferência de cache para um artista"""
        if not self.table:
            return False
        
        try:
            self.table.update_item(
                Key={'artist_name': artist_name},
                UpdateExpression='SET cache_enabled = :cache_enabled, #ts = :timestamp',
                ExpressionAttributeNames={'#ts': 'timestamp'},
                ExpressionAttributeValues={
                    ':cache_enabled': cache_enabled,
                    ':timestamp': datetime.now().isoformat()
                }
            )
            return True
        except Exception as e:
            print(f"❌ Erro ao atualizar preferência de cache no DynamoDB: {e}")
            return False


# Instância global do serviço
dynamodb_service = DynamoDBService()