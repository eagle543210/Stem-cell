from motor.motor_asyncio import AsyncIOMotorClient
import os

# 默认连接本地 Docker 中的 MongoDB
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = "aging_tracker"

class Database:
    client: AsyncIOMotorClient = None
    db = None

    async def connect(self):
        self.client = AsyncIOMotorClient(MONGO_URL)
        # 验证连接是否真实有效
        try:
            await self.client.admin.command('ping')
            self.db = self.client[DB_NAME]
            print(f"Successfully connected to MongoDB at {MONGO_URL}")
        except Exception as e:
            print(f"Failed to connect to MongoDB: {e}")
            raise e

    async def close(self):
        if self.client:
            self.client.close()
            print("MongoDB connection closed")

db = Database()
