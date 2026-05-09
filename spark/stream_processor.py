import os

# Hadoop settings for Windows
os.environ["HADOOP_HOME"] = "C:/hadoop"
os.environ["hadoop.home.dir"] = "C:/hadoop"

from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *

# Create Spark Session
spark = SparkSession.builder \
    .appName("TrafficStreaming") \
    .config("spark.hadoop.fs.file.impl", "org.apache.hadoop.fs.LocalFileSystem") \
    .config("spark.hadoop.fs.AbstractFileSystem.file.impl", "org.apache.hadoop.fs.local.LocalFs") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# Define schema
schema = StructType([
    StructField("sensor_id", StringType(), True),
    StructField("timestamp", StringType(), True),
    StructField("vehicle_count", IntegerType(), True),
    StructField("avg_speed", IntegerType(), True)
])

# Read from Kafka
df = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "localhost:9092") \
    .option("subscribe", "traffic-data") \
    .load()

# Convert Kafka value to string
json_df = df.selectExpr("CAST(value AS STRING)")

# Parse JSON
traffic_df = json_df.select(
    from_json(col("value"), schema).alias("data")
).select("data.*")

# Create congestion index
processed_df = traffic_df.withColumn(
    "congestion_index",
    col("vehicle_count") / col("avg_speed")
)

# Detect critical traffic
alerts_df = processed_df.filter(col("avg_speed") < 10)

print("Starting Spark Streaming...")

# Save processed traffic data
query1 = processed_df.writeStream \
    .outputMode("append") \
    .format("csv") \
    .option(
        "path",
        "C:/Users/ASUS/OneDrive/Desktop/abda-mini-project/reports/traffic_data"
    ) \
    .option(
        "checkpointLocation",
        "C:/Users/ASUS/OneDrive/Desktop/abda-mini-project/reports/checkpoints"
    ) \
    .start()

# Output alerts separately
query2 = alerts_df.writeStream \
    .outputMode("append") \
    .format("console") \
    .start()

query1.awaitTermination()
query2.awaitTermination()