# app/tests/db/test_queries.py

SQL_QUERIES = [
    {
        "name": "Row counts by table",
        "sql": """
            SELECT 'users' AS table_name, count(*) AS row_count FROM users
            UNION ALL SELECT 'driver', count(*) FROM driver
            UNION ALL SELECT 'car', count(*) FROM car
            UNION ALL SELECT 'rally', count(*) FROM rally
            UNION ALL SELECT 'stage', count(*) FROM stage
            UNION ALL SELECT 'season', count(*) FROM season
            UNION ALL SELECT 'telemetry', count(*) FROM telemetry
            UNION ALL SELECT 'stage_specific_driving', count(*) FROM stage_specific_driving
            UNION ALL SELECT 'rally_specific_driving', count(*) FROM rally_specific_driving
            UNION ALL SELECT 'meta_stage_driver', count(*) FROM meta_stage_driver
            UNION ALL SELECT 'news', count(*) FROM news
            UNION ALL SELECT 'poll', count(*) FROM poll
            UNION ALL SELECT 'poll_option', count(*) FROM poll_option
            UNION ALL SELECT 'poll_vote', count(*) FROM poll_vote
        """,
    },
    {
        "name": "List drivers (basic)",
        "sql": """
            SELECT id, full_name, image_url, created_at, updated_at
            FROM driver
            ORDER BY created_at DESC, id
        """,
    },
    {
        "name": "Drivers by team (from driver.meta_data map)",
        "sql": """
            SELECT element_at(meta_data, 'team') AS team, count(*) AS drivers
            FROM driver
            GROUP BY element_at(meta_data, 'team')
            ORDER BY drivers DESC, team
        """,
    },
    {
        "name": "Rallies and stage counts",
        "sql": """
            SELECT r.name AS rally, count(DISTINCT msd.stage_id) AS stage_count
            FROM rally r
            LEFT JOIN meta_stage_driver msd ON msd.rally_id = r.id
            GROUP BY r.name
            ORDER BY rally
        """,
    },
    {
        "name": "Average stage length (km) per rally (from stage.meta_data map)",
        "sql": """
            SELECT r.name AS rally,
                   avg(CAST(element_at(s.meta_data, 'length_km') AS DOUBLE)) AS avg_stage_km
            FROM rally r
            JOIN meta_stage_driver msd ON msd.rally_id = r.id
            JOIN stage s ON s.id = msd.stage_id
            GROUP BY r.name
            ORDER BY rally
        """,
    },
    {
        "name": "Distinct drivers per rally",
        "sql": """
            SELECT r.name AS rally,
                   count(DISTINCT msd.driver_id) AS drivers
            FROM rally r
            LEFT JOIN meta_stage_driver msd ON msd.rally_id = r.id
            GROUP BY r.name
            ORDER BY rally
        """,
    },
    {
        "name": "Cars per driver",
        "sql": """
            SELECT d.full_name, count(DISTINCT msd.car_id) AS cars
            FROM driver d
            LEFT JOIN meta_stage_driver msd ON msd.driver_id = d.id
            GROUP BY d.full_name
            ORDER BY d.full_name
        """,
    },
    {
        "name": "Telemetry: average speed per (driver, rally)",
        "sql": """
            SELECT d.full_name AS driver,
                r.name AS rally,
                avg(CAST(element_at(u, 'speed_avg_kmh') AS DOUBLE)) AS avg_speed_kmh
            FROM meta_stage_driver msd
            JOIN telemetry t ON t.id = msd.telemetry_id
            CROSS JOIN UNNEST(t.stagedriver_data) AS tmp(u)   
            JOIN driver d ON d.id = msd.driver_id
            JOIN rally r ON r.id = msd.rally_id
            GROUP BY d.full_name, r.name
            ORDER BY rally, driver
        """,
    },
    {
        "name": "Telemetry: max lateral G per driver",
        "sql": """
            SELECT d.full_name AS driver,
                max(CAST(element_at(u, 'max_lat_g') AS DOUBLE)) AS max_lat_g
            FROM telemetry t
            CROSS JOIN UNNEST(t.stagedriver_data) AS tmp(u)  
            JOIN meta_stage_driver msd ON msd.telemetry_id = t.id
            JOIN driver d ON d.id = msd.driver_id
            GROUP BY d.full_name
            ORDER BY driver
        """,
    },
    {
        "name": "Poll results: votes per option",
        "sql": """
            SELECT p.question,
                   o.text AS option_text,
                   count(v.id) AS votes
            FROM poll p
            JOIN poll_option o ON o.poll_id = p.id
            LEFT JOIN poll_vote v ON v.option_id = o.id
            GROUP BY p.question, o.text
            ORDER BY p.question, votes DESC, option_text
        """,
    },
    {
        "name": "Poll summary: total votes and unique voters",
        "sql": """
            SELECT p.question,
                   count(v.id) AS total_votes,
                   count(DISTINCT v.user_id) AS unique_voters
            FROM poll p
            LEFT JOIN poll_option o ON o.poll_id = p.id
            LEFT JOIN poll_vote v ON v.option_id = o.id
            GROUP BY p.question
            ORDER BY p.question
        """,
    },
    {
        "name": "News tags frequency (array UNNEST)",
        "sql": """
            SELECT tag, count(*) AS news_count
            FROM news
            CROSS JOIN UNNEST(tags) AS t(tag)
            GROUP BY tag
            ORDER BY news_count DESC, tag
        """,
    },
    {
        "name": "Latest news",
        "sql": """
            SELECT title, published_date, tags
            FROM news
            ORDER BY published_date DESC
            LIMIT 5
        """,
    },
    {
        "name": "Stage ROI keys count (map cardinality)",
        "sql": """
            SELECT s.name AS stage,
                   cardinality(s.roi_segmentation) AS roi_key_count
            FROM stage s
            ORDER BY roi_key_count DESC, stage
        """,
    },
   {
        "name": "Stage/Driver wiring sanity (MSD join summary)",
        "sql": """
            SELECT r.name AS rally,
                   s.name AS stage,
                   d.full_name AS driver,
                   c.name AS car_name,
                   element_at(c.meta_data, 'make') AS car_make,
                   element_at(c.meta_data, 'model') AS car_model
            FROM meta_stage_driver msd
            JOIN rally r ON r.id = msd.rally_id
            JOIN stage s ON s.id = msd.stage_id
            JOIN driver d ON d.id = msd.driver_id
            JOIN car c ON c.id = msd.car_id
            ORDER BY rally, stage, driver
        """,
    },
    {
        "name": "Driver overall styles (map access)",
        "sql": """
            SELECT d.full_name,
                   element_at(d.overall_driving_styles, 'aggression') AS aggression,
                   element_at(d.overall_driving_styles, 'smoothness') AS smoothness
            FROM driver d
            ORDER BY d.full_name
        """,
    },
    {
        "name": "Stages per (rally, driver)",
        "sql": """
            SELECT r.name AS rally,
                   d.full_name AS driver,
                   count(DISTINCT msd.stage_id) AS stages_run
            FROM meta_stage_driver msd
            JOIN rally r ON r.id = msd.rally_id
            JOIN driver d ON d.id = msd.driver_id
            GROUP BY r.name, d.full_name
            ORDER BY rally, driver
        """,
    },
]