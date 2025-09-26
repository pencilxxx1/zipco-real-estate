"""
Data transformation module for property listings
"""
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import re
from decimal import Decimal, InvalidOperation

logger = logging.getLogger(__name__)

class PropertyTransformer:
    """Transforms raw property data into database-ready format"""

    def __init__(self):
        self.required_sale_fields = ['address', 'city', 'state', 'price']
        self.required_rental_fields = ['address', 'city', 'state', 'rent']

    def clean_string(self, value: Any) -> Optional[str]:
        """Clean and standardize string values"""
        if value is None:
            return None

        if isinstance(value, str):
            # Remove extra whitespace and special characters
            cleaned = re.sub(r'\s+', ' ', str(value).strip())
            return cleaned if cleaned else None

        return str(value).strip() if str(value).strip() else None

    def clean_numeric(self, value: Any, decimal_places: int = 2) -> Optional[Decimal]:
        """Clean and convert numeric values to Decimal"""
        if value is None or value == '':
            return None

        try:
            # Remove currency symbols and commas
            if isinstance(value, str):
                cleaned = re.sub(r'[$,\s]', '', value)
                if not cleaned:
                    return None
                value = cleaned

            return Decimal(str(value)).quantize(Decimal('0.' + '0' * decimal_places))
        except (InvalidOperation, ValueError):
            logger.warning(f"Could not convert '{value}' to decimal")
            return None

    def clean_integer(self, value: Any) -> Optional[int]:
        """Clean and convert values to integer"""
        if value is None or value == '':
            return None

        try:
            if isinstance(value, str):
                # Remove non-numeric characters except decimal point
                cleaned = re.sub(r'[^\d.]', '', value)
                if not cleaned:
                    return None
                value = cleaned

            return int(float(value))
        except (ValueError, TypeError):
            logger.warning(f"Could not convert '{value}' to integer")
            return None

    def clean_date(self, value: Any) -> Optional[date]:
        """Clean and convert date values"""
        if value is None or value == '':
            return None

        try:
            if isinstance(value, str):
                # Try various date formats
                for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M:%S.%fZ']:
                    try:
                        return datetime.strptime(value, fmt).date()
                    except ValueError:
                        continue

                # If no format matches, return None
                return None
            elif isinstance(value, datetime):
                return value.date()
            elif isinstance(value, date):
                return value

        except Exception as e:
            logger.warning(f"Could not convert '{value}' to date: {str(e)}")

        return None

    def extract_coordinates(self, listing: Dict[str, Any]) -> tuple[Optional[Decimal], Optional[Decimal]]:
        """Extract latitude and longitude from listing data"""
        lat = lng = None

        # Try different possible field names for coordinates
        coordinate_fields = [
            ('latitude', 'longitude'),
            ('lat', 'lng'),
            ('lat', 'lon'),
            ('location.lat', 'location.lng'),
            ('coordinates.lat', 'coordinates.lng')
        ]

        for lat_field, lng_field in coordinate_fields:
            if '.' in lat_field:
                # Nested field access
                parts = lat_field.split('.')
                lat_value = listing
                for part in parts:
                    lat_value = lat_value.get(part, {}) if isinstance(lat_value, dict) else None
                    if lat_value is None:
                        break
            else:
                lat_value = listing.get(lat_field)

            if '.' in lng_field:
                # Nested field access
                parts = lng_field.split('.')
                lng_value = listing
                for part in parts:
                    lng_value = lng_value.get(part, {}) if isinstance(lng_value, dict) else None
                    if lng_value is None:
                        break
            else:
                lng_value = listing.get(lng_field)

            if lat_value is not None and lng_value is not None:
                lat = self.clean_numeric(lat_value, 8)
                lng = self.clean_numeric(lng_value, 8)
                if lat is not None and lng is not None:
                    break

        return lat, lng

    def transform_sale_listing(self, listing: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Transform raw sale listing data"""
        try:
            # Extract coordinates
            latitude, longitude = self.extract_coordinates(listing)

            # Calculate price per square foot
            price = self.clean_numeric(listing.get('price'))
            sqft = self.clean_integer(listing.get('squareFeet') or listing.get('square_feet') or listing.get('sqft'))
            price_per_sqft = None
            if price and sqft and sqft > 0:
                price_per_sqft = price / sqft

            # Generate listing_id if not present
            listing_id = (
                self.clean_string(listing.get('id')) or 
                self.clean_string(listing.get('listingId')) or 
                self.clean_string(listing.get('propertyId')) or
                f"sale_{hash(str(listing.get('address', '')))}_{hash(str(listing.get('price', '')))}"
            )

            transformed = {
                'listing_id': listing_id,
                'address': self.clean_string(listing.get('address') or listing.get('formattedAddress')),
                'city': self.clean_string(listing.get('city') or listing.get('extracted_city')),
                'state': self.clean_string(listing.get('state') or listing.get('extracted_state')),
                'zip_code': self.clean_string(listing.get('zipCode') or listing.get('zip') or listing.get('postalCode')),
                'property_type': self.clean_string(listing.get('propertyType') or listing.get('type') or listing.get('propertySubType')),
                'bedrooms': self.clean_integer(listing.get('bedrooms') or listing.get('beds') or listing.get('bedsTotal')),
                'bathrooms': self.clean_numeric(listing.get('bathrooms') or listing.get('baths') or listing.get('bathsTotal'), 1),
                'square_feet': sqft,
                'lot_size': self.clean_numeric(listing.get('lotSize') or listing.get('lot_size') or listing.get('lotSizeSquareFeet')),
                'year_built': self.clean_integer(listing.get('yearBuilt') or listing.get('year_built') or listing.get('builtYear')),
                'price': price,
                'price_per_sqft': price_per_sqft,
                'listing_date': self.clean_date(listing.get('listDate') or listing.get('listing_date') or listing.get('datePosted')),
                'status': self.clean_string(listing.get('status') or 'Active'),
                'mls_number': self.clean_string(listing.get('mlsNumber') or listing.get('mls') or listing.get('mlsId')),
                'description': self.clean_string(listing.get('description') or listing.get('remarks')),
                'latitude': latitude,
                'longitude': longitude
            }

            # Validate required fields
            if not all(transformed.get(field) for field in ['listing_id', 'address', 'city', 'state']):
                logger.warning(f"Sale listing missing required fields: {listing_id}")
                return None

            return transformed

        except Exception as e:
            logger.error(f"Error transforming sale listing: {str(e)}")
            return None

    def transform_rental_listing(self, listing: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Transform raw rental listing data"""
        try:
            # Extract coordinates
            latitude, longitude = self.extract_coordinates(listing)

            # Calculate rent per square foot
            rent = self.clean_numeric(listing.get('rent') or listing.get('price') or listing.get('rentPrice'))
            sqft = self.clean_integer(listing.get('squareFeet') or listing.get('square_feet') or listing.get('sqft'))
            rent_per_sqft = None
            if rent and sqft and sqft > 0:
                rent_per_sqft = rent / sqft

            # Process amenities
            amenities = listing.get('amenities', [])
            if isinstance(amenities, str):
                amenities = [amenities]
            elif not isinstance(amenities, list):
                amenities = []

            # Generate listing_id if not present
            listing_id = (
                self.clean_string(listing.get('id')) or 
                self.clean_string(listing.get('listingId')) or 
                self.clean_string(listing.get('propertyId')) or
                f"rent_{hash(str(listing.get('address', '')))}_{hash(str(listing.get('rent', '')))}"
            )

            transformed = {
                'listing_id': listing_id,
                'address': self.clean_string(listing.get('address') or listing.get('formattedAddress')),
                'city': self.clean_string(listing.get('city') or listing.get('extracted_city')),
                'state': self.clean_string(listing.get('state') or listing.get('extracted_state')),
                'zip_code': self.clean_string(listing.get('zipCode') or listing.get('zip') or listing.get('postalCode')),
                'property_type': self.clean_string(listing.get('propertyType') or listing.get('type') or listing.get('propertySubType')),
                'bedrooms': self.clean_integer(listing.get('bedrooms') or listing.get('beds') or listing.get('bedsTotal')),
                'bathrooms': self.clean_numeric(listing.get('bathrooms') or listing.get('baths') or listing.get('bathsTotal'), 1),
                'square_feet': sqft,
                'rent_price': rent,
                'rent_per_sqft': rent_per_sqft,
                'lease_term': self.clean_string(listing.get('leaseTerm') or listing.get('lease_term') or listing.get('leaseLength')),
                'deposit': self.clean_numeric(listing.get('deposit') or listing.get('securityDeposit') or listing.get('depositAmount')),
                'available_date': self.clean_date(listing.get('availableDate') or listing.get('available_date') or listing.get('dateAvailable')),
                'status': self.clean_string(listing.get('status') or 'Active'),
                'pet_policy': self.clean_string(listing.get('petPolicy') or listing.get('pets') or listing.get('petFriendly')),
                'parking': self.clean_string(listing.get('parking') or listing.get('parkingSpaces')),
                'amenities': amenities,
                'description': self.clean_string(listing.get('description') or listing.get('remarks')),
                'latitude': latitude,
                'longitude': longitude
            }

            # Validate required fields
            if not all(transformed.get(field) for field in ['listing_id', 'address', 'city', 'state']):
                logger.warning(f"Rental listing missing required fields: {listing_id}")
                return None

            return transformed

        except Exception as e:
            logger.error(f"Error transforming rental listing: {str(e)}")
            return None

    def transform_batch(self, listings: List[Dict[str, Any]], listing_type: str) -> List[Dict[str, Any]]:
        """Transform a batch of listings"""
        transformed_listings = []
        transform_func = self.transform_sale_listing if listing_type == 'sale' else self.transform_rental_listing

        for listing in listings:
            transformed = transform_func(listing)
            if transformed:
                transformed_listings.append(transformed)

        logger.info(f"Transformed {len(transformed_listings)} out of {len(listings)} {listing_type} listings")
        return transformed_listings