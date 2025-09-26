"""
Main ETL Pipeline orchestrator for Zipco Real Estate
"""
import logging
import traceback
from typing import Dict, List, Any, Tuple
from datetime import datetime

from src.etl.extractor import RentCastExtractor
from src.etl.transformer import PropertyTransformer
from src.etl.loader import DatabaseLoader
from src.utils.logger import ETLLogger
from src.utils.validators import DataValidator, DataQualityReporter
from src.config.settings import settings

class PropertyETLPipeline:
    """Main ETL pipeline for property data"""

    def __init__(self):
        self.extractor = RentCastExtractor()
        self.transformer = PropertyTransformer()
        self.loader = DatabaseLoader()
        self.logger = ETLLogger(__name__)
        self.validator = DataValidator()

    def run_pipeline(self) -> Dict[str, Any]:
        """Execute the complete ETL pipeline"""
        run_id = None
        pipeline_stats = {
            'start_time': datetime.now(),
            'end_time': None,
            'status': 'FAILED',
            'records_extracted': 0,
            'records_transformed': 0,
            'records_loaded': 0,
            'errors': [],
            'warnings': [],
            'data_quality': {}
        }

        try:
            # Start ETL run tracking
            run_id = self.loader.create_etl_run('property_data_pipeline')
            self.logger.start_operation('complete_pipeline')

            # Step 1: Extract data
            self.logger.start_operation('extraction')
            sale_listings, rental_listings = self.extractor.extract_all_listings()
            pipeline_stats['records_extracted'] = len(sale_listings) + len(rental_listings)
            self.logger.end_operation('extraction', success=True)

            # Step 2: Transform data
            self.logger.start_operation('transformation')
            transformed_sales, sales_quality = self._transform_and_validate(sale_listings, 'sale')
            transformed_rentals, rentals_quality = self._transform_and_validate(rental_listings, 'rental')

            pipeline_stats['records_transformed'] = len(transformed_sales) + len(transformed_rentals)
            pipeline_stats['data_quality'] = {
                'sales': sales_quality.get_summary(),
                'rentals': rentals_quality.get_summary()
            }
            self.logger.end_operation('transformation', success=True)

            # Step 3: Load data
            self.logger.start_operation('loading')
            sales_loaded = self.loader.load_sale_properties(transformed_sales, run_id)
            rentals_loaded = self.loader.load_rental_properties(transformed_rentals, run_id)
            pipeline_stats['records_loaded'] = sales_loaded + rentals_loaded

            # Update market analytics
            self.loader.update_market_analytics(run_id)
            self.logger.end_operation('loading', success=True)

            # Create data quality checks
            self._create_quality_checks(run_id, sales_quality, rentals_quality)

            # Update pipeline status
            pipeline_stats['status'] = 'SUCCESS'
            pipeline_stats['end_time'] = datetime.now()

            self.loader.update_etl_run(
                run_id, 'SUCCESS',
                pipeline_stats['records_extracted'],
                pipeline_stats['records_transformed'],
                pipeline_stats['records_loaded']
            )

            self.logger.end_operation('complete_pipeline', success=True)
            self._log_pipeline_summary(pipeline_stats)

            return pipeline_stats

        except Exception as e:
            error_msg = f"Pipeline failed: {str(e)}"
            self.logger.log_error_with_context(e, {'run_id': run_id})

            pipeline_stats['status'] = 'FAILED'
            pipeline_stats['end_time'] = datetime.now()
            pipeline_stats['errors'].append(error_msg)

            if run_id:
                self.loader.update_etl_run(run_id, 'FAILED', error_message=error_msg)

            self.logger.end_operation('complete_pipeline', success=False)
            raise

    def _transform_and_validate(self, listings: List[Dict[str, Any]],
                               listing_type: str) -> Tuple[List[Dict[str, Any]], DataQualityReporter]:
        """Transform listings and perform data quality validation"""
        quality_reporter = DataQualityReporter()
        transformed_listings = []

        for listing in listings:
            # Transform the listing
            if listing_type == 'sale':
                transformed = self.transformer.transform_sale_listing(listing)
            else:
                transformed = self.transformer.transform_rental_listing(listing)

            if transformed:
                # Validate the transformed data
                if listing_type == 'sale':
                    is_valid, errors, warnings = self.validator.validate_sale_property(transformed)
                else:
                    is_valid, errors, warnings = self.validator.validate_rental_property(transformed)

                quality_reporter.add_validation_result(is_valid, errors, warnings)

                # Only include valid records in the final dataset
                if is_valid:
                    transformed_listings.append(transformed)
                else:
                    self.logger.log_data_quality_issue(
                        f"{listing_type}_properties",
                        "validation_failed",
                        1,
                        f"Errors: {', '.join(errors)}"
                    )

        self.logger.log_transformation_stats(
            len(listings),
            len(transformed_listings),
            0  # Duration will be calculated by the timing decorator
        )

        return transformed_listings, quality_reporter

    def _create_quality_checks(self, run_id: str, sales_quality: DataQualityReporter,
                              rentals_quality: DataQualityReporter):
        """Create data quality check records"""
        # Sales quality check
        sales_summary = sales_quality.get_summary()
        self.loader.create_data_quality_check(
            run_id, 'properties_for_sale', 'validation',
            sales_summary['quality_score'] >= 90,
            sales_summary['error_records'],
            sales_summary['warning_records'],
            sales_summary
        )

        # Rentals quality check
        rentals_summary = rentals_quality.get_summary()
        self.loader.create_data_quality_check(
            run_id, 'properties_for_rent', 'validation',
            rentals_summary['quality_score'] >= 90,
            rentals_summary['error_records'],
            rentals_summary['warning_records'],
            rentals_summary
        )

    def _log_pipeline_summary(self, stats: Dict[str, Any]):
        """Log comprehensive pipeline summary"""
        duration = (stats['end_time'] - stats['start_time']).total_seconds()

        self.logger.logger.info("=" * 80)
        self.logger.logger.info("ETL PIPELINE SUMMARY")
        self.logger.logger.info("=" * 80)
        self.logger.logger.info(f"Status: {stats['status']}")
        self.logger.logger.info(f"Duration: {duration:.2f} seconds")
        self.logger.logger.info(f"Records Extracted: {stats['records_extracted']}")
        self.logger.logger.info(f"Records Transformed: {stats['records_transformed']}")
        self.logger.logger.info(f"Records Loaded: {stats['records_loaded']}")

        # Data quality summary
        sales_quality = stats['data_quality'].get('sales', {})
        rentals_quality = stats['data_quality'].get('rentals', {})

        self.logger.logger.info(f"Sales Data Quality Score: {sales_quality.get('quality_score', 0):.1f}%")
        self.logger.logger.info(f"Rentals Data Quality Score: {rentals_quality.get('quality_score', 0):.1f}%")

        if stats['errors']:
            self.logger.logger.error(f"Errors: {len(stats['errors'])}")
            for error in stats['errors']:
                self.logger.logger.error(f"  - {error}")

        self.logger.logger.info("=" * 80)

    def run_data_quality_report(self) -> Dict[str, Any]:
        """Generate comprehensive data quality report"""
        try:
            stats = self.loader.get_load_statistics()

            quality_report = {
                'generated_at': datetime.now(),
                'database_statistics': stats,
                'recommendations': self._generate_recommendations(stats)
            }

            self.logger.logger.info("Data Quality Report Generated")
            return quality_report

        except Exception as e:
            self.logger.log_error_with_context(e, {'operation': 'quality_report'})
            raise

    def _generate_recommendations(self, stats: Dict[str, Any]) -> List[str]:
        """Generate data quality improvement recommendations"""
        recommendations = []

        # Check for low record counts
        for table_name, table_stats in stats.items():
            if table_stats['total_records'] < 100:
                recommendations.append(
                    f"Low record count in {table_name}: Consider expanding data sources"
                )

        # Add general recommendations
        recommendations.extend([
            "Implement automated data validation rules",
            "Set up alerts for data quality threshold breaches",
            "Regular monitoring of coordinate accuracy",
            "Validate price ranges against market benchmarks"
        ])

        return recommendations

    def test_api_connection(self) -> bool:
        """Test API connectivity and authentication"""
        try:
            status = self.extractor.get_api_status()
            self.logger.logger.info(f"API Status: {status}")
            return status.get('api_accessible', False)
        except Exception as e:
            self.logger.log_error_with_context(e, {'operation': 'api_test'})
            return False

    def test_database_connection(self) -> bool:
        """Test database connectivity"""
        try:
            return self.loader.db_manager.test_connection()
        except Exception as e:
            self.logger.log_error_with_context(e, {'operation': 'db_test'})
            return False