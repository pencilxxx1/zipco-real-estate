"""
Data loading module for PostgreSQL database
"""
import json
import logging
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime
import psycopg2
from psycopg2.extras import execute_values
from src.database.connection import db_manager

logger = logging.getLogger(__name__)

class DatabaseLoader:
    """Loads transformed data into PostgreSQL database"""

    def __init__(self):
        self.db_manager = db_manager

    def create_etl_run(self, pipeline_name: str) -> str:
        """Create a new ETL run record and return run_id"""
        run_id = str(uuid.uuid4())

        with self.db_manager.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO etl_metadata.etl_runs
                    (run_id, pipeline_name, start_time, status, records_extracted, records_transformed, records_loaded)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (run_id, pipeline_name, datetime.now(), 'RUNNING', 0, 0, 0))
                conn.commit()

        logger.info(f"Created ETL run with ID: {run_id}")
        return run_id

    def update_etl_run(self, run_id: str, status: str, records_extracted: int = 0,
                      records_transformed: int = 0, records_loaded: int = 0,
                      error_message: str = None):
        """Update ETL run record"""
        with self.db_manager.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE etl_metadata.etl_runs
                    SET end_time = %s, status = %s, records_extracted = %s,
                        records_transformed = %s, records_loaded = %s, error_message = %s
                    WHERE run_id = %s
                """, (datetime.now(), status, records_extracted, records_transformed,
                     records_loaded, error_message, run_id))
                conn.commit()

        logger.info(f"Updated ETL run {run_id} with status: {status}")

    def load_sale_properties(self, properties: List[Dict[str, Any]], run_id: str) -> int:
        """Load sale properties into database"""
        if not properties:
            logger.info("No sale properties to load")
            return 0

        insert_query = """
            INSERT INTO property_data.properties_for_sale
            (listing_id, address, city, state, zip_code, property_type, bedrooms, bathrooms,
             square_feet, lot_size, year_built, price, price_per_sqft, listing_date,
             status, mls_number, description, latitude, longitude)
            VALUES %s
            ON CONFLICT (listing_id)
            DO UPDATE SET
                address = EXCLUDED.address,
                city = EXCLUDED.city,
                state = EXCLUDED.state,
                zip_code = EXCLUDED.zip_code,
                property_type = EXCLUDED.property_type,
                bedrooms = EXCLUDED.bedrooms,
                bathrooms = EXCLUDED.bathrooms,
                square_feet = EXCLUDED.square_feet,
                lot_size = EXCLUDED.lot_size,
                year_built = EXCLUDED.year_built,
                price = EXCLUDED.price,
                price_per_sqft = EXCLUDED.price_per_sqft,
                listing_date = EXCLUDED.listing_date,
                status = EXCLUDED.status,
                mls_number = EXCLUDED.mls_number,
                description = EXCLUDED.description,
                latitude = EXCLUDED.latitude,
                longitude = EXCLUDED.longitude,
                updated_at = CURRENT_TIMESTAMP
        """

        # Prepare data tuples
        data_tuples = []
        for prop in properties:
            data_tuples.append((
                prop.get('listing_id'),
                prop.get('address'),
                prop.get('city'),
                prop.get('state'),
                prop.get('zip_code'),
                prop.get('property_type'),
                prop.get('bedrooms'),
                prop.get('bathrooms'),
                prop.get('square_feet'),
                prop.get('lot_size'),
                prop.get('year_built'),
                prop.get('price'),
                prop.get('price_per_sqft'),
                prop.get('listing_date'),
                prop.get('status'),
                prop.get('mls_number'),
                prop.get('description'),
                prop.get('latitude'),
                prop.get('longitude')
            ))

        try:
            with self.db_manager.get_connection() as conn:
                with conn.cursor() as cursor:
                    execute_values(cursor, insert_query, data_tuples, page_size=100)
                    rows_affected = cursor.rowcount
                    conn.commit()

            logger.info(f"Successfully loaded {rows_affected} sale properties")
            return rows_affected

        except Exception as e:
            logger.error(f"Failed to load sale properties: {str(e)}")
            raise

    def load_rental_properties(self, properties: List[Dict[str, Any]], run_id: str) -> int:
        """Load rental properties into database"""
        if not properties:
            logger.info("No rental properties to load")
            return 0

        insert_query = """
            INSERT INTO property_data.properties_for_rent
            (listing_id, address, city, state, zip_code, property_type, bedrooms, bathrooms,
             square_feet, rent_price, rent_per_sqft, lease_term, deposit, available_date,
             status, pet_policy, parking, amenities, description, latitude, longitude)
            VALUES %s
            ON CONFLICT (listing_id)
            DO UPDATE SET
                address = EXCLUDED.address,
                city = EXCLUDED.city,
                state = EXCLUDED.state,
                zip_code = EXCLUDED.zip_code,
                property_type = EXCLUDED.property_type,
                bedrooms = EXCLUDED.bedrooms,
                bathrooms = EXCLUDED.bathrooms,
                square_feet = EXCLUDED.square_feet,
                rent_price = EXCLUDED.rent_price,
                rent_per_sqft = EXCLUDED.rent_per_sqft,
                lease_term = EXCLUDED.lease_term,
                deposit = EXCLUDED.deposit,
                available_date = EXCLUDED.available_date,
                status = EXCLUDED.status,
                pet_policy = EXCLUDED.pet_policy,
                parking = EXCLUDED.parking,
                amenities = EXCLUDED.amenities,
                description = EXCLUDED.description,
                latitude = EXCLUDED.latitude,
                longitude = EXCLUDED.longitude,
                updated_at = CURRENT_TIMESTAMP
        """

        # Prepare data tuples
        data_tuples = []
        for prop in properties:
            data_tuples.append((
                prop.get('listing_id'),
                prop.get('address'),
                prop.get('city'),
                prop.get('state'),
                prop.get('zip_code'),
                prop.get('property_type'),
                prop.get('bedrooms'),
                prop.get('bathrooms'),
                prop.get('square_feet'),
                prop.get('rent_price'),
                prop.get('rent_per_sqft'),
                prop.get('lease_term'),
                prop.get('deposit'),
                prop.get('available_date'),
                prop.get('status'),
                prop.get('pet_policy'),
                prop.get('parking'),
                prop.get('amenities'),
                prop.get('description'),
                prop.get('latitude'),
                prop.get('longitude')
            ))

        try:
            with self.db_manager.get_connection() as conn:
                with conn.cursor() as cursor:
                    execute_values(cursor, insert_query, data_tuples, page_size=100)
                    rows_affected = cursor.rowcount
                    conn.commit()

            logger.info(f"Successfully loaded {rows_affected} rental properties")
            return rows_affected

        except Exception as e:
            logger.error(f"Failed to load rental properties: {str(e)}")
            raise

    def update_market_analytics(self, run_id: str) -> int:
        """Calculate and update market analytics"""
        analytics_query = """
            INSERT INTO property_data.market_analytics
            (city, state, analysis_date, avg_sale_price, median_sale_price, avg_rent_price,
             median_rent_price, total_listings, sale_listings, rental_listings)

            WITH sale_stats AS (
                SELECT
                    city, state,
                    AVG(price) as avg_sale_price,
                    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY price) as median_sale_price,
                    COUNT(*) as sale_count
                FROM property_data.properties_for_sale
                WHERE status = 'Active' AND price IS NOT NULL
                GROUP BY city, state
            ),
            rental_stats AS (
                SELECT
                    city, state,
                    AVG(rent_price) as avg_rent_price,
                    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY rent_price) as median_rent_price,
                    COUNT(*) as rental_count
                FROM property_data.properties_for_rent
                WHERE status = 'Active' AND rent_price IS NOT NULL
                GROUP BY city, state
            ),
            combined_stats AS (
                SELECT
                    COALESCE(s.city, r.city) as city,
                    COALESCE(s.state, r.state) as state,
                    COALESCE(s.avg_sale_price, 0) as avg_sale_price,
                    COALESCE(s.median_sale_price, 0) as median_sale_price,
                    COALESCE(r.avg_rent_price, 0) as avg_rent_price,
                    COALESCE(r.median_rent_price, 0) as median_rent_price,
                    COALESCE(s.sale_count, 0) + COALESCE(r.rental_count, 0) as total_listings,
                    COALESCE(s.sale_count, 0) as sale_listings,
                    COALESCE(r.rental_count, 0) as rental_listings
                FROM sale_stats s
                FULL OUTER JOIN rental_stats r ON s.city = r.city AND s.state = r.state
            )

            SELECT
                city, state, CURRENT_DATE as analysis_date,
                avg_sale_price, median_sale_price, avg_rent_price, median_rent_price,
                total_listings, sale_listings, rental_listings
            FROM combined_stats

            ON CONFLICT (city, state, analysis_date)
            DO UPDATE SET
                avg_sale_price = EXCLUDED.avg_sale_price,
                median_sale_price = EXCLUDED.median_sale_price,
                avg_rent_price = EXCLUDED.avg_rent_price,
                median_rent_price = EXCLUDED.median_rent_price,
                total_listings = EXCLUDED.total_listings,
                sale_listings = EXCLUDED.sale_listings,
                rental_listings = EXCLUDED.rental_listings
        """

        try:
            with self.db_manager.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(analytics_query)
                    rows_affected = cursor.rowcount
                    conn.commit()

            logger.info(f"Updated market analytics for {rows_affected} city/state combinations")
            return rows_affected

        except Exception as e:
            logger.error(f"Failed to update market analytics: {str(e)}")
            raise

    def create_data_quality_check(self, run_id: str, table_name: str, check_type: str,
                                 check_result: bool, error_count: int = 0,
                                 warning_count: int = 0, details: Dict[str, Any] = None):
        """Create data quality check record"""
        # Convert details dict to JSON string for PostgreSQL JSONB
        details_json = json.dumps(details) if details else None
        
        with self.db_manager.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO etl_metadata.data_quality_checks
                    (run_id, table_name, check_type, check_result, error_count, warning_count, details)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (run_id, table_name, check_type, check_result, error_count, warning_count, details_json))
                conn.commit()

        logger.info(f"Created data quality check: {check_type} for {table_name}")

    def get_load_statistics(self) -> Dict[str, Any]:
        """Get loading statistics from the database"""
        with self.db_manager.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        'sale_properties' as table_name,
                        COUNT(*) as total_records,
                        COUNT(CASE WHEN created_at >= CURRENT_DATE THEN 1 END) as today_records
                    FROM property_data.properties_for_sale
                    UNION ALL
                    SELECT
                        'rental_properties' as table_name,
                        COUNT(*) as total_records,
                        COUNT(CASE WHEN created_at >= CURRENT_DATE THEN 1 END) as today_records
                    FROM property_data.properties_for_rent
                """)

                results = cursor.fetchall()

        statistics = {}
        for row in results:
            statistics[row['table_name']] = {
                'total_records': row['total_records'],
                'today_records': row['today_records']
            }

        return statistics