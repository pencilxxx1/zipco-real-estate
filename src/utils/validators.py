"""
Data validation utilities for the ETL pipeline
"""
import re
import logging
from typing import Dict, List, Any, Tuple, Optional
from decimal import Decimal
from datetime import date, datetime

logger = logging.getLogger(__name__)

class DataValidator:
    """Validates data quality and integrity"""

    def __init__(self):
        self.errors = []
        self.warnings = []

    def validate_required_fields(self, record: Dict[str, Any], required_fields: List[str]) -> bool:
        """Validate that all required fields are present and not empty"""
        missing_fields = []
        for field in required_fields:
            if field not in record or record[field] is None or record[field] == '':
                missing_fields.append(field)

        if missing_fields:
            self.errors.append(f"Missing required fields: {', '.join(missing_fields)}")
            return False
        return True

    def validate_email(self, email: str) -> bool:
        """Validate email format"""
        if not email:
            return True  # Allow empty emails

        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            self.errors.append(f"Invalid email format: {email}")
            return False
        return True

    def validate_phone_number(self, phone: str) -> bool:
        """Validate phone number format"""
        if not phone:
            return True  # Allow empty phone numbers

        # Remove common separators and spaces
        clean_phone = re.sub(r'[\s\-\(\)\.]', '', phone)

        # Check for valid US phone number (10-11 digits)
        if not re.match(r'^(\+?1)?[2-9]\d{9}$', clean_phone):
            self.warnings.append(f"Invalid phone number format: {phone}")
            return False
        return True

    def validate_price_range(self, price: Decimal, min_price: Decimal = None, max_price: Decimal = None) -> bool:
        """Validate price is within reasonable range"""
        if price is None:
            return True

        if price <= 0:
            self.errors.append(f"Price must be positive: {price}")
            return False

        if min_price and price < min_price:
            self.warnings.append(f"Price below minimum threshold: {price} < {min_price}")
            return False

        if max_price and price > max_price:
            self.warnings.append(f"Price above maximum threshold: {price} > {max_price}")
            return False

        return True

    def validate_coordinates(self, latitude: Decimal, longitude: Decimal) -> bool:
        """Validate geographic coordinates"""
        if latitude is None or longitude is None:
            return True  # Allow missing coordinates

        if not (-90 <= latitude <= 90):
            self.errors.append(f"Invalid latitude: {latitude} (must be between -90 and 90)")
            return False

        if not (-180 <= longitude <= 180):
            self.errors.append(f"Invalid longitude: {longitude} (must be between -180 and 180)")
            return False

        return True

    def validate_year_built(self, year: int) -> bool:
        """Validate year built is reasonable"""
        if year is None:
            return True

        current_year = datetime.now().year
        if year < 1800 or year > current_year + 5:
            self.warnings.append(f"Unusual year built: {year}")
            return False

        return True

    def validate_square_footage(self, sqft: int) -> bool:
        """Validate square footage is reasonable"""
        if sqft is None:
            return True

        if sqft <= 0:
            self.errors.append(f"Square footage must be positive: {sqft}")
            return False

        if sqft < 100:
            self.warnings.append(f"Very small square footage: {sqft}")
        elif sqft > 50000:
            self.warnings.append(f"Very large square footage: {sqft}")

        return True

    def validate_bedrooms_bathrooms(self, bedrooms: int, bathrooms: Decimal) -> bool:
        """Validate bedroom and bathroom counts are reasonable"""
        valid = True

        if bedrooms is not None:
            if bedrooms < 0 or bedrooms > 20:
                self.warnings.append(f"Unusual bedroom count: {bedrooms}")
                valid = False

        if bathrooms is not None:
            if bathrooms < 0 or bathrooms > 20:
                self.warnings.append(f"Unusual bathroom count: {bathrooms}")
                valid = False

        return valid

    def validate_state_code(self, state: str) -> bool:
        """Validate US state code"""
        if not state:
            return False

        state = state.upper()
        valid_states = {
            'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
            'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
            'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
            'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
            'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY',
            'DC'  # District of Columbia
        }

        if state not in valid_states:
            self.errors.append(f"Invalid state code: {state}")
            return False
        return True

    def validate_zip_code(self, zip_code: str) -> bool:
        """Validate ZIP code format"""
        if not zip_code:
            return True  # Allow missing ZIP codes

        # US ZIP codes: 5 digits or 5+4 format
        if not re.match(r'^\d{5}(-\d{4})?$', zip_code):
            self.warnings.append(f"Invalid ZIP code format: {zip_code}")
            return False
        return True

    def validate_sale_property(self, property_data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """Validate a sale property record"""
        self.errors = []
        self.warnings = []

        # Required fields validation
        required_fields = ['listing_id', 'address', 'city', 'state']
        valid = self.validate_required_fields(property_data, required_fields)

        # State code validation
        if property_data.get('state'):
            self.validate_state_code(property_data['state'])

        # ZIP code validation
        if property_data.get('zip_code'):
            self.validate_zip_code(property_data['zip_code'])

        # Price validation
        if property_data.get('price'):
            self.validate_price_range(
                property_data['price'],
                min_price=Decimal('1000'),
                max_price=Decimal('100000000')
            )

        # Coordinates validation
        if property_data.get('latitude') and property_data.get('longitude'):
            self.validate_coordinates(property_data['latitude'], property_data['longitude'])

        # Year built validation
        if property_data.get('year_built'):
            self.validate_year_built(property_data['year_built'])

        # Square footage validation
        if property_data.get('square_feet'):
            self.validate_square_footage(property_data['square_feet'])

        # Bedroom/bathroom validation
        self.validate_bedrooms_bathrooms(
            property_data.get('bedrooms'),
            property_data.get('bathrooms')
        )

        return len(self.errors) == 0, self.errors.copy(), self.warnings.copy()

    def validate_rental_property(self, property_data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """Validate a rental property record"""
        self.errors = []
        self.warnings = []

        # Required fields validation
        required_fields = ['listing_id', 'address', 'city', 'state']
        valid = self.validate_required_fields(property_data, required_fields)

        # State code validation
        if property_data.get('state'):
            self.validate_state_code(property_data['state'])

        # ZIP code validation
        if property_data.get('zip_code'):
            self.validate_zip_code(property_data['zip_code'])

        # Rent price validation
        if property_data.get('rent_price'):
            self.validate_price_range(
                property_data['rent_price'],
                min_price=Decimal('100'),
                max_price=Decimal('50000')
            )

        # Coordinates validation
        if property_data.get('latitude') and property_data.get('longitude'):
            self.validate_coordinates(property_data['latitude'], property_data['longitude'])

        # Square footage validation
        if property_data.get('square_feet'):
            self.validate_square_footage(property_data['square_feet'])

        # Bedroom/bathroom validation
        self.validate_bedrooms_bathrooms(
            property_data.get('bedrooms'),
            property_data.get('bathrooms')
        )

        return len(self.errors) == 0, self.errors.copy(), self.warnings.copy()

class DataQualityReporter:
    """Reports data quality metrics and issues"""

    def __init__(self):
        self.total_records = 0
        self.valid_records = 0
        self.error_records = 0
        self.warning_records = 0
        self.error_summary = {}
        self.warning_summary = {}

    def add_validation_result(self, is_valid: bool, errors: List[str], warnings: List[str]):
        """Add validation result to the report"""
        self.total_records += 1

        if is_valid:
            self.valid_records += 1
        else:
            self.error_records += 1

        if warnings:
            self.warning_records += 1

        # Count error types
        for error in errors:
            error_type = error.split(':')[0] if ':' in error else error
            self.error_summary[error_type] = self.error_summary.get(error_type, 0) + 1

        # Count warning types
        for warning in warnings:
            warning_type = warning.split(':')[0] if ':' in warning else warning
            self.warning_summary[warning_type] = self.warning_summary.get(warning_type, 0) + 1

    def get_quality_score(self) -> float:
        """Calculate overall data quality score (0-100)"""
        if self.total_records == 0:
            return 100.0

        return (self.valid_records / self.total_records) * 100

    def get_summary(self) -> Dict[str, Any]:
        """Get data quality summary"""
        return {
            'total_records': self.total_records,
            'valid_records': self.valid_records,
            'error_records': self.error_records,
            'warning_records': self.warning_records,
            'quality_score': self.get_quality_score(),
            'error_summary': self.error_summary,
            'warning_summary': self.warning_summary
        }