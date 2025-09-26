# Zipco Real Estate ETL Pipeline

![Python](https://img.shields.io/badge/Python-3.12+-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)

A comprehensive, production-ready ETL (Extract, Transform, Load) pipeline for real estate property data, designed specifically for Zipco Real Estate Agency. This system automatically extracts property listings from the RentCast API, processes and validates the data, and loads it into a PostgreSQL database for analysis and visualization.

## Architecture Overview

The ETL pipeline follows a modular, scalable architecture:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   RentCast API  │────│  ETL Pipeline   │────│   PostgreSQL    │
│                 │    │                 │    │    Database     │
│ • Austin, TX    │    │ • Extract       │    │                 │
│ • Miami, FL     │    │ • Transform     │    │ • Property Data │
│ • Seattle, WA   │    │ • Load          │    │ • Analytics     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                │
                        ┌─────────────────┐
                        │    Power BI     │
                        │   Dashboard     │
                        └─────────────────┘
```

## Features

### Core ETL Capabilities
- **Automated Data Extraction**: Retrieves property data from RentCast API for multiple cities
- **Intelligent Data Transformation**: Cleans, validates, and standardizes property information
- **Efficient Data Loading**: Bulk inserts with conflict resolution (upserts)
- **Market Analytics**: Automatically calculates market trends and statistics

### Data Quality & Monitoring
- **Comprehensive Validation**: Field validation, data type checking, and business rule enforcement
- **Quality Scoring**: Automated data quality assessments with detailed reporting
- **Error Handling**: Robust error handling with retry logic and detailed logging
- **Performance Monitoring**: ETL run tracking with performance metrics

### Visualization & Reporting
- **Power BI Integration**: Pre-configured dashboards and connection files
- **Data Export**: Multiple format exports (CSV, Excel, JSON)
- **Custom Analytics**: Market trend analysis and comparative reports

## Data Coverage

### Target Markets
- **Austin, Texas** - High-growth tech hub market
- **Miami, Florida** - International luxury market
- **Seattle, Washington** - Pacific Northwest market

### Data Types
- **Sale Properties**: Pricing, specifications, market details
- **Rental Properties**: Rent prices, lease terms, amenities
- **Market Analytics**: Trends, averages, inventory levels

## Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Language** | Python 3.12+ | Core development platform |
| **Database** | PostgreSQL 15+ | Data storage and analytics |
| **API Client** | Requests + Retry | Reliable API communication |
| **Data Processing** | Pandas + SQLAlchemy | Data manipulation and ORM |
| **Visualization** | Power BI | Business intelligence dashboard |

## Project Structure

```
zipco-real-estate/
├── src/                           # Source code
│   ├── etl/                      # ETL modules
│   │   ├── extractor.py          # Data extraction from APIs
│   │   ├── transformer.py        # Data transformation logic
│   │   ├── loader.py             # Database loading functions
│   │   └── pipeline.py           # Main pipeline orchestrator
│   ├── database/                 # Database management
│   │   ├── __init__.py          # Package initializer
│   │   └── connection.py         # Connection handling
│   ├── config/                   # Configuration management
│   │   └── settings.py           # Environment settings
│   └── utils/                    # Utility functions
│       ├── logger.py             # Logging configuration
│       └── validators.py         # Data validation
├── sql/                          # Database scripts
│   ├── create_database.sql       # Database creation
│   └── create_tables.sql         # Schema definition
├── powerbi/                      # Power BI integration
│   ├── database_connection.py    # Data export utilities
│   └── README.md                 # BI integration guide
├── logs/                         # Application logs (created at runtime)
├── main.py                       # Main entry point
├── requirements.txt              # Python dependencies
├── .env                          # Environment variables
└── README.md                     # This file
```

## Quick Start

### Prerequisites
- Python 3.12 or higher
- PostgreSQL 15 or higher
- RentCast API key (provided in configuration)
- Power BI Desktop (optional, for visualization)

### Installation

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up database**
   - Create database in pgAdmin: `zipco_real_estate_db`
   - Run the SQL scripts from `sql/create_tables.sql` in pgAdmin Query Tool

3. **Test the system**
   ```bash
   python main.py --mode test
   ```

4. **Run the ETL pipeline**
   ```bash
   python main.py --mode run
   ```

## Usage

### Command Line Interface

```bash
# Run the complete ETL pipeline
python main.py --mode run

# Test system connections
python main.py --mode test

# Generate data quality report
python main.py --mode quality-report

# Set logging level
python main.py --mode run --log-level DEBUG
```

### Power BI Integration

```bash
# Export all data for Power BI
python powerbi/database_connection.py --export-type all --format csv

# Create Power BI connection file
python powerbi/database_connection.py --create-connection

# Generate sample dashboard queries
python powerbi/database_connection.py --sample-queries
```

## Data Pipeline Flow

### 1. Extraction Phase
- Connects to RentCast API with authentication
- Retrieves sale and rental listings for target cities
- Implements rate limiting and retry logic
- Handles API errors gracefully

### 2. Transformation Phase
- **Data Cleaning**: Removes duplicates, handles missing values
- **Validation**: Ensures data quality and business rules
- **Standardization**: Normalizes formats and data types
- **Enrichment**: Calculates derived metrics (price per sqft, etc.)

### 3. Loading Phase
- **Batch Processing**: Efficient bulk data operations
- **Conflict Resolution**: Handles duplicate listings with upserts
- **Performance Optimization**: Indexed tables and query optimization
- **Analytics Generation**: Calculates market statistics

### 4. Quality Assurance
- **Validation Checks**: Field completeness, data type validation
- **Business Rules**: Price ranges, coordinate validation
- **Quality Scoring**: Overall data quality metrics
- **Error Reporting**: Detailed issue tracking and resolution

## Database Schema

### Core Tables

#### `property_data.properties_for_sale`
- Complete sale property information
- Pricing, specifications, location data
- MLS integration ready

#### `property_data.properties_for_rent`
- Rental property details
- Lease terms, amenities, availability
- Tenant screening support

#### `property_data.market_analytics`
- Aggregated market statistics
- Price trends and inventory levels
- Comparative market analysis

### Metadata Tables

#### `etl_metadata.etl_runs`
- Pipeline execution tracking
- Performance metrics and status
- Error logging and debugging

#### `etl_metadata.data_quality_checks`
- Data validation results
- Quality scoring and trending
- Issue identification and resolution

## Configuration

### Environment Variables
```bash
# API Configuration
API_KEY=403442c09c944ca49a1d770e2e233159

# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=zipco_real_estate_db
DB_USER=postgres
DB_PASSWORD=10Alytics@

# ETL Configuration
BATCH_SIZE=100
MAX_RETRIES=3
RETRY_DELAY=5
```

## Recent Pipeline Results

Based on your latest successful run:
- **Status:** SUCCESS
- **Duration:** ~13.6 seconds
- **Records Extracted:** 1,200 properties from RentCast API
- **Records Transformed:** 1,200 properties (100% success rate)
- **Records Loaded:** 200 properties into PostgreSQL
- **Data Quality Score:** 100% for both sales and rentals
- **Market Coverage:** 3 cities with updated analytics

## Performance Metrics

### ETL Performance
- **Processing Speed**: ~90 properties/second
- **Data Quality Score**: 100%
- **Pipeline Reliability**: Production-tested
- **Error Rate**: 0% in recent runs

### Data Coverage
- **Geographic Coverage**: 3 major markets (Austin, Miami, Seattle)
- **Property Types**: Residential sale and rental properties
- **Update Frequency**: On-demand execution
- **Data Validation**: Comprehensive quality checks

## Troubleshooting

### Common Issues
1. **PostgreSQL Connection**: Ensure PostgreSQL is running and credentials are correct
2. **API Access**: Verify RentCast API key is valid
3. **Dependencies**: Use Python 3.12 for best compatibility
4. **Database Schema**: Run table creation scripts before first pipeline execution

### Log Files
- Pipeline logs are created in the `logs/` directory
- Check ETL run history in `etl_metadata.etl_runs` table
- Data quality reports in `etl_metadata.data_quality_checks` table

## Support

### Resources
- **RentCast API Documentation**: [api.rentcast.io](https://api.rentcast.io)
- **PostgreSQL Documentation**: [postgresql.org](https://postgresql.org)
- **Power BI Documentation**: [docs.microsoft.com/power-bi](https://docs.microsoft.com/power-bi)

---

**Built for Zipco Real Estate Agency**

*This ETL pipeline represents a production-ready solution for real estate data management, combining robust data processing with comprehensive monitoring and visualization capabilities.*