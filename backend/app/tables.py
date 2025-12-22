import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Optional, Dict, List
from pydantic import BaseModel
from sqlalchemy import text
from sqlmodel import Session, SQLModel, create_engine
from app.core.config import settings



# Iceberg Table Creator using SQLAlchemy Engine
class PrestoIcebergTableCreator:
    """
    Creates Iceberg tables using SQLAlchemy engine
    """
    
    def __init__(self, engine):
        self.engine = engine
        self.table_definitions = self._get_table_definitions()
    
    def _get_table_definitions(self) -> Dict[str, str]:
        """Define all table creation SQL statements"""
        return {
            "users": """
                CREATE TABLE IF NOT EXISTS users (
                    id UUID NOT NULL,
                    email VARCHAR NOT NULL,
                    hashed_password VARCHAR NOT NULL,
                    is_active BOOLEAN NOT NULL,
                    is_superuser BOOLEAN NOT NULL,
                    full_name VARCHAR
                )
                WITH (
                    format = 'PARQUET'
                )
            """,

            "news": """
                CREATE TABLE IF NOT EXISTS news (
                    id UUID NOT NULL,
                    title VARCHAR NOT NULL,
                    content VARCHAR,
                    genai_summary VARCHAR,
                    image_url VARCHAR NOT NULL,
                    raw_url VARCHAR,
                    tags ARRAY(VARCHAR),
                    meta_data MAP(VARCHAR, VARCHAR),
                    published_date TIMESTAMP NOT NULL,
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,

            "news_summary": """
                CREATE TABLE IF NOT EXISTS news_summary (
                    id UUID NOT NULL,
                    genai_summary VARCHAR NOT NULL,
                    tags ARRAY(VARCHAR),
                    meta_data MAP(VARCHAR, VARCHAR),
                    published_date TIMESTAMP NOT NULL,
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,

            "season": """
                CREATE TABLE IF NOT EXISTS season (
                    id UUID NOT NULL,
                    year INT NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,

            "team": """
                CREATE TABLE IF NOT EXISTS team (
                    id UUID NOT NULL,
                    name VARCHAR NOT NULL,
                    meta_data MAP(VARCHAR, VARCHAR)
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
            
            "rally": """
                CREATE TABLE IF NOT EXISTS rally (
                    id UUID NOT NULL,
                    name VARCHAR NOT NULL,
                    status VARCHAR NOT NULL,
                    genai_summary VARCHAR,
                    meta_data MAP(VARCHAR, VARCHAR),
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL,
                    season_id UUID NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
            
            "stage": """
                CREATE TABLE IF NOT EXISTS stage (
                    id UUID NOT NULL,
                    name VARCHAR NOT NULL,
                    meta_data MAP(VARCHAR, VARCHAR),
                    track_data MAP(VARCHAR, MAP(VARCHAR, VARCHAR)),
                    roi_segmentation MAP(VARCHAR, VARCHAR),
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL,
                    rally_id UUID NOT NULL,
                    track_analysis MAP(VARCHAR, VARCHAR)
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
            
            "driver": """
                CREATE TABLE IF NOT EXISTS driver (
                    id UUID NOT NULL,
                    full_name VARCHAR NOT NULL,
                    image_url VARCHAR,
                    overall_driving_styles MAP(VARCHAR, VARCHAR),
                    meta_data MAP(VARCHAR, VARCHAR),
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
            
            "car": """
                CREATE TABLE IF NOT EXISTS car (
                    id UUID NOT NULL,
                    name VARCHAR NOT NULL,
                    number VARCHAR,
                    meta_data MAP(VARCHAR, VARCHAR),
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
            
            "stage_specific_driving": """
                CREATE TABLE IF NOT EXISTS stage_specific_driving (
                    id UUID NOT NULL,
                    stagespecific_driving_styles_json MAP(VARCHAR, VARCHAR),
                    roi_class_specific_driving_styles_json MAP(VARCHAR, VARCHAR),
                    genai_summary VARCHAR,
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
            
            "rally_specific_driving": """
                CREATE TABLE IF NOT EXISTS rally_specific_driving (
                    id UUID NOT NULL,
                    rally_specific_driving_styles_json MAP(VARCHAR, VARCHAR),
                    genai_summary VARCHAR,
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
            
            "telemetry": """
                CREATE TABLE IF NOT EXISTS telemetry (
                    id UUID NOT NULL,
                    stagedriver_data VARCHAR,
                    stagedriver_data_t_interval VARCHAR,
                    meta_data MAP(VARCHAR, VARCHAR),
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,

            "stagedriver_data": """
                CREATE TABLE stagedriver_data (
                    telemetry_id VARCHAR,   
                    time DOUBLE,                              
                    accx_g DOUBLE,                     
                    accy_g DOUBLE,                    
                    accz_g DOUBLE,                    
                    elapsed_time_s DOUBLE,             
                    m_gyro_off_dps DOUBLE,             
                    p_f_brake_bar DOUBLE,              
                    p_r_brake_bar DOUBLE,             
                    pps_100_pct DOUBLE,               
                    rpm DOUBLE,                      
                    sy_ac_s_vehicle_kph DOUBLE,        
                    sy_x_dist_stage_km DOUBLE,    
                    x_brake_mc_hand_mm DOUBLE,         
                    x_gear_pos DOUBLE,                 
                    x_steer_angle_deg DOUBLE,
                    p_f_brake_bar_norm DOUBLE,
                    pss_norm DOUBLE,
                    handbrake_norm DOUBLE,
                    lon DOUBLE,
                    lat DOUBLE,
                    altitude DOUBLE,
                    gear DOUBLE,
                    speed DOUBLE,
                    throttle DOUBLE,
                    break DOUBLE,
                    acc_lon DOUBLE,
                    acc_lat DOUBLE,
                    acc_z DOUBLE
                )
                WITH (
                    format = 'PARQUET'
                )
            """,

            "stagedriver_data_t_interval": """
                CREATE TABLE stagedriver_data_t_interval (
                    telemetry_id VARCHAR,   
                    time DOUBLE,                              
                    accx_g DOUBLE,                     
                    accy_g DOUBLE,                    
                    accz_g DOUBLE,                    
                    elapsed_time_s DOUBLE,             
                    m_gyro_off_dps DOUBLE,             
                    p_f_brake_bar DOUBLE,              
                    p_r_brake_bar DOUBLE,             
                    pps_100_pct DOUBLE,               
                    rpm DOUBLE,                      
                    sy_ac_s_vehicle_kph DOUBLE,        
                    sy_x_dist_stage_km DOUBLE,    
                    x_brake_mc_hand_mm DOUBLE,         
                    x_gear_pos DOUBLE,                 
                    x_steer_angle_deg DOUBLE,
                    p_f_brake_bar_norm DOUBLE,
                    pss_norm DOUBLE,
                    handbrake_norm DOUBLE,
                    lon DOUBLE,
                    lat DOUBLE,
                    altitude DOUBLE,
                    gear DOUBLE,
                    speed DOUBLE,
                    throttle DOUBLE,
                    break DOUBLE,
                    acc_lon DOUBLE,
                    acc_lat DOUBLE,
                    acc_z DOUBLE         
                )
                WITH (
                    format = 'PARQUET'
                )
            """,

            "stage_timings": """
                CREATE TABLE stage_timings (
                    id UUID NOT NULL,
                    absolute_split_times ARRAY(DOUBLE) NOT NULL,      
                    absolute_split_distances ARRAY(DOUBLE) NOT NULL, 
                    cumulative_split_times ARRAY(DOUBLE) NOT NULL,      
                    cumulative_split_distances ARRAY(DOUBLE) NOT NULL, 
                    total_stage_time DOUBLE NOT NULL,
                    total_stage_distance DOUBLE NOT NULL,
                    driver_id UUID NOT NULL,
                    stage_id UUID NOT NULL, 
                    stage_position INT NOT NULL,
                    starting_time VARCHAR,
                    recorded_at TIMESTAMP
                )
                WITH (
                    format = 'PARQUET'
                )
            """,

            "rally_timings": """
                CREATE TABLE rally_timings (
                    id UUID NOT NULL,
                    driver_id UUID NOT NULL,
                    rally_id UUID NOT NULL, 
                    finishing_position INT NOT NULL,
                    total_time DOUBLE NOT NULL,
                    total_points INT NOT NULL,
                    points_rally INT, 
                    points_sunday INT, 
                    points_power_stage INT,
                    delta_to_first DOUBLE,
                    retirement_details MAP(VARCHAR, VARCHAR)
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
            
            "meta_stage_driver": """
                CREATE TABLE IF NOT EXISTS meta_stage_driver (
                    id UUID,
                    season_id UUID NOT NULL,
                    rally_id UUID NOT NULL,
                    driver_id UUID NOT NULL,
                    car_id UUID NOT NULL,
                    telemetry_id UUID NOT NULL,
                    stage_id UUID NOT NULL,
                    stage_specific_driving_id UUID,
                    rally_specific_driving_id UUID,
                    team_id UUID,
                    split_time_id UUID,
                    rally_time_id UUID
                )
                WITH (
                    format = 'PARQUET'
                )
            """,

            "poll": """
                CREATE TABLE IF NOT EXISTS poll (
                    id UUID NOT NULL,
                    question VARCHAR NOT NULL,
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL,
                    expires_at TIMESTAMP NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
            
            "poll_option": """
                CREATE TABLE IF NOT EXISTS poll_option (
                    id UUID NOT NULL,
                    text VARCHAR NOT NULL,
                    poll_id UUID NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
            
            "poll_vote": """
                CREATE TABLE IF NOT EXISTS poll_vote (
                    id UUID NOT NULL,
                    created_at TIMESTAMP NOT NULL,
                    user_id UUID NOT NULL,
                    option_id UUID NOT NULL
                )
                WITH (
                    format = 'PARQUET'
                )
            """,
        }
    

    def create_table(self, table_name: str) -> bool:
        """Create a single table"""
        if table_name not in self.table_definitions:
            print(f"Table {table_name} not found in definitions")
            return False
          
        try:
            with self.engine.connect() as connection:
                sql = text(self.table_definitions[table_name])
                connection.execute(sql)
                connection.commit()
                print(f"Successfully created table: {table_name}")
                return True
        except Exception as e:
            print(f"Error creating table {table_name}: {str(e)}")
            return False
    

    def create_all_tables(self) -> Dict[str, bool]:
        """Create all tables and return status for each"""
        results = {}
        for table_name in self.table_definitions.keys():
            results[table_name] = self.create_table(table_name)

        print("\nTable creation results:")
        for table, success in results.items():
            status = "SUCCESS" if success else "FAILED"
            print(f"  {table}: {status}")
        return results
    

    def drop_table(self, table_name: str) -> bool:
        """Drop a table if it exists"""
        try:
            with self.engine.connect() as connection:
                sql = text(f"DROP TABLE IF EXISTS {table_name}")
                connection.execute(sql)
                connection.commit()
                print(f"Successfully dropped table: {table_name}")
                return True
        except Exception as e:
            print(f"Error dropping table {table_name}: {str(e)}")
            return False
    

    def drop_all_tables(self) -> dict:
        """Drop all tables and return status for each"""
        results = {}
        table_names = list(self.table_definitions.keys())
        for table_name in reversed(table_names):
            results[table_name] = self.drop_table(table_name)
        
        print("\nTable drop results:")
        for table, success in results.items():
            status = "DROPPED" if success else "FAILED"
            print(f"  {table}: {status}")     
        return results
    

    def table_exists(self, table_name: str) -> bool:
        """Check if a table exists"""
        try:
            with self.engine.connect() as connection:
                sql = text(f"DESCRIBE {table_name}")
                result = connection.execute(sql)
                return True
        except Exception:
            return False
    

    def list_tables(self) -> List[str]:
        """List all tables in the current schema"""
        try:
            with self.engine.connect() as connection:
                sql = text("SHOW TABLES")
                result = connection.execute(sql)
                tables = [row[0] for row in result.fetchall()]
                return tables
        except Exception as e:
            print(f"Error listing tables: {str(e)}")
            return []



# Run as standalone script
if __name__ == "__main__":
    
    connect_args={
        'protocol': 'https',
    }
    engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI), connect_args=connect_args)

#     # Create table manager
    table_creator = PrestoIcebergTableCreator(engine)

#     # Drop all tables
    # results = table_creator.drop_all_tables()
    # print("Table deletion results:", results)

#     # Drop individual table
    # table_creator.drop_table("season")
    # table_creator.drop_table("team")
    # table_creator.drop_table("rally")
    # table_creator.drop_table("stage")
    # table_creator.drop_table("driver")
    # table_creator.drop_table("car")
    # table_creator.drop_table("stage_specific_driving")
    # table_creator.drop_table("rally_specific_driving")
    # table_creator.drop_table("telemetry")
    table_creator.drop_table("stagedriver_data")
    table_creator.drop_table("stagedriver_data_t_interval")
    # table_creator.drop_table("stage_timings")
    # table_creator.drop_table("rally_timings")
    # table_creator.drop_table("meta_stage_driver")

#     # Create all tables
    # results = table_creator.create_all_tables()
    # print("Table creation results:", results)
    
#     # Create individual tables
    # table_creator.create_table("season")
    # table_creator.create_table("team")
    # table_creator.create_table("rally")
    # table_creator.create_table("stage")
    # table_creator.create_table("driver")
    # table_creator.create_table("car")
    # table_creator.create_table("stage_specific_driving")
    # table_creator.create_table("rally_specific_driving")
    # table_creator.create_table("telemetry")
    table_creator.create_table("stagedriver_data")
    table_creator.create_table("stagedriver_data_t_interval")
    # table_creator.create_table("stage_timings")
    # table_creator.create_table("rally_timings")
    # table_creator.create_table("meta_stage_driver")

#     # List existing tables
#     existing_tables = table_creator.list_tables()
#     print("Existing tables:", existing_tables)

#     # Check if specific table exists
#     table_name = "news"
#     exists = table_creator.table_exists(table_name)
#     print(f"Table {table_name} exists: {exists}")