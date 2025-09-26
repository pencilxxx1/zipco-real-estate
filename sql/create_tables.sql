-- Use the zipco_real_estate_db database
\c zipco_real_estate_db;

-- Create properties table for sale listings
CREATE TABLE IF NOT EXISTS property_data.properties_for_sale (
    id SERIAL PRIMARY KEY,
    listing_id VARCHAR(100) UNIQUE NOT NULL,
    address TEXT NOT NULL,
    city VARCHAR(100) NOT NULL,
    state CHAR(2) NOT NULL,
    zip_code VARCHAR(10),
    property_type VARCHAR(50),
    bedrooms INTEGER,
    bathrooms DECIMAL(3,1),
    square_feet INTEGER,
    lot_size DECIMAL(10,2),
    year_built INTEGER,
    price DECIMAL(15,2),
    price_per_sqft DECIMAL(10,2),
    listing_date DATE,
    status VARCHAR(20),
    mls_number VARCHAR(50),
    description TEXT,
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create rental properties table
CREATE TABLE IF NOT EXISTS property_data.properties_for_rent (
    id SERIAL PRIMARY KEY,
    listing_id VARCHAR(100) UNIQUE NOT NULL,
    address TEXT NOT NULL,
    city VARCHAR(100) NOT NULL,
    state CHAR(2) NOT NULL,
    zip_code VARCHAR(10),
    property_type VARCHAR(50),
    bedrooms INTEGER,
    bathrooms DECIMAL(3,1),
    square_feet INTEGER,
    rent_price DECIMAL(10,2),
    rent_per_sqft DECIMAL(10,2),
    lease_term VARCHAR(50),
    deposit DECIMAL(10,2),
    available_date DATE,
    status VARCHAR(20),
    pet_policy VARCHAR(100),
    parking VARCHAR(100),
    amenities TEXT[],
    description TEXT,
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create market analytics table
CREATE TABLE IF NOT EXISTS property_data.market_analytics (
    id SERIAL PRIMARY KEY,
    city VARCHAR(100) NOT NULL,
    state CHAR(2) NOT NULL,
    analysis_date DATE NOT NULL,
    avg_sale_price DECIMAL(15,2),
    median_sale_price DECIMAL(15,2),
    avg_rent_price DECIMAL(10,2),
    median_rent_price DECIMAL(10,2),
    total_listings INTEGER,
    sale_listings INTEGER,
    rental_listings INTEGER,
    avg_days_on_market INTEGER,
    price_trend DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(city, state, analysis_date)
);

-- Create ETL metadata tables
CREATE TABLE IF NOT EXISTS etl_metadata.etl_runs (
    id SERIAL PRIMARY KEY,
    run_id UUID UNIQUE NOT NULL,
    pipeline_name VARCHAR(100) NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP,
    status VARCHAR(20) NOT NULL,
    records_extracted INTEGER,
    records_transformed INTEGER,
    records_loaded INTEGER,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS etl_metadata.data_quality_checks (
    id SERIAL PRIMARY KEY,
    run_id UUID REFERENCES etl_metadata.etl_runs(run_id),
    table_name VARCHAR(100) NOT NULL,
    check_type VARCHAR(50) NOT NULL,
    check_result BOOLEAN NOT NULL,
    error_count INTEGER DEFAULT 0,
    warning_count INTEGER DEFAULT 0,
    details JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_properties_sale_city_state ON property_data.properties_for_sale(city, state);
CREATE INDEX IF NOT EXISTS idx_properties_sale_price ON property_data.properties_for_sale(price);
CREATE INDEX IF NOT EXISTS idx_properties_sale_listing_date ON property_data.properties_for_sale(listing_date);
CREATE INDEX IF NOT EXISTS idx_properties_sale_status ON property_data.properties_for_sale(status);

CREATE INDEX IF NOT EXISTS idx_properties_rent_city_state ON property_data.properties_for_rent(city, state);
CREATE INDEX IF NOT EXISTS idx_properties_rent_price ON property_data.properties_for_rent(rent_price);
CREATE INDEX IF NOT EXISTS idx_properties_rent_available_date ON property_data.properties_for_rent(available_date);
CREATE INDEX IF NOT EXISTS idx_properties_rent_status ON property_data.properties_for_rent(status);

CREATE INDEX IF NOT EXISTS idx_market_analytics_city_state_date ON property_data.market_analytics(city, state, analysis_date);
CREATE INDEX IF NOT EXISTS idx_etl_runs_status ON etl_metadata.etl_runs(status);
CREATE INDEX IF NOT EXISTS idx_etl_runs_pipeline_name ON etl_metadata.etl_runs(pipeline_name);

-- Create functions for updating timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for auto-updating timestamps
CREATE TRIGGER update_properties_sale_updated_at
    BEFORE UPDATE ON property_data.properties_for_sale
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_properties_rent_updated_at
    BEFORE UPDATE ON property_data.properties_for_rent
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();