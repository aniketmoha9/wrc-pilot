import uuid
from typing import Any, Dict, List, DefaultDict
from collections import defaultdict
from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from app.api.deps import SessionDep 
from app.utils.presto_helpers import normalize_map, normalize_array, to_dt, fmt_ts
from app.models import CarItem, CarListResponse, StageWithCarsItem, StageWithCarsListResponse


router = APIRouter()


@router.get("/cars/", response_model=CarListResponse)
def get_cars(session: SessionDep):
    """Get all cars"""

    sql = text("""
        SELECT
            id,
            name,
            meta_data,
            created_at,
            updated_at
        FROM car
        ORDER BY created_at DESC, id
    """)
    rows = session.exec(sql).mappings().all()
    return {
        "cars":
        [
            CarItem(
                id=r["id"],
                name=r["name"],
                meta_data=normalize_map(r.get("meta_data")),
                created_at=r["created_at"],
                updated_at=r["updated_at"]
            )
            for r in rows
        ]
    }


@router.get("/cars/{car_id}", response_model=CarItem)
def get_car_by_id(session: SessionDep, car_id: uuid.UUID):
    """Get car by ID"""

    sql = text("""
        SELECT
            id,
            name,
            meta_data,
            created_at,
            updated_at
        FROM car
        WHERE CAST(id AS VARCHAR) = :car_id
        LIMIT 1
    """).bindparams(car_id=str(car_id))

    row = session.exec(sql).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Car not found")

    return CarItem(
        id = row["id"],
        name = row["name"],
        meta_data = normalize_map(row.get("meta_data")),
        created_at = row["created_at"],
        updated_at = row["updated_at"],
    )


@router.get("/cars/rally/{rally_id}", response_model=CarListResponse)
def get_cars_in_rally(session: SessionDep, rally_id: uuid.UUID):
    """Get all unique cars used in a specific rally"""

    race_chk = text("""
        SELECT 1 FROM rally
        WHERE CAST(id AS VARCHAR) = :rally_id
        LIMIT 1
    """).bindparams(rally_id=str(rally_id))
    if not session.exec(race_chk).first():
        raise HTTPException(status_code=404, detail="Rally not found")

    sql = text("""
        SELECT DISTINCT
            c.id,
            c.name,
            c.meta_data,
            c.created_at,
            c.updated_at
        FROM meta_stage_driver msd
        JOIN car c ON c.id = msd.car_id
        WHERE CAST(msd.rally_id AS VARCHAR) = :rally_id
        ORDER BY c.created_at DESC, c.id
    """).bindparams(rally_id=str(rally_id))

    rows = session.exec(sql).mappings().all()
    if not rows:
        raise HTTPException(status_code=404, detail="Rally or cars not found")
    return {
        "cars":
        [
            CarItem(
                id=r["id"],
                name=r["name"],
                meta_data=normalize_map(r.get("meta_data")),
                created_at=r["created_at"],
                updated_at=r["updated_at"]
            )
            for r in rows
        ]
    }


@router.get("/cars/stages/rallies/{rally_id}", response_model=StageWithCarsListResponse)
def get_cars_per_stage_in_rally(session: SessionDep, rally_id: uuid.UUID):
    """
    Get cars used in each stage of a rally.
    Returns a list of {stage_id, stage_name, cars:[...]}.
    Stages with no cars are included with empty 'cars'.
    """

    race_chk = text("""
        SELECT 1 FROM rally
        WHERE CAST(id AS VARCHAR) = :rally_id
        LIMIT 1
    """).bindparams(rally_id=str(rally_id))
    if not session.exec(race_chk).first():
        raise HTTPException(status_code=404, detail="Rally not found")

    sql = text("""
        SELECT
            s.id AS stage_id,
            s.name AS stage_name,
            c.id AS car_id,
            c.name AS car_name,
            c.meta_data AS car_meta,
            c.created_at AS car_created_at,
            c.updated_at AS car_updated_at
        FROM meta_stage_driver msd
        JOIN stage s ON s.id = msd.stage_id
        JOIN rally r ON r.id = msd.rally_id
        LEFT JOIN car c ON c.id = msd.car_id
        WHERE CAST(msd.rally_id AS VARCHAR) = :rally_id
        
        UNION ALL
        
        SELECT
            s.id AS stage_id,
            s.name AS stage_name,
            NULL AS car_id,
            NULL AS car_name,
            NULL AS car_meta,
            NULL AS car_created_at,
            NULL AS car_updated_at
        FROM stage s
        WHERE NOT EXISTS (
            SELECT 1 FROM meta_stage_driver msd2 
            WHERE msd2.stage_id = s.id AND CAST(msd2.rally_id AS VARCHAR) = :rally_id
        )
        
        ORDER BY stage_id, car_created_at DESC, car_id
    """).bindparams(rally_id=str(rally_id))

    rows = session.exec(sql).mappings().all()
    if not rows:
        raise HTTPException(status_code=404, detail="Rally or stages not found")

    # Build per-stage aggregation (deduplicate cars per stage)
    stage_map: Dict[str, Dict[str, Any]] = {}
    cars_seen_per_stage: DefaultDict[str, set] = defaultdict(set)

    for r in rows:
        sid = str(r["stage_id"])
        if sid not in stage_map:
            stage_map[sid] = {
                "stage_id": r["stage_id"],
                "stage_name": r["stage_name"],
                "cars": [],
            }

        car_id = r.get("car_id")
        if car_id is None:
            # stage exists but no cars for this row
            continue

        # Deduplicate car per stage
        if car_id in cars_seen_per_stage[sid]:
            continue

        stage_map[sid]["cars"].append({
            "id": r["car_id"],
            "name": r["car_name"],
            "meta_data": normalize_map(r.get("car_meta")),
            "created_at": r["car_created_at"],
            "updated_at": r["car_updated_at"]
        })
        cars_seen_per_stage[sid].add(car_id)

    # return list(stage_map.values())
    stages = [StageWithCarsItem(**stage) for stage in stage_map.values()]
    return StageWithCarsListResponse(stages=stages)


@router.get("/cars/driver/{driver_id}", response_model=CarListResponse)
def get_cars_by_driver(session: SessionDep, driver_id: uuid.UUID):
    """Get all cars for a specific driver"""

    chk = text("""
        SELECT 1 FROM driver
        WHERE CAST(id AS VARCHAR) = :driver_id
        LIMIT 1
    """).bindparams(driver_id=str(driver_id))
    if not session.exec(chk).first():
        raise HTTPException(status_code=404, detail="Driver not found")

    sql = text("""
        SELECT DISTINCT
            c.id,
            c.name,
            c.meta_data,
            c.created_at,
            c.updated_at
        FROM car c
        JOIN meta_stage_driver msd ON CAST(c.id AS VARCHAR) = CAST(msd.car_id AS VARCHAR)
        WHERE CAST(msd.driver_id AS VARCHAR) = :driver_id
        ORDER BY c.created_at DESC, c.id
    """).bindparams(driver_id=str(driver_id))

    rows = session.exec(sql).mappings().all()
    return {
        "cars":
        [
            CarItem(
                id=r["id"],
                name=r["name"],
                meta_data=normalize_map(r.get("meta_data")),
                created_at=r["created_at"],
                updated_at=r["updated_at"]
            )
            for r in rows
        ]
    }