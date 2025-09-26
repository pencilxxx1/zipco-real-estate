-- Property Summary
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

================================================================================

-- Price Trends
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

================================================================================

-- Property Type Distribution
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

================================================================================

-- Rental Vs Sale Comparison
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

================================================================================

-- Geographic Distribution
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

================================================================================

