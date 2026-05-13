import hashlib
import json
import os
from typing import Optional

import redis
from dotenv import load_dotenv

load_dotenv()


class Cache:
    def __init__(self):
        self.client = redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            decode_responses=True,
        )

    def _make_key(self, query: str) -> str:
        """
        Convert a potentially long query into a fixed-length cache key.
        """
        digest = hashlib.sha256(query.encode("utf-8")).hexdigest()
        return f"query:{digest}"

    def get(self, query: str) -> Optional[str]:
        """
        Return the cached answer if present, otherwise None.
        """
        key = self._make_key(query)
        return self.client.get(key)

    def set(
        self,
        query: str,
        answer: str,
        ttl_seconds: int = 3600,
    ):
        """
        Store the answer with an expiration time (default: 1 hour).
        """
        key = self._make_key(query)
        self.client.setex(key, ttl_seconds, answer)


def main():
    cache = Cache()

    query = "What are KYC requirements?"
    answer = "KYC requires proof of identity and address."

    # Store
    cache.set(query, answer)
    print("Stored answer in cache")

    # Retrieve
    cached = cache.get(query)
    print("Retrieved from cache:")
    print(cached)


if __name__ == "__main__":
    main()