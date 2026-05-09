import json
import random
import time
from datetime import datetime
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

junctions = [
    "JUNCTION_1",
    "JUNCTION_2",
    "JUNCTION_3",
    "JUNCTION_4"
]

print("Traffic producer started...")

while True:

    sensor_id = random.choice(junctions)

    # occasional critical traffic
    if random.randint(1, 10) == 1:
        avg_speed = random.randint(3, 9)
    else:
        avg_speed = random.randint(20, 60)

    data = {
        "sensor_id": sensor_id,
        "timestamp": datetime.now().isoformat(),
        "vehicle_count": random.randint(10, 120),
        "avg_speed": avg_speed
    }

    producer.send('traffic-data', value=data)

    print(f"Sent: {data}")

    time.sleep(1)