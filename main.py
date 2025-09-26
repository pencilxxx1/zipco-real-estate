"""
Main entry point for Zipco Real Estate ETL Pipeline
"""
import sys
import argparse
from pathlib import Path

# Add src directory to Python path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.etl.pipeline import PropertyETLPipeline
from src.utils.logger import setup_logging
from src.config.settings import settings

def main():
    """Main function to run the ETL pipeline"""
    parser = argparse.ArgumentParser(description='Zipco Real Estate ETL Pipeline')
    parser.add_argument('--mode', choices=['run', 'test', 'quality-report'],
                       default='run', help='Operation mode')
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default=settings.LOG_LEVEL, help='Logging level')

    args = parser.parse_args()

    # Setup logging
    setup_logging(
        log_level=args.log_level,
        log_file=settings.LOG_FILE
    )

    # Initialize pipeline
    pipeline = PropertyETLPipeline()

    try:
        if args.mode == 'test':
            print("Testing system connections...")
            api_status = pipeline.test_api_connection()
            db_status = pipeline.test_database_connection()

            print(f"API Connection: {'Connected' if api_status else 'Failed'}")
            print(f"Database Connection: {'Connected' if db_status else 'Failed'}")

            if api_status and db_status:
                print("All systems ready")
                return 0
            else:
                print("System check failed")
                return 1

        elif args.mode == 'quality-report':
            print("Generating data quality report...")
            report = pipeline.run_data_quality_report()
            print("Data Quality Report generated successfully")
            return 0

        else:  # run mode
            print("Starting ETL Pipeline...")
            results = pipeline.run_pipeline()

            print(f"Pipeline completed with status: {results['status']}")
            print(f"Records processed: {results['records_loaded']}")
            return 0 if results['status'] == 'SUCCESS' else 1

    except Exception as e:
        print(f"Pipeline failed: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())