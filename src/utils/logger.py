"""
Logging configuration for Zipco Real Estate ETL Pipeline
"""
import os
import logging
import logging.handlers
from datetime import datetime
from typing import Optional

def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    log_format: Optional[str] = None
) -> logging.Logger:
    """
    Set up logging configuration for the ETL pipeline

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (optional)
        log_format: Custom log format (optional)

    Returns:
        Configured logger instance
    """

    # Create logs directory if it doesn't exist
    if log_file:
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)

    # Default log format
    if not log_format:
        log_format = (
            '%(asctime)s - %(name)s - %(levelname)s - '
            '[%(filename)s:%(lineno)d] - %(message)s'
        )

    # Create formatter
    formatter = logging.Formatter(log_format, datefmt='%Y-%m-%d %H:%M:%S')

    # Get root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))

    # Clear existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level.upper()))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler (if log_file is specified)
    if log_file:
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10*1024*1024,  # 10 MB
            backupCount=5
        )
        file_handler.setLevel(getattr(logging, log_level.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger

def get_logger(name: str) -> logging.Logger:
    """Get a logger with the specified name"""
    return logging.getLogger(name)

class ETLLogger:
    """Enhanced logger for ETL operations with performance tracking"""

    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.start_times = {}

    def start_operation(self, operation_name: str):
        """Start timing an operation"""
        self.start_times[operation_name] = datetime.now()
        self.logger.info(f"Starting operation: {operation_name}")

    def end_operation(self, operation_name: str, success: bool = True):
        """End timing an operation and log duration"""
        if operation_name in self.start_times:
            duration = datetime.now() - self.start_times[operation_name]
            status = "SUCCESS" if success else "FAILED"
            self.logger.info(
                f"Operation {operation_name} {status} - Duration: {duration.total_seconds():.2f}s"
            )
            del self.start_times[operation_name]
        else:
            self.logger.warning(f"No start time found for operation: {operation_name}")

    def log_extraction_stats(self, source: str, records_count: int, duration: float):
        """Log extraction statistics"""
        self.logger.info(
            f"Extraction from {source}: {records_count} records in {duration:.2f}s "
            f"({records_count/duration:.1f} records/sec)"
        )

    def log_transformation_stats(self, input_count: int, output_count: int, duration: float):
        """Log transformation statistics"""
        success_rate = (output_count / input_count * 100) if input_count > 0 else 0
        self.logger.info(
            f"Transformation: {input_count} → {output_count} records "
            f"({success_rate:.1f}% success) in {duration:.2f}s"
        )

    def log_loading_stats(self, table_name: str, records_count: int, duration: float):
        """Log loading statistics"""
        self.logger.info(
            f"Loading to {table_name}: {records_count} records in {duration:.2f}s "
            f"({records_count/duration:.1f} records/sec)"
        )

    def log_error_with_context(self, error: Exception, context: dict = None):
        """Log error with additional context"""
        error_msg = f"Error: {str(error)}"
        if context:
            context_str = ", ".join([f"{k}={v}" for k, v in context.items()])
            error_msg += f" | Context: {context_str}"
        self.logger.error(error_msg, exc_info=True)

    def log_data_quality_issue(self, table_name: str, issue_type: str, count: int, details: str = ""):
        """Log data quality issues"""
        self.logger.warning(
            f"Data Quality Issue in {table_name}: {issue_type} "
            f"({count} records affected) {details}"
        )