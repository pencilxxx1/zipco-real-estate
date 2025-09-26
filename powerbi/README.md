# Power BI Integration Guide

This directory contains tools and resources for connecting Power BI to the Zipco Real Estate database.

## Files Overview

- `database_connection.py` - Python utility for exporting data and creating Power BI connections
- `exports/` - Directory containing exported data files (created when you run exports)
- Generated files:
  - `zipco_real_estate.pbids` - Power BI data source connection file
  - `powerbi_sample_queries.sql` - Sample SQL queries for dashboard creation

## Quick Start

### Export Data to Power BI
```bash
# Navigate to powerbi directory
cd powerbi

# Export all data as CSV files
python database_connection.py --export-type all --format csv

# Create Power BI connection file
python database_connection.py --create-connection

# Generate sample queries for dashboards
python database_connection.py --sample-queries

# Do everything at once
python database_connection.py --export-type all --format csv --create-connection --sample-queries

Setup Instructions
Method 1: Direct Database Connection (Recommended)

Open Power BI Desktop
Click "Get Data" → "More" → "PostgreSQL database"
Enter connection details:

Server: localhost:5432
Database: zipco_real_estate_db
Username: postgres
Password: 10Alytics@


Select tables from property_data schema:

properties_for_sale
properties_for_rent
market_analytics

Method 2: Using Exported CSV Files

Run the export command (see Quick Start above)
Open Power BI Desktop
Get Data → Text/CSV
Navigate to powerbi/exports/ folder
Import the generated CSV files:

sales_properties_YYYYMMDD_HHMMSS.csv
rental_properties_YYYYMMDD_HHMMSS.csv
market_analytics_YYYYMMDD_HHMMSS.csv



Method 3: Using .pbids Connection File

Run: python database_connection.py --create-connection
Double-click the generated zipco_real_estate.pbids file
Enter your database password when prompted
Power BI will connect directly to your PostgreSQL database

Export Options
Export Types

# Sales data only
python database_connection.py --export-type sales --format csv

# Rental data only
python database_connection.py --export-type rentals --format csv

# Market analytics only
python database_connection.py --export-type analytics --format csv

# All data (default)
python database_connection.py --export-type all --format csv


Export Formats:
# CSV format (recommended for Power BI)
python database_connection.py --export-type all --format csv

# Excel format
python database_connection.py --export-type all --format excel

# JSON format
python database_connection.py --export-type all --format json

Sample Dashboard Components
Based on your current data (100 sale properties + 100 rental properties across 3 cities):
1. Executive Summary Dashboard

Total properties by city (Austin, Miami, Seattle)
Average sale prices vs rental prices
Property count by type
Data freshness indicators

2. Geographic Analysis Dashboard

Map visualization using latitude/longitude coordinates
Property distribution across the three target markets
Price heat maps by location
Market comparison charts

3. Property Details Dashboard

Individual property listings with filtering
Price per square foot analysis
Property specifications (bedrooms, bathrooms, square feet)
Listing status tracking

4. Market Analytics Dashboard

Price trends and market statistics
Rental vs sale market comparison
Average days on market (when available)
Market velocity and inventory levels

Key Performance Indicators (KPIs)
Sales Metrics

Average Sale Price by City
Median Sale Price
Price per Square Foot
Total Sales Inventory
Property Type Distribution

Rental Metrics

Average Rent Price by City
Rent per Square Foot
Average Property Size
Total Rental Inventory
Lease Terms Analysis

Market Metrics

Price-to-Rent Ratios by City
Market Inventory Levels
Geographic Distribution
Property Specifications Comparison

Data Refresh Strategy
Real-time Connection (Method 1)

Data refreshes automatically when you refresh in Power BI
Always shows the latest data from your ETL pipeline
Best for dynamic dashboards

Scheduled Export (Method 2)

Run the ETL pipeline: python main.py --mode run
Export fresh data: python powerbi/database_connection.py --export-type all --format csv
Refresh data sources in Power BI Desktop
Publish to Power BI Service

Sample Queries
The database_connection.py --sample-queries command generates these useful queries:

Property Summary - Total properties and average prices by city
Price Trends - Monthly price trends and listing counts
Property Type Distribution - Breakdown by property types and cities
Rental vs Sale Comparison - Side-by-side market analysis
Geographic Distribution - Map-ready data with coordinates

Current Data Available
Based on your recent successful ETL run:

100 Sale Properties across Austin, Miami, and Seattle
100 Rental Properties across the same markets
Market Analytics for all 3 city/state combinations
100% Data Quality Score - all records validated
Fresh Data - recently extracted from RentCast API

Visualization Best Practices
Maps and Geographic Data

Use the latitude/longitude fields for accurate property positioning
Color-code by price ranges or property types
Include property details in map tooltips
Filter by city/state for focused views

Price Analysis Charts

Use scatter plots for price vs. square footage analysis
Bar charts for city-to-city price comparisons
Line charts for trends (as you collect more historical data)
Box plots for price distribution analysis

Property Comparisons

Table visualizations for detailed property listings
Card visuals for key metrics (average prices, total properties)
Slicers for filtering by city, property type, price range
Gauge charts for data quality metrics

Troubleshooting
Connection Issues

Verify PostgreSQL server is running on localhost:5432
Confirm database credentials (postgres/10Alytics@)
Check that zipco_real_estate_db database exists
Ensure tables were created successfully

Data Issues

Verify ETL pipeline completed successfully
Check data quality in etl_metadata.etl_runs table
Confirm data exists in property_data schema tables
Review any validation errors in logs

Export Issues

Ensure you're in the powerbi directory when running commands
Check that PostgreSQL connection is working
Verify exports folder is created (happens automatically)
Confirm pandas is installed for data export functionality

Next Steps

Run a successful ETL pipeline to populate your database
Export data using the utility to get familiar with the datasets
Connect Power BI using your preferred method
Build initial dashboards using the sample queries as guidance
Set up regular data refreshes to keep dashboards current

Support
For Power BI integration issues:

Check that your ETL pipeline runs successfully: python main.py --mode test
Verify database connectivity: python main.py --mode run
Test data export: python powerbi/database_connection.py --export-type all --format csv
Review any error messages in the console output