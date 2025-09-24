import asyncio
import sys
from datetime import datetime
import json

sys.path.append(r"c:\Users\guisa\Projetos\confitec\genius-api")

from app.services import dynamodb_service
from app.models import TransactionModel

async def main():
    # Cria transação de teste
    transaction = TransactionModel(
        transaction_id="test-transaction-123",
        artist_name="Test Artist",
        songs=[{"id": 1, "title": "Test Song", "artist": "Test Artist", "url": "http://example.com"}],
        timestamp=datetime.now().isoformat(),
        cache_enabled=True
    )

    ok = await dynamodb_service.save_transaction(transaction)
    if ok:
        print("✅ Test transaction saved successfully")
    else:
        print("❌ Failed to save test transaction. Check DynamoDB connection and permissions.")

if __name__ == '__main__':
    asyncio.run(main())
