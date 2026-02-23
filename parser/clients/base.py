import os
import httpx
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseClient(ABC):
    def __init__(self):
        self.proxy_url = os.getenv("PROXY_URL")

    async def _get_client(self) -> httpx.AsyncClient:
        """
        Creates and returns an httpx.AsyncClient with proxy configuration.
        """
        proxies = None
        if self.proxy_url:
            proxies = self.proxy_url

        return httpx.AsyncClient(proxies=proxies, timeout=30.0, follow_redirects=True)

    @abstractmethod
    async def get_listings(self) -> List[Dict[str, Any]]:
        """Fetch listings from the source. Must be implemented by subclasses."""
        pass

    async def fetch_page(self, url: str, **kwargs) -> str:
        """
        Helper method to fetch a page content using the configured client.
        Useful for future real implementations.
        """
        async with await self._get_client() as client:
            try:
                response = await client.get(url, **kwargs)
                response.raise_for_status()
                return response.text
            except httpx.RequestError as e:
                # Log error or re-raise
                print(f"An error occurred while requesting {e.request.url!r}.")
                raise
            except httpx.HTTPStatusError as e:
                print(f"Error response {e.response.status_code} while requesting {e.request.url!r}.")
                raise
