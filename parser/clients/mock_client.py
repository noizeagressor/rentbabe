import uuid
import random
from typing import List, Dict, Any
from .base import BaseClient

class MockClient(BaseClient):
    def __init__(self, source_name: str = "mock_cian"):
        super().__init__()
        self.source_name = source_name

    async def get_listings(self) -> List[Dict[str, Any]]:
        listings = []
        # Generate a random number of listings
        for _ in range(random.randint(1, 3)):
            listing_uuid = str(uuid.uuid4())
            # Randomly decide if rent or buy for matching purposes
            deal_type = random.choice(["rent", "buy"])

            listings.append({
                "external_id": listing_uuid,
                "source": self.source_name,
                "city": random.choice(["Санкт-Петербург", "Москва", "Другой город"]),
                "price": random.randint(20000, 100000) if deal_type == "rent" else random.randint(5000000, 20000000),
                "rooms": random.choice(["1", "2", "3", "studio"]),
                "area": float(random.randint(30, 100)),
                "address": f"Улица Примерная, дом {random.randint(1, 100)}",
                "lat": 55.75 + random.random() * 0.1,
                "lon": 37.61 + random.random() * 0.1,
                "photo_url": "https://via.placeholder.com/300.png",
                "url": f"https://example.com/listing/{listing_uuid}",
                "hash_signature": uuid.uuid4().hex,

                # Extra field for matching logic, not in DB model
                "deal_type": deal_type,
                "property_type": "flat", # Assuming flat for now
                "commission": 0 # Assuming 0 for now
            })
        return listings
