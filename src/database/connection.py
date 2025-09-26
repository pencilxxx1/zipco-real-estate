"""
Database connection module for Zipco Real Estate ETL Pipeline
"""
import os
import logging
from typing import Optional
from contextlib import contextmanager
import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections and operations"""

    def __init__(self):
        self.host = os.getenv('DB_HOST', 'localhost')
        self.port = os.getenv('DB_PORT', '5432')
        self.database = os.getenv('DB_NAME', 'zipco_real_estate_db')
        self.username = os.getenv('DB_USER', 'postgres')
        self.password = os.getenv('DB_PASSWORD', '')
        self.engine: Optional[Engine] = None
        self.SessionLocal: Optional[sessionmaker] = None

    def get_connection_string(self, include_db: bool = True) -> str:
        """Generate PostgreSQL connection string"""
        if include_db:
            return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"
        else:
            return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/postgres"

    def create_engine(self, include_db: bool = True) -> Engine:
        """Create SQLAlchemy engine"""
        connection_string = self.get_connection_string(include_db)
        engine = create_engine(
            connection_string,
            pool_size=10,
            max_overflow=20,
            pool_recycle=3600,
            echo=False
        )
        return engine

    def initialize(self):
        """Initialize database connection and session maker"""
        try:
            self.engine = self.create_engine()
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            logger.info("Database connection initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database connection: {str(e)}")
            raise

    @contextmanager
    def get_connection(self):
        """Get raw psycopg2 connection with context manager"""
        conn = None
        try:
            conn = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.username,
                password=self.password,
                cursor_factory=RealDictCursor
            )
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Database connection error: {str(e)}")
            raise
        finally:
            if conn:
                conn.close()

    @contextmanager
    def get_session(self) -> Session:
        """Get SQLAlchemy session with context manager"""
        if not self.SessionLocal:
            self.initialize()

        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database session error: {str(e)}")
            raise
        finally:
            session.close()

    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    result = cursor.fetchone()
                    logger.info("Database connection test successful")
                    return True
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            return False

    def create_database_if_not_exists(self):
        """Create database if it doesn't exist"""
        try:
            engine = self.create_engine(include_db=False)
            with engine.connect() as conn:
                # Check if database exists
                result = conn.execute(
                    "SELECT 1 FROM pg_database WHERE datname = %s",
                    (self.database,)
                )
                if not result.fetchone():
                    # Create database
                    conn.execute(f"CREATE DATABASE {self.database}")
                    logger.info(f"Database '{self.database}' created successfully")
                else:
                    logger.info(f"Database '{self.database}' already exists")
        except Exception as e:
            logger.error(f"Failed to create database: {str(e)}")
            raise

# Global database manager instance
db_manager = DatabaseManager()