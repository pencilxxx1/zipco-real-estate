"""
Power BI connection helper and data export utilities
"""
import os
import pandas as pd
import psycopg2
from sqlalchemy import create_engine
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.database.connection import db_manager
from src.config.settings import settings

class PowerBIDataExporter:
    """Exports data from PostgreSQL for Power BI consumption"""

    def __init__(self):
        self.db_manager = db_manager
        self.export_path = Path(__file__).parent / 'exports'
        self.export_path.mkdir(exist_ok=True)

    def export_sales_data(self, output_format: str = 'csv') -> str:
        """Export sales data for Power BI"""
        query = """
            SELECT
                listing_id,
                address,
                city,
                state,
                zip_code,
                property_type,
                bedrooms,
                bathrooms,
                square_feet,
                lot_size,
                year_built,
                price,
                price_per_sqft,
                listing_date,
                status,
                latitude,
                longitude,
                created_at,
                updated_at
            FROM property_data.properties_for_sale
            WHERE status = 'Active'
            ORDER BY created_at DESC
        """

        with self.db_manager.get_connection() as conn:
            df = pd.read_sql_query(query, conn)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"sales_properties_{timestamp}.{output_format}"
        filepath = self.export_path / filename

        if output_format.lower() == 'csv':
            df.to_csv(filepath, index=False)
        elif output_format.lower() == 'excel':
            df.to_excel(filepath, index=False)
        elif output_format.lower() == 'json':
            df.to_json(filepath, orient='records', date_format='iso')

        print(f"Sales data exported to: {filepath}")
        return str(filepath)

    def export_rental_data(self, output_format: str = 'csv') -> str:
        """Export rental data for Power BI"""
        query = """
            SELECT
                listing_id,
                address,
                city,
                state,
                zip_code,
                property_type,
                bedrooms,
                bathrooms,
                square_feet,
                rent_price,
                rent_per_sqft,
                lease_term,
                deposit,
                available_date,
                status,
                pet_policy,
                parking,
                amenities,
                latitude,
                longitude,
                created_at,
                updated_at
            FROM property_data.properties_for_rent
            WHERE status = 'Active'
            ORDER BY created_at DESC
        """

        with self.db_manager.get_connection() as conn:
            df = pd.read_sql_query(query, conn)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"rental_properties_{timestamp}.{output_format}"
        filepath = self.export_path / filename

        if output_format.lower() == 'csv':
            df.to_csv(filepath, index=False)
        elif output_format.lower() == 'excel':
            df.to_excel(filepath, index=False)
        elif output_format.lower() == 'json':
            df.to_json(filepath, orient='records', date_format='iso')

        print(f"Rental data exported to: {filepath}")
        return str(filepath)

    def export_market_analytics(self, output_format: str = 'csv') -> str:
        """Export market analytics data for Power BI"""
        query = """
            SELECT
                city,
                state,
                analysis_date,
                avg_sale_price,
                median_sale_price,
                avg_rent_price,
                median_rent_price,
                total_listings,
                sale_listings,
                rental_listings,
                created_at
            FROM property_data.market_analytics
            ORDER BY analysis_date DESC, city, state
        """

        with self.db_manager.get_connection() as conn:
            df = pd.read_sql_query(query, conn)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"market_analytics_{timestamp}.{output_format}"
        filepath = self.export_path / filename

        if output_format.lower() == 'csv':
            df.to_csv(filepath, index=False)
        elif output_format.lower() == 'excel':
            df.to_excel(filepath, index=False)
        elif output_format.lower() == 'json':
            df.to_json(filepath, orient='records', date_format='iso')

        print(f"Market analytics exported to: {filepath}")
        return str(filepath)

    def export_all_data(self, output_format: str = 'csv') -> Dict[str, str]:
        """Export all data tables for Power BI"""
        exports = {}

        try:
            exports['sales'] = self.export_sales_data(output_format)
            exports['rentals'] = self.export_rental_data(output_format)
            exports['analytics'] = self.export_market_analytics(output_format)

            print(f"All data exported successfully in {output_format} format")
            return exports

        except Exception as e:
            print(f"Error during data export: {str(e)}")
            raise

    def create_powerbi_connection_file(self) -> str:
        """Create Power BI connection file (.pbids)"""
        connection_data = {
            "version": "0.1",
            "connections": [
                {
                    "details": {
                        "protocol": "postgresql",
                        "address": {
                            "server": settings.DB_HOST,
                            "port": int(settings.DB_PORT),
                            "database": settings.DB_NAME
                        },
                        "authentication": {
                            "usernamepassword": {
                                "username": settings.DB_USER
                            }
                        },
                        "query": "SELECT * FROM property_data.properties_for_sale LIMIT 1000"
                    },
                    "mode": "Import"
                }
            ]
        }

        # Create .pbids file
        pbids_file = self.export_path / "zipco_real_estate.pbids"
        with open(pbids_file, 'w') as f:
            json.dump(connection_data, f, indent=2)

        print(f"Power BI connection file created: {pbids_file}")
        return str(pbids_file)

    def generate_sample_dashboard_queries(self) -> Dict[str, str]:
        """Generate sample SQL queries for Power BI dashboard creation"""
        queries = {
            "property_summary": """
                SELECT
                    city,
                    state,
                    COUNT(*) as total_properties,
                    AVG(price) as avg_price,
                    MIN(price) as min_price,
                    MAX(price) as max_price
                FROM property_data.properties_for_sale
                WHERE status = 'Active'
                GROUP BY city, state
                ORDER BY total_properties DESC
            """,

            "price_trends": """
                SELECT
                    DATE_TRUNC('month', created_at) as month,
                    city,
                    state,
                    AVG(price) as avg_monthly_price,
                    COUNT(*) as listings_count
                FROM property_data.properties_for_sale
                WHERE status = 'Active'
                    AND created_at >= CURRENT_DATE - INTERVAL '12 months'
                GROUP BY DATE_TRUNC('month', created_at), city, state
                ORDER BY month DESC
            """,

            "property_type_distribution": """
                SELECT
                    property_type,
                    city,
                    COUNT(*) as count,
                    AVG(price) as avg_price,
                    AVG(square_feet) as avg_sqft
                FROM property_data.properties_for_sale
                WHERE status = 'Active'
                    AND property_type IS NOT NULL
                GROUP BY property_type, city
                ORDER BY count DESC
            """,

            "rental_vs_sale_comparison": """
                SELECT
                    s.city,
                    s.state,
                    s.sale_count,
                    s.avg_sale_price,
                    r.rental_count,
                    r.avg_rent_price,
                    CASE
                        WHEN r.avg_rent_price > 0
                        THEN (s.avg_sale_price / r.avg_rent_price / 12)
                        ELSE NULL
                    END as price_to_rent_ratio
                FROM (
                    SELECT
                        city, state,
                        COUNT(*) as sale_count,
                        AVG(price) as avg_sale_price
                    FROM property_data.properties_for_sale
                    WHERE status = 'Active'
                    GROUP BY city, state
                ) s
                FULL JOIN (
                    SELECT
                        city, state,
                        COUNT(*) as rental_count,
                        AVG(rent_price) as avg_rent_price
                    FROM property_data.properties_for_rent
                    WHERE status = 'Active'
                    GROUP BY city, state
                ) r ON s.city = r.city AND s.state = r.state
            """,

            "geographic_distribution": """
                SELECT
                    city,
                    state,
                    latitude,
                    longitude,
                    price,
                    property_type,
                    square_feet,
                    'Sale' as listing_type
                FROM property_data.properties_for_sale
                WHERE status = 'Active'
                    AND latitude IS NOT NULL
                    AND longitude IS NOT NULL

                UNION ALL

                SELECT
                    city,
                    state,
                    latitude,
                    longitude,
                    rent_price as price,
                    property_type,
                    square_feet,
                    'Rental' as listing_type
                FROM property_data.properties_for_rent
                WHERE status = 'Active'
                    AND latitude IS NOT NULL
                    AND longitude IS NOT NULL
            """
        }

        # Save queries to file
        queries_file = self.export_path / "powerbi_sample_queries.sql"
        with open(queries_file, 'w') as f:
            for name, query in queries.items():
                f.write(f"-- {name.replace('_', ' ').title()}\n")
                f.write(query.strip())
                f.write("\n\n" + "="*80 + "\n\n")

        print(f"Sample Power BI queries saved to: {queries_file}")
        return queries

def main():
    """Main function for Power BI data export utility"""
    import argparse

    parser = argparse.ArgumentParser(description='Zipco Real Estate Power BI Data Exporter')
    parser.add_argument('--export-type', choices=['sales', 'rentals', 'analytics', 'all'],
                       default='all', help='Type of data to export')
    parser.add_argument('--format', choices=['csv', 'excel', 'json'],
                       default='csv', help='Export format')
    parser.add_argument('--create-connection', action='store_true',
                       help='Create Power BI connection file')
    parser.add_argument('--sample-queries', action='store_true',
                       help='Generate sample dashboard queries')

    args = parser.parse_args()

    exporter = PowerBIDataExporter()

    try:
        if args.create_connection:
            exporter.create_powerbi_connection_file()

        if args.sample_queries:
            exporter.generate_sample_dashboard_queries()

        if args.export_type == 'sales':
            exporter.export_sales_data(args.format)
        elif args.export_type == 'rentals':
            exporter.export_rental_data(args.format)
        elif args.export_type == 'analytics':
            exporter.export_market_analytics(args.format)
        elif args.export_type == 'all':
            exporter.export_all_data(args.format)

        print("Power BI export completed successfully!")

    except Exception as e:
        print(f"Export failed: {str(e)}")
        return 1

    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())