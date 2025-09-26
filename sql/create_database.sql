-- Create database
CREATE DATABASE zipco_real_estate_db;

-- Connect to the database
\c zipco_real_estate_db;

-- Create schema for organizing tables
CREATE SCHEMA IF NOT EXISTS property_data;
CREATE SCHEMA IF NOT EXISTS etl_metadata;