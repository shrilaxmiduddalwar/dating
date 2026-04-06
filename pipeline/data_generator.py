import json
import random
from faker import Faker
import os

fake = Faker()
Faker.seed(42)
random.seed(42)

def generate_profiles(n=1000):
    profiles = []
    # 5 Traits: Extroversion, Adventurousness, Analytical, Spontaneity, Romance
    # Scale: 1 to 10
    for i in range(1, n + 1):
        profile = {
            "user_id": i,
            "name": fake.name(),
            "age": random.randint(18, 50),
            "city": fake.city(),
            "traits": [random.randint(1, 10) for _ in range(5)]
        }
        profiles.append(profile)
    return profiles

if __name__ == "__main__":
    print("Generating synthetic Big Data profiles...")
    data = generate_profiles(5000)
    
    # Save to JSON
    output_path = os.path.join(os.path.dirname(__file__), "users.json")
    with open(output_path, "w") as f:
        for profile in data:
            f.write(json.dumps(profile) + "\n")
            
    print(f"Generated {len(data)} profiles and saved to {output_path}")
