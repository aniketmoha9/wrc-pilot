import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import text
from app.api.deps import SessionDep
from app.utils.presto_helpers import normalize_map, normalize_track_data, normalize_array, to_dt, fmt_ts
from app.models import StageBase, StageItem, StageListResponse, DriverItem, DriverListResponse, CarItem, CarListResponse


router = APIRouter()


@router.get("/stages/all", response_model=List[StageBase])
def get_stages_id_and_name(session: SessionDep):
    """Get list of all stages"""

    sql = text("""
        SELECT id, name, created_at
        FROM stage
        ORDER BY created_at DESC, id
    """)
    rows = session.exec(sql).mappings().all()
    stage_items = [
        StageBase(
            id=r["id"],
            name=r["name"]
        )
        for r in rows
    ]
    return stage_items


@router.get("/stages/", response_model=StageListResponse)
def get_stages(session: SessionDep):
    """Get list of all stages"""

    sql = text("""
        SELECT id, name, meta_data, track_data, roi_segmentation, created_at, updated_at
        FROM stage
        ORDER BY created_at DESC, id
    """)
    rows = session.exec(sql).mappings().all()
    stage_items = [
        StageItem(
            id=r["id"],
            name=r["name"],
            meta_data=normalize_map(r.get("meta_data")),
            track_data=normalize_track_data(r.get("track_data")),
            roi_segmentation=normalize_map(r.get("roi_segmentation")),
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
        for r in rows
    ]
    return {"stages": stage_items}


@router.get("/stages/{stage_id}", response_model=StageItem)
def get_stage_by_id(session: SessionDep, stage_id: uuid.UUID):
    """Get details of a stage by ID"""

    sql = text("""
        SELECT id, name, meta_data, track_data, roi_segmentation, created_at, updated_at
        FROM stage
        WHERE CAST(id AS VARCHAR) = :stage_id
        LIMIT 1
    """).bindparams(stage_id=str(stage_id))

    row = session.exec(sql).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Stage not found")

    return StageItem(
        id=row["id"],
        name=row["name"],
        meta_data=normalize_map(row.get("meta_data")),
        track_data=normalize_track_data(row.get("track_data")),
        roi_segmentation=normalize_map(row.get("roi_segmentation")),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


@router.get("/stages/rally/{rally_id}", response_model=StageListResponse)
def get_stages_by_rally(session: SessionDep, rally_id: uuid.UUID):
    """Get all stages belonging to a specific rally"""

    sql = text("""
        SELECT DISTINCT s.id, s.name, s.meta_data, s.track_data, s.roi_segmentation, s.created_at, s.updated_at, s.rally_id AS rally_id
        FROM stage s
        WHERE CAST(s.rally_id AS VARCHAR) = :rally_id
        ORDER BY s.created_at DESC, s.id
    """).bindparams(rally_id=str(rally_id))

    rows = session.exec(sql).mappings().all()
    if not rows:
        raise HTTPException(
            status_code=404, detail="No stages found for this rally")

    stage_items = [
        StageItem(
            id=r["id"],
            name=r["name"],
            meta_data=normalize_map(r.get("meta_data")),
            track_data=normalize_track_data(r.get("track_data")),
            roi_segmentation=normalize_map(r.get("roi_segmentation")),
            created_at=r["created_at"],
            updated_at=r["updated_at"],
            rally_id=r["rally_id"],  # from meta_stage_driver
        )
        for r in rows
    ]
    return {"stages": stage_items}


@router.get("/stages/{stage_id}/drivers", response_model=DriverListResponse)
def get_drivers_in_stage(session: SessionDep, stage_id: uuid.UUID):
    """Get all drivers who participated in a stage"""

    sql = text("""
        SELECT DISTINCT
            d.id,
            d.full_name,
            d.image_url,
            d.overall_driving_styles,
            d.meta_data,
            d.created_at,
            d.updated_at
        FROM meta_stage_driver msd
        JOIN driver d ON d.id = msd.driver_id
        WHERE CAST(msd.stage_id AS VARCHAR) = :stage_id
        ORDER BY d.created_at DESC, d.id
    """).bindparams(stage_id=str(stage_id))

    rows = session.exec(sql).mappings().all()
    driver_items = [
        DriverItem(
            id=r["id"],
            full_name=r["full_name"],
            image_url=r.get("image_url"),
            overall_driving_styles=normalize_map(
                r.get("overall_driving_styles")),
            meta_data=normalize_map(r.get("meta_data")),
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
        for r in rows
    ]
    return {"drivers": driver_items}


@router.get("/stages/{stage_id}/cars", response_model=CarListResponse)
def get_cars_in_stage(session: SessionDep, stage_id: uuid.UUID):
    """Get all cars used in a stage"""

    sql = text("""
        SELECT DISTINCT
            c.id,
            c.name,
            c.meta_data,
            c.created_at,
            c.updated_at
        FROM meta_stage_driver msd
        JOIN car c ON c.id = msd.car_id
        WHERE CAST(msd.stage_id AS VARCHAR) = :stage_id
        ORDER BY c.created_at DESC, c.id
    """).bindparams(stage_id=str(stage_id))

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
