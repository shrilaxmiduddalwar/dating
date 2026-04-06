"""
Big Data Compatibility Processor using Apache Spark
This script performs a large-scale similarity join using Locality Sensitive Hashing (LSH)
to find the top matches for each user in a synthetic dataset.
"""

import os
import json
import pymongo
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, collect_list, struct, row_number, udf
from pyspark.sql.window import Window
from pyspark.ml.linalg import Vectors, VectorUDT
from pyspark.ml.feature import BucketedRandomProjectionLSH

def process_data():
    """Main Spark Job to process user traits and find pairs with low Euclidean distance."""
    
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    DB_NAME = "dating_db"
    COLLECTION_NAME = "matches"

    # Initialize Spark Session
    # We specify some memory configs to handle potential local limitations
    spark = SparkSession.builder \
        .appName("RelationshipSimilarityLSH") \
        .config("spark.driver.memory", "2g") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")

    # 1. Load data from JSON (one record per line)
    data_path = os.path.join(os.path.dirname(__file__), "users.json")
    if not os.path.exists(data_path):
        print(f"Error: {data_path} not found. Run data_generator.py first.")
        return

    print(f"[Spark] Loading user profiles from {data_path}...")
    df = spark.read.json(data_path)

    # 2. Vectorize Traits
    # Spark MLlib requires feature columns to be in Vector format
    list_to_vector_udf = udf(lambda l: Vectors.dense(l), VectorUDT())
    df_vector = df.withColumn("features", list_to_vector_udf(col("traits")))

    # 3. Apply Locality Sensitive Hashing (LSH)
    # LSH is used for approximate nearest neighbor search in high-dimensional spaces.
    # It hashes similar items into the same buckets with high probability.
    print("[Spark] Fitting LSH model for approximate similarity join...")
    brp = BucketedRandomProjectionLSH(
        inputCol="features", 
        outputCol="hashes", 
        bucketLength=2.0,  # Smaller bucketLength = more precise but more compute
        numHashTables=3
    )
    model = brp.fit(df_vector)
    
    # 4. Compute Pairwise Similarity
    # This approximateSimilarityJoin finds pairs (dfA, dfB) where distance <= threshold
    print("[Spark] Computing matches within Euclidean Distance threshold (5.0)...")
    matches = model.approxSimilarityJoin(
        df_vector, df_vector, 
        threshold=5.0, 
        distCol="EuclideanDistance"
    ).filter(col("datasetA.user_id") != col("datasetB.user_id"))

    # 5. Extract Top 5 Matches per User
    # We use a Window function to rank the closest matches for each user
    print("[Spark] Filtering to Top 5 matches per user...")
    windowSpec = Window.partitionBy("datasetA.user_id").orderBy("EuclideanDistance")
    
    top_matches = matches.withColumn("rank", row_number().over(windowSpec)) \
        .filter(col("rank") <= 5)
    
    # 6. Format and Save to MongoDB
    # We group matches into a nested list for easy lookup in the web app
    print("[Spark] Formatting and exporting to MongoDB...")
    final_output = top_matches.select(
        col("datasetA.user_id").alias("user_id"),
        struct(
            col("datasetB.user_id").alias("match_id"),
            col("datasetB.name").alias("match_name"),
            col("datasetB.city").alias("match_city"),
            col("EuclideanDistance").alias("dist")
        ).alias("match_detail")
    ).groupBy("user_id").agg(collect_list("match_detail").alias("top_matches"))

    # Connecting via Pymongo for reliable local execution without extra JARs
    try:
        client = pymongo.MongoClient(MONGO_URI)
        db = client[DB_NAME]
        collection = db[COLLECTION_NAME]
        
        # Clear existing matches
        collection.drop()
        
        # Convert Spark records to JSON and insert via Pymongo
        records = final_output.toJSON().collect()
        docs = [json.loads(r) for r in records]
        
        if docs:
            collection.insert_many(docs)
            print(f"[Spark] Successfully synced {len(docs)} user match records to MongoDB.")
        else:
            print("[Spark] No matches found within the distance threshold.")
            
    except Exception as e:
        print(f"[Spark] MongoDB sync failed: {e}")
    finally:
        spark.stop()

if __name__ == "__main__":
    process_data()
