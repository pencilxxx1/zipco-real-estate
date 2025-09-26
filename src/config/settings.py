"""
Configuration settings for Zipco Real Estate ETL Pipeline
"""
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Application settings and configuration"""

    # API Configuration
    API_KEY: str = os.getenv('API_KEY', '')
    BASE_URL: str = "https://api.rentcast.io/v1"

    # Database Configuration
    DB_HOST: str = os.getenv('DB_HOST', 'localhost')
    DB_PORT: str = os.getenv('DB_PORT', '5432')
    DB_NAME: str = os.getenv('DB_NAME', 'zipco_real_estate_db')
    DB_USER: str = os.getenv('DB_USER', 'postgres')
    DB_PASSWORD: str = os.getenv('DB_PASSWORD', '')

    # ETL Configuration
    BATCH_SIZE: int = int(os.getenv('BATCH_SIZE', '100'))
    MAX_RETRIES: int = int(os.getenv('MAX_RETRIES', '3'))
    RETRY_DELAY: int = int(os.getenv('RETRY_DELAY', '5'))

    # Logging Configuration
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE: str = os.getenv('LOG_FILE', 'logs/etl_pipeline.log')

    # Target Locations
    LOCATIONS: List[Dict[str, str]] = [
        {"city": "Austin", "state": "TX"},
        {"city": "Miami", "state": "FL"},
        {"city": "Seattle", "state": "WA"}
    ]

    # API Endpoints
    SALE_ENDPOINT: str = "/listings/sale"
    RENTAL_ENDPOINT: str = "/listings/rental/long-term"

    # Request Parameters
    DEFAULT_PARAMS: Dict[str, Any] = {
        "status": "Active",
        "limit": 200
    }

    @classmethod
    def get_sale_url(cls, city: str, state: str) -> str:
        """Generate sale listings URL for given city and state"""
        return f"{cls.BASE_URL}{cls.SALE_ENDPOINT}?city={city}&state={state}&status=Active&limit=200"

    @classmethod
    def get_rental_url(cls, city: str, state: str) -> str:
        """Generate rental listings URL for given city and state"""
        return f"{cls.BASE_URL}{cls.RENTAL_ENDPOINT}?city={city}&state={state}&status=Active&limit=200"

    @classmethod
    def get_api_headers(cls) -> Dict[str, str]:
        """Get API headers with authentication"""
        return {
            "X-Api-Key": cls.API_KEY,
            "Content-Type": "application/json"
        }

settings = Settings()