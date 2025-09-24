import sys
import asyncio
sys.path.append(r"c:\Users\guisa\Projetos\confitec\genius-api")

from app.config import settings
import boto3
from botocore.exceptions import ClientError


def main():
    try:
        dynamodb = boto3.resource(
            'dynamodb',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )
        table = dynamodb.Table(settings.DYNAMODB_TABLE_NAME)

        resp = table.scan(Limit=20)
        items = resp.get('Items', [])
        print(f"Found {len(items)} item(s) (showing up to 20):")
        for i, it in enumerate(items, start=1):
            print(f"--- Item {i} ---")
            for k, v in it.items():
                print(f"{k}: {v}")

    except ClientError as e:
        print(f"AWS ClientError: {e}")
    except Exception as e:
        print(f"Error scanning table: {e}")


if __name__ == '__main__':
    main()
