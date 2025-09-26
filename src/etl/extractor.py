"""
Data extraction module for RentCast API
"""
import requests
import logging
import time
from typing import Dict, List, Any, Optional, Tuple
from retry import retry
from src.config.settings import settings

logger = logging.getLogger(__name__)

class RentCastExtractor:
    """Extracts property data from RentCast API"""

    def __init__(self):
        self.api_key = settings.API_KEY
        self.base_url = settings.BASE_URL
        self.headers = settings.get_api_headers()
        self.max_retries = settings.MAX_RETRIES
        self.retry_delay = settings.RETRY_DELAY

    @retry(tries=3, delay=5, backoff=2)
    def _make_request(self, url: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Make HTTP request to RentCast API with retry logic"""
        try:
            logger.info(f"Making API request to: {url}")
            response = requests.get(
                url,
                headers=self.headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()

            data = response.json()
            
            # Handle both list and dict responses
            if isinstance(data, list):
                logger.info(f"Successfully retrieved data: {len(data)} listings")
                return {"listings": data}  # Wrap list in dict for consistency
            else:
                logger.info(f"Successfully retrieved data: {len(data.get('listings', []))} listings")
                return data

        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {str(e)}")
            raise
        except ValueError as e:
            logger.error(f"Invalid JSON response: {str(e)}")
            raise

    def extract_sale_listings(self, city: str, state: str) -> List[Dict[str, Any]]:
        """Extract sale listings for a specific city and state"""
        url = settings.get_sale_url(city, state)
        try:
            response_data = self._make_request(url)
            listings = response_data.get('listings', [])

            logger.info(f"Extracted {len(listings)} sale listings for {city}, {state}")
            return listings

        except Exception as e:
            logger.error(f"Failed to extract sale listings for {city}, {state}: {str(e)}")
            raise

    def extract_rental_listings(self, city: str, state: str) -> List[Dict[str, Any]]:
        """Extract rental listings for a specific city and state"""
        url = settings.get_rental_url(city, state)
        try:
            response_data = self._make_request(url)
            listings = response_data.get('listings', [])

            logger.info(f"Extracted {len(listings)} rental listings for {city}, {state}")
            return listings

        except Exception as e:
            logger.error(f"Failed to extract rental listings for {city}, {state}: {str(e)}")
            raise

    def extract_all_listings(self) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Extract all sale and rental listings for configured locations"""
        all_sale_listings = []
        all_rental_listings = []

        for location in settings.LOCATIONS:
            city = location['city']
            state = location['state']

            try:
                # Extract sale listings
                sale_listings = self.extract_sale_listings(city, state)
                all_sale_listings.extend(sale_listings)

                # Add location metadata to each listing
                for listing in sale_listings:
                    listing['extracted_city'] = city
                    listing['extracted_state'] = state
                    listing['listing_type'] = 'sale'

                # Small delay between requests to respect rate limits
                time.sleep(1)

                # Extract rental listings
                rental_listings = self.extract_rental_listings(city, state)
                all_rental_listings.extend(rental_listings)

                # Add location metadata to each listing
                for listing in rental_listings:
                    listing['extracted_city'] = city
                    listing['extracted_state'] = state
                    listing['listing_type'] = 'rental'

                # Small delay between requests
                time.sleep(1)

            except Exception as e:
                logger.error(f"Failed to extract listings for {city}, {state}: {str(e)}")
                continue

        logger.info(f"Total extracted: {len(all_sale_listings)} sale listings, {len(all_rental_listings)} rental listings")
        return all_sale_listings, all_rental_listings

    def get_api_status(self) -> Dict[str, Any]:
        """Check API status and rate limit information"""
        try:
            # Make a simple request to check API status
            url = f"{self.base_url}/listings/sale"
            params = {"city": "Austin", "state": "TX", "limit": 1}

            response = requests.get(
                url,
                headers=self.headers,
                params=params,
                timeout=10
            )

            status_info = {
                "status_code": response.status_code,
                "rate_limit_remaining": response.headers.get('X-RateLimit-Remaining', 'Unknown'),
                "rate_limit_limit": response.headers.get('X-RateLimit-Limit', 'Unknown'),
                "rate_limit_reset": response.headers.get('X-RateLimit-Reset', 'Unknown'),
                "api_accessible": response.status_code == 200
            }

            logger.info(f"API Status: {status_info}")
            return status_info

        except Exception as e:
            logger.error(f"Failed to check API status: {str(e)}")
            return {"api_accessible": False, "error": str(e)}