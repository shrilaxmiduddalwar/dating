import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pymongo
import math
import os

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("dating-api")

app = FastAPI(title="Big Data Compatibility API")

# Allow CORS for local testing frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration from environment or defaults
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = "dating_db"

def get_db_client():
    try:
        client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
        # Force a call to check connectivity
        client.admin.command('ping')
        return client
    except Exception as e:
        logger.warning(f"Could not connect to MongoDB: {e}")
        return None

class UserRequest(BaseModel):
    user1_answers: list[int]
    user2_answers: list[int]

def calculate_compatibility(traits1, traits2):
    # Calculate Euclidean distance
    if not traits1 or not traits2 or len(traits1) != len(traits2):
        return 0, 0
    
    # max distance for 5 traits on a 1-10 scale = sqrt((9^2)*5) = ~20.12
    max_d = math.sqrt(81 * 5)
    
    distance = math.sqrt(sum((t1 - t2) ** 2 for t1, t2 in zip(traits1, traits2)))
    score_percentage = max(0, 100 - (distance / max_d) * 100)
    
    return round(score_percentage), distance

@app.post("/api/compatibility")
def get_compatibility(payload: UserRequest):
    logger.info(f"Processing compatibility request for user scores.")
    
    # Calculate the compatibility of the two active users based on answers
    score, dist = calculate_compatibility(payload.user1_answers, payload.user2_answers)
    
    db_status = "Big Data Pipeline Offline (Local Mode)"
    
    client = get_db_client()
    if client:
        try:
            db = client[DB_NAME]
            if "matches" in db.list_collection_names():
                total_matches = db["matches"].count_documents({})
                db_status = f"{total_matches} profiles analyzed by Spark in MongoDB."
            else:
                db_status = "Dataset generated but not yet processed by Spark."
        except Exception as e:
            logger.error(f"DB Query Error: {e}")
            db_status = "Error querying Big Data insights."
        finally:
            client.close()
        
    return {
        "status": "success",
        "compatibility_score": score,
        "euclidean_distance": round(dist, 2),
        "message": "Real-time vector analysis complete.",
        "big_data_insights": db_status
    }

@app.get("/")
def health_check():
    return {"status": "online", "version": "1.0.0"}
