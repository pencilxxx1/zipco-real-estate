"""
Automated scheduling module for ETL pipeline
"""
import schedule
import time
import logging
import threading
from datetime import datetime, timedelta
from typing import Callable, Dict, Any
import sys
from pathlib import Path

# Add src directory to Python path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.etl.pipeline import PropertyETLPipeline
from src.utils.logger import setup_logging, ETLLogger
from src.config.settings import settings

class ETLScheduler:
    """Manages scheduled execution of ETL pipeline"""

    def __init__(self):
        self.pipeline = PropertyETLPipeline()
        self.logger = ETLLogger(__name__)
        self.is_running = False
        self.last_run_status = None
        self.last_run_time = None
        self.scheduler_thread = None

    def run_pipeline_job(self):
        """Wrapper function for scheduled pipeline execution"""
        try:
            self.logger.logger.info("Starting scheduled ETL pipeline execution")
            self.last_run_time = datetime.now()

            results = self.pipeline.run_pipeline()
            self.last_run_status = results['status']

            if results['status'] == 'SUCCESS':
                self.logger.logger.info(
                    f"Scheduled pipeline completed successfully. "
                    f"Processed {results['records_loaded']} records."
                )
            else:
                self.logger.logger.error("Scheduled pipeline execution failed")

        except Exception as e:
            self.last_run_status = 'FAILED'
            self.logger.log_error_with_context(e, {'job_type': 'scheduled_run'})

    def run_quality_report_job(self):
        """Wrapper function for scheduled quality report generation"""
        try:
            self.logger.logger.info("Starting scheduled data quality report generation")
            report = self.pipeline.run_data_quality_report()
            self.logger.logger.info("Scheduled quality report generated successfully")

        except Exception as e:
            self.logger.log_error_with_context(e, {'job_type': 'quality_report'})

    def setup_schedules(self):
        """Setup scheduled jobs"""
        # Daily ETL pipeline at 6:00 AM
        schedule.every().day.at("06:00").do(self.run_pipeline_job)

        # Weekly quality report on Mondays at 8:00 AM
        schedule.every().monday.at("08:00").do(self.run_quality_report_job)

        # Optional: More frequent updates during business hours
        # schedule.every(4).hours.do(self.run_pipeline_job)

        self.logger.logger.info("ETL schedules configured:")
        self.logger.logger.info("  - Daily pipeline execution at 6:00 AM")
        self.logger.logger.info("  - Weekly quality report on Mondays at 8:00 AM")

    def start_scheduler(self):
        """Start the scheduler in a separate thread"""
        if self.is_running:
            self.logger.logger.warning("Scheduler is already running")
            return

        self.setup_schedules()
        self.is_running = True

        def scheduler_worker():
            self.logger.logger.info("ETL Scheduler started")
            while self.is_running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            self.logger.logger.info("ETL Scheduler stopped")

        self.scheduler_thread = threading.Thread(target=scheduler_worker, daemon=True)
        self.scheduler_thread.start()

    def stop_scheduler(self):
        """Stop the scheduler"""
        self.is_running = False
        if self.scheduler_thread and self.scheduler_thread.is_alive():
            self.scheduler_thread.join(timeout=5)
        self.logger.logger.info("Scheduler stop requested")

    def get_status(self) -> Dict[str, Any]:
        """Get scheduler status information"""
        next_runs = []
        for job in schedule.jobs:
            next_runs.append({
                'job': str(job.job_func),
                'next_run': job.next_run.isoformat() if job.next_run else None
            })

        return {
            'is_running': self.is_running,
            'last_run_time': self.last_run_time.isoformat() if self.last_run_time else None,
            'last_run_status': self.last_run_status,
            'scheduled_jobs': len(schedule.jobs),
            'next_runs': next_runs
        }

    def run_manual_job(self, job_type: str = 'pipeline'):
        """Manually trigger a job"""
        if job_type == 'pipeline':
            self.logger.logger.info("Manual pipeline execution requested")
            self.run_pipeline_job()
        elif job_type == 'quality_report':
            self.logger.logger.info("Manual quality report generation requested")
            self.run_quality_report_job()
        else:
            raise ValueError(f"Unknown job type: {job_type}")

class SchedulerDaemon:
    """Daemon service for running the ETL scheduler"""

    def __init__(self):
        self.scheduler = ETLScheduler()
        self.running = False

    def start(self):
        """Start the scheduler daemon"""
        try:
            setup_logging(
                log_level=settings.LOG_LEVEL,
                log_file=settings.LOG_FILE
            )

            print("Starting Zipco Real Estate ETL Scheduler...")
            self.scheduler.start_scheduler()
            self.running = True

            print("Scheduler started successfully!")
            print("Press Ctrl+C to stop")

            # Keep the main thread alive
            while self.running:
                time.sleep(1)

        except KeyboardInterrupt:
            print("\nShutdown requested...")
            self.stop()
        except Exception as e:
            print(f"Scheduler daemon failed: {str(e)}")
            logging.error(f"Scheduler daemon error: {str(e)}")

    def stop(self):
        """Stop the scheduler daemon"""
        self.running = False
        self.scheduler.stop_scheduler()
        print("Scheduler stopped")

def main():
    """Main function for scheduler daemon"""
    import argparse

    parser = argparse.ArgumentParser(description='Zipco Real Estate ETL Scheduler')
    parser.add_argument('command', choices=['start', 'status', 'run'],
                       help='Scheduler command')
    parser.add_argument('--job-type', choices=['pipeline', 'quality_report'],
                       default='pipeline', help='Job type for manual run')

    args = parser.parse_args()

    if args.command == 'start':
        daemon = SchedulerDaemon()
        daemon.start()

    elif args.command == 'status':
        scheduler = ETLScheduler()
        status = scheduler.get_status()
        print("Scheduler Status:")
        print(f"  Running: {status['is_running']}")
        print(f"  Last Run: {status['last_run_time']}")
        print(f"  Last Status: {status['last_run_status']}")
        print(f"  Scheduled Jobs: {status['scheduled_jobs']}")

    elif args.command == 'run':
        setup_logging(log_level=settings.LOG_LEVEL, log_file=settings.LOG_FILE)
        scheduler = ETLScheduler()
        scheduler.run_manual_job(args.job_type)

if __name__ == "__main__":
    main()