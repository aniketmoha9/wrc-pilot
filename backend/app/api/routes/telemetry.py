from typing_extensions import deprecated
import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from app.api.deps import SessionDep
from app.utils.presto_helpers import normalize_map  
from app.models import TelemetryItem, TelemetryItems, TelemetryDataPoint, StageDriverTelemetry, StageTelemetryResponse



router = APIRouter()



@router.get("/telemetry/", response_model=TelemetryItems)
def get_telemetry(session: SessionDep):
    """Get list of telemetry ids and name."""

    sql = text("""
        SELECT
            id,
            meta_data,
            created_at,
            updated_at
        FROM telemetry
        ORDER BY created_at DESC, id
    """)
    rows = session.exec(sql).mappings().all()
    return {
        "telemetry": [
            TelemetryItem(
                id=r["id"],
                meta_data=normalize_map(r.get("meta_data")),
                created_at=r["created_at"],
                updated_at=r["updated_at"],
            )
            for r in rows
        ]
    }



@router.get("/telemetry/{telemetry_id}", response_model=List[TelemetryDataPoint])
def get_telemetry_by_id(
    session: SessionDep, 
    telemetry_id: str,
    limit: Optional[int] = None,
    max_points: int = 5000
):
    """
    Retrieve telemetry data points for a specific telemetry_id.
    Automatically downsamples to max_points (default 5000) if data exceeds that.
    Always includes first and last data points.
    """
    # First, get the total count
    count_query = """
        SELECT COUNT(*) as total
        FROM stagedriver_data
        WHERE telemetry_id = :telemetry_id
    """
    count_sql = text(count_query).bindparams(telemetry_id=telemetry_id)
    count_result = session.exec(count_sql).mappings().first()
    total_rows = count_result['total'] if count_result else 0
    
    if total_rows == 0:
        raise HTTPException(status_code=404, detail=f"Telemetry {telemetry_id} not found")
    
    print(f"Total data points: {total_rows}")
    
    # Determine if we need to downsample
    if total_rows > max_points:
        # Calculate step size for downsampling (reserve 2 points for first and last)
        step = int(total_rows / (max_points - 2))
        print(f"Downsampling: Taking every {step}th row to get ~{max_points} points")
        
        # Use row_number to downsample evenly, always including first and last
        base_query = f"""
            WITH numbered_rows AS (
                SELECT 
                    telemetry_id,
                    time,
                    lat, 
                    lon,
                    altitude,
                    elapsed_time_s,
                    p_f_brake_bar,
                    p_r_brake_bar,
                    pps_100_pct,
                    rpm,
                    sy_ac_s_vehicle_kph,
                    sy_x_dist_stage_km,
                    x_brake_mc_hand_mm,
                    x_gear_pos,
                    x_steer_angle_deg,
                    p_f_brake_bar_norm,
                    pss_norm,
                    handbrake_norm,
                    x_gear_pos as gear,
                    sy_ac_s_vehicle_kph as speed,
                    pps_100_pct as throttle,
                    p_f_brake_bar_norm as brake,
                    accx_g as acc_lon,
                    accy_g as acc_lat,
                    accz_g as acc_z,
                    ROW_NUMBER() OVER (ORDER BY time ASC) as rn
                FROM stagedriver_data
                WHERE telemetry_id = :telemetry_id
            ),
            total_count AS (
                SELECT MAX(rn) as max_rn FROM numbered_rows
            )
            SELECT 
                telemetry_id,
                time,
                lat,
                lon,
                altitude,
                elapsed_time_s,
                p_f_brake_bar,
                p_r_brake_bar,
                pps_100_pct,
                rpm,
                sy_ac_s_vehicle_kph,
                sy_x_dist_stage_km,
                x_brake_mc_hand_mm,
                x_gear_pos,
                x_steer_angle_deg,
                p_f_brake_bar_norm,
                pss_norm,
                handbrake_norm,
                gear,
                speed,
                throttle,
                brake,
                acc_lon,
                acc_lat,
                acc_z
            FROM numbered_rows, total_count
            WHERE rn = 1 
               OR rn = total_count.max_rn 
               OR MOD(CAST(rn AS INTEGER), {step}) = 0
            ORDER BY time ASC
        """
    else:
        # No downsampling needed
        print(f"No downsampling needed ({total_rows} <= {max_points})")
        base_query = f"""
            SELECT 
                telemetry_id,
                time,
                lat,
                lon,
                altitude,
                elapsed_time_s,
                p_f_brake_bar,
                p_r_brake_bar,
                pps_100_pct,
                rpm,
                sy_ac_s_vehicle_kph,
                sy_x_dist_stage_km,
                x_brake_mc_hand_mm,
                x_gear_pos,
                x_steer_angle_deg,
                p_f_brake_bar_norm,
                pss_norm,
                handbrake_norm,
                x_gear_pos as gear,
                sy_ac_s_vehicle_kph as speed,
                pps_100_pct as throttle,
                p_f_brake_bar_norm as brake,
                accx_g as acc_lon,
                accy_g as acc_lat,
                accz_g as acc_z
            FROM stagedriver_data
            WHERE telemetry_id = :telemetry_id
            ORDER BY time ASC
            {f'LIMIT {limit}' if limit else ''}
        """

    sql = text(base_query).bindparams(telemetry_id=telemetry_id)
    rows = session.exec(sql).mappings().all()
    print(f"Returning {len(rows)} data points (from {rows[0]['time']:.2f}s to {rows[-1]['time']:.2f}s)")
    
    if not rows:
        raise HTTPException(status_code=404, detail=f"Telemetry {telemetry_id} not found")
    
    return [TelemetryDataPoint(**dict(row)) for row in rows]



@router.get("/telemetry/stage/{stage_id}/driver/{driver_id}", response_model=List[TelemetryDataPoint])
def get_telemetry_by_stage_and_driver(
    session: SessionDep, 
    stage_id: str, 
    driver_id: str,
    limit: Optional[int] = None,
    max_points: int = 5000
):
    """
    Retrieve telemetry data points for a specific driver in a specific stage.
    Automatically downsamples to max_points (default 5000) if data exceeds that.
    Always includes first and last data points.
    """
    # Get the telemetry_id for this stage-driver combination
    meta_sql = text("""
        SELECT CAST(telemetry_id AS VARCHAR) as telemetry_id
        FROM meta_stage_driver
        WHERE CAST(stage_id AS VARCHAR) = :stage_id
        AND CAST(driver_id AS VARCHAR) = :driver_id
        LIMIT 1
    """).bindparams(stage_id=stage_id, driver_id=driver_id)
    
    telemetry_row = session.exec(meta_sql).mappings().first()
    
    if not telemetry_row:
        raise HTTPException(
            status_code=404, 
            detail=f"No telemetry found for driver {driver_id} in stage {stage_id}"
        )
    
    tel_id = telemetry_row['telemetry_id']
    
    # First, get the total count
    count_query = """
        SELECT COUNT(*) as total
        FROM stagedriver_data
        WHERE telemetry_id = :telemetry_id
    """
    count_sql = text(count_query).bindparams(telemetry_id=tel_id)
    count_result = session.exec(count_sql).mappings().first()
    total_rows = count_result['total']
    
    print(f"Total data points: {total_rows}")
    
    # Determine if we need to downsample
    if total_rows > max_points:
        # Calculate step size for downsampling (reserve 2 points for first and last)
        step = int(total_rows / (max_points - 2))
        print(f"Downsampling: Taking every {step}th row to get ~{max_points} points")
        
        # Use row_number to downsample evenly, always including first and last
        base_query = f"""
            WITH numbered_rows AS (
                SELECT 
                    telemetry_id,
                    time,
                    lat,
                    lon,
                    altitude,
                    elapsed_time_s,
                    p_f_brake_bar,
                    p_r_brake_bar,
                    pps_100_pct,
                    rpm,
                    sy_ac_s_vehicle_kph,
                    sy_x_dist_stage_km,
                    x_brake_mc_hand_mm,
                    x_gear_pos,
                    x_steer_angle_deg,
                    p_f_brake_bar_norm,
                    pss_norm,
                    handbrake_norm,
                    x_gear_pos as gear,
                    sy_ac_s_vehicle_kph as speed,
                    pps_100_pct as throttle,
                    p_f_brake_bar_norm as brake,
                    accx_g as acc_lon,
                    accy_g as acc_lat,
                    accz_g as acc_z,
                    ROW_NUMBER() OVER (ORDER BY time ASC) as rn
                FROM stagedriver_data
                WHERE telemetry_id = :telemetry_id
            ),
            total_count AS (
                SELECT MAX(rn) as max_rn FROM numbered_rows
            )
            SELECT 
                telemetry_id,
                time,
                lat,
                lon,
                altitude,
                elapsed_time_s,
                p_f_brake_bar,
                p_r_brake_bar,
                pps_100_pct,
                rpm,
                sy_ac_s_vehicle_kph,
                sy_x_dist_stage_km,
                x_brake_mc_hand_mm,
                x_gear_pos,
                x_steer_angle_deg,
                p_f_brake_bar_norm,
                pss_norm,
                handbrake_norm,
                gear,
                speed,
                throttle,
                brake,
                acc_lon,
                acc_lat,
                acc_z
            FROM numbered_rows, total_count
            WHERE rn = 1 
               OR rn = total_count.max_rn 
               OR MOD(CAST(rn AS INTEGER), {step}) = 0
            ORDER BY time ASC
        """
    else:
        # No downsampling needed
        print(f"No downsampling needed ({total_rows} <= {max_points})")
        base_query = f"""
            SELECT 
                telemetry_id,
                time,
                lat,
                lon,
                altitude,
                elapsed_time_s,
                p_f_brake_bar,
                p_r_brake_bar,
                pps_100_pct,
                rpm,
                sy_ac_s_vehicle_kph,
                sy_x_dist_stage_km,
                x_brake_mc_hand_mm,
                x_gear_pos,
                x_steer_angle_deg,
                p_f_brake_bar_norm,
                pss_norm,
                handbrake_norm,
                x_gear_pos as gear,
                sy_ac_s_vehicle_kph as speed,
                pps_100_pct as throttle,
                p_f_brake_bar_norm as brake,
                accx_g as acc_lon,
                accy_g as acc_lat,
                accz_g as acc_z
            FROM stagedriver_data
            WHERE telemetry_id = :telemetry_id
            ORDER BY time ASC
            {f'LIMIT {limit}' if limit else ''}
        """
    
    sql = text(base_query).bindparams(telemetry_id=tel_id)
    rows = session.exec(sql).mappings().all()
    print(f"Returning {len(rows)} data points (from {rows[0]['time']:.2f}s to {rows[-1]['time']:.2f}s)")
    
    if not rows:
        raise HTTPException(
            status_code=404, 
            detail=f"No telemetry data found for driver {driver_id} in stage {stage_id}"
        )
    
    return [TelemetryDataPoint(**dict(row)) for row in rows]



@router.get("/telemetry/stage/{stage_id}", response_model=StageTelemetryResponse, deprecated=True)
def get_telemetries_by_stage(
    session: SessionDep, 
    stage_id: str, 
    max_points: int = 5000
):
    """
    Retrieve telemetry data points for all drivers in a specific stage.
    Automatically downsamples each driver's data to max_points (default 5000) if data exceeds that.
    Always includes first and last data points for each driver.
    """
    # Get all telemetry_ids and driver_ids for the stage
    meta_sql = text("""
        SELECT 
            CAST(telemetry_id AS VARCHAR) as telemetry_id,
            CAST(driver_id AS VARCHAR) as driver_id
        FROM meta_stage_driver
        WHERE CAST(stage_id AS VARCHAR) = :stage_id
    """).bindparams(stage_id=stage_id)
    
    telemetry_rows = session.exec(meta_sql).mappings().all()
    
    if not telemetry_rows:
        raise HTTPException(
            status_code=404, 
            detail=f"Stage {stage_id} not found or has no telemetry data"
        )
    
    print(f"Found {len(telemetry_rows)} drivers in stage {stage_id}")
    
    drivers_data = []
    
    # Process each driver's telemetry
    for row in telemetry_rows:
        tel_id = row['telemetry_id']
        driver_id = row['driver_id']
        
        print(f"\nProcessing driver {driver_id} with telemetry {tel_id}")
        
        # Get total count for this telemetry
        count_query = """
            SELECT COUNT(*) as total
            FROM stagedriver_data
            WHERE telemetry_id = :telemetry_id
        """
        count_sql = text(count_query).bindparams(telemetry_id=tel_id)
        count_result = session.exec(count_sql).mappings().first()
        total_rows = count_result['total'] if count_result else 0
        
        print(f"  Total data points: {total_rows}")
        
        if total_rows == 0:
            continue
        
        # Determine if we need to downsample
        if total_rows > max_points:
            # Calculate step size for downsampling (reserve 2 points for first and last)
            step = int(total_rows / (max_points - 2))
            print(f"  Downsampling: Taking every {step}th row to get ~{max_points} points")
            
            # Use row_number to downsample evenly, always including first and last
            base_query = f"""
                WITH numbered_rows AS (
                    SELECT 
                        telemetry_id,
                        time,
                        accx_g,
                        accy_g,
                        accz_g,
                        elapsed_time_s,
                        m_gyro_off_dps,
                        p_f_brake_bar,
                        p_r_brake_bar,
                        pps_100_pct,
                        rpm,
                        sy_ac_s_vehicle_kph,
                        sy_x_dist_stage_km,
                        x_brake_mc_hand_mm,
                        x_gear_pos,
                        x_steer_angle_deg,
                        p_f_brake_bar_norm,
                        pss_norm,
                        handbrake_norm,
                        ROW_NUMBER() OVER (ORDER BY time ASC) as rn
                    FROM stagedriver_data
                    WHERE telemetry_id = :telemetry_id
                ),
                total_count AS (
                    SELECT MAX(rn) as max_rn FROM numbered_rows
                )
                SELECT 
                    telemetry_id,
                    time,
                    accx_g,
                    accy_g,
                    accz_g,
                    elapsed_time_s,
                    m_gyro_off_dps,
                    p_f_brake_bar,
                    p_r_brake_bar,
                    pps_100_pct,
                    rpm,
                    sy_ac_s_vehicle_kph,
                    sy_x_dist_stage_km,
                    x_brake_mc_hand_mm,
                    x_gear_pos,
                    x_steer_angle_deg,
                    p_f_brake_bar_norm,
                    pss_norm,
                    handbrake_norm
                FROM numbered_rows, total_count
                WHERE rn = 1 
                   OR rn = total_count.max_rn 
                   OR MOD(CAST(rn AS INTEGER), {step}) = 0
                ORDER BY time ASC
            """
        else:
            # No downsampling needed
            print(f"  No downsampling needed ({total_rows} <= {max_points})")
            base_query = """
                SELECT 
                    telemetry_id,
                    time,
                    accx_g,
                    accy_g,
                    accz_g,
                    elapsed_time_s,
                    m_gyro_off_dps,
                    p_f_brake_bar,
                    p_r_brake_bar,
                    pps_100_pct,
                    rpm,
                    sy_ac_s_vehicle_kph,
                    sy_x_dist_stage_km,
                    x_brake_mc_hand_mm,
                    x_gear_pos,
                    x_steer_angle_deg,
                    p_f_brake_bar_norm,
                    pss_norm,
                    handbrake_norm
                FROM stagedriver_data
                WHERE telemetry_id = :telemetry_id
                ORDER BY time ASC
            """
        
        sql = text(base_query).bindparams(telemetry_id=tel_id)
        rows = session.exec(sql).mappings().all()
        
        if rows:
            data_points = [TelemetryDataPoint(**dict(r)) for r in rows]
            print(f"  Returning {len(rows)} data points (from {rows[0]['time']:.2f}s to {rows[-1]['time']:.2f}s)")
            
            drivers_data.append(StageDriverTelemetry(
                telemetry_id=tel_id,
                driver_id=driver_id,
                data_points=data_points,
                original_count=total_rows,
                returned_count=len(rows)
            ))
    
    if not drivers_data:
        raise HTTPException(
            status_code=404, 
            detail=f"No telemetry data found for stage {stage_id}"
        )
    
    return StageTelemetryResponse(
        stage_id=stage_id,
        drivers=drivers_data,
        total_drivers=len(drivers_data)
    )