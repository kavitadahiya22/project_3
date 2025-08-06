"""
MongoDB connection management
"""

from motor.motor_asyncio import AsyncIOMotorClient
import logging
from app.config import settings

# Global variables for database connection
client: AsyncIOMotorClient = None
database = None

async def connect_to_mongo():
    """Create database connection"""
    global client, database
    try:
        client = AsyncIOMotorClient(settings.MONGO_URL)
        database = client[settings.MONGO_DB_NAME]
        
        # Test the connection
        await client.admin.command('ping')
        logging.info(f"✅ Connected to MongoDB at {settings.MONGO_URL}")
        
        # Create indexes for better performance
        await create_indexes()
        
    except Exception as e:
        logging.error(f"❌ Failed to connect to MongoDB: {e}")
        raise e

async def close_mongo_connection():
    """Close database connection"""
    global client
    if client:
        client.close()
        logging.info("🔌 MongoDB connection closed")

async def create_indexes():
    """Create database indexes for better performance"""
    try:
        # Create indexes for reports collection
        await database.reports.create_index("report_id", unique=True)
        await database.reports.create_index("target")
        await database.reports.create_index("generated_at")
        await database.reports.create_index("scan_type")
        
        # Create indexes for vulnerabilities collection
        await database.vulnerabilities.create_index("report_id")
        await database.vulnerabilities.create_index("severity")
        await database.vulnerabilities.create_index("type")
        
        # Create indexes for scan_results collection
        await database.scan_results.create_index("report_id")
        await database.scan_results.create_index("target")
        await database.scan_results.create_index("scan_timestamp")
        
        logging.info("✅ Database indexes created successfully")
        
    except Exception as e:
        logging.warning(f"⚠️ Failed to create indexes: {e}")

def get_database():
    """Get database instance"""
    return database

def get_collection(collection_name: str):
    """Get specific collection"""
    return database[collection_name]
