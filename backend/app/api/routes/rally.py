import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import text
from app.api.deps import SessionDep
from app.utils.presto_helpers import normalize_map, normalize_track_data, normalize_array, to_dt, fmt_ts
from app.models import RallyItem, RallyListResponse, StageWithRallyItem, StageListResponseWithRally, DriverItem, DriverListResponse


router = APIRouter()


@router.get("/rally/", response_model=RallyListResponse)
def get_rally(
    session: SessionDep,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    """
    Get list of rallies, optionally filter by date range.
    """
    clauses = []
    params: Dict[str, Any] = {}

    if start_date:
        clauses.append("created_at >= CAST(:start_dt AS TIMESTAMP)")
        params["start_dt"] = fmt_ts(start_date)
    if end_date:
        clauses.append("created_at <= CAST(:end_dt AS TIMESTAMP)")
        params["end_dt"] = fmt_ts(end_date)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

    sql = text(f"""
        SELECT id, name, status, meta_data, genai_summary, created_at, updated_at
        FROM rally
        {where_sql}
        ORDER BY created_at DESC, id
    """).bindparams(**params)

    rows = session.exec(sql).mappings().all()
    rally_items = [
        RallyItem(
            id=r["id"],
            name=r["name"],
            status=r["status"],
            genai_summary=r["genai_summary"],
            meta_data=normalize_map(r.get("meta_data")),
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
        for r in rows
    ]
    return {"rallies": rally_items}


@router.get("/rally/{rally_id}", response_model=RallyItem)
def get_rally_by_id(session: SessionDep, rally_id: uuid.UUID):
    """
    Get a specific rally by ID.
    """
    sql = text("""
        SELECT id, name, status, meta_data, genai_summary, created_at, updated_at
        FROM rally
        WHERE CAST(id AS VARCHAR) = :rally_id
        LIMIT 1
    """).bindparams(rally_id=str(rally_id))

    row = session.exec(sql).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="rally not found")

    return RallyItem(
        id=row["id"],
        name=row["name"],
        status=row["status"],
        genai_summary=row["genai_summary"],
        meta_data=normalize_map(row.get("meta_data")),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


@router.get("/rally/season/{season_id}", response_model=RallyListResponse)
def get_rallies_by_season(session: SessionDep, season_id: uuid.UUID):
    """
    Get rallies filtered by season_id.
    """
    sql = text("""
        SELECT DISTINCT r.id, r.name, r.status, r.genai_summary, r.meta_data, r.created_at, r.updated_at
        FROM rally r
        WHERE CAST(r.season_id AS VARCHAR) = :season_id
        ORDER BY r.created_at DESC, r.id
    """).bindparams(season_id=str(season_id))

    rows = session.exec(sql).mappings().all()
    if not rows:
        raise HTTPException(
            status_code=404, detail="No rallies found for this season")

    rally_items = [
        RallyItem(
            id=r["id"],
            name=r["name"],
            status=r["status"],
            genai_summary=r["genai_summary"],
            meta_data=normalize_map(r.get("meta_data")),
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
        for r in rows
    ]
    return {"rallies": rally_items}


@router.get("/rally/status/active", response_model=RallyListResponse)
def get_active_rally(session: SessionDep):
    """
    Get all active rally: status = active, running, in_progress
    """
    sql = text("""
        SELECT id, name, status, meta_data, created_at, updated_at
        FROM rally
        WHERE lower(status) IN ('active', 'running', 'in_progress')
        ORDER BY created_at DESC, id
    """)
    rows = session.exec(sql).mappings().all()
    rally_items = [
        RallyItem(
            id=r["id"],
            name=r["name"],
            status=r["status"],
            meta_data=normalize_map(r.get("meta_data")),
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
        for r in rows
    ]
    return {"rallies": rally_items}


@router.get("/rally/status/completed", response_model=RallyListResponse)
def get_completed_rally(session: SessionDep):
    """
    Get all completed rally: status = completed
    """
    sql = text("""
        SELECT id, name, status, meta_data, created_at, updated_at
        FROM rally
        WHERE lower(status) = 'completed'
        ORDER BY created_at DESC, id
    """)
    rows = session.exec(sql).mappings().all()
    rally_items = [
        RallyItem(
            id=r["id"],
            name=r["name"],
            status=r["status"],
            meta_data=normalize_map(r.get("meta_data")),
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
        for r in rows
    ]
    return {"rallies": rally_items}


@router.get("/rally/status/upcoming", response_model=RallyListResponse)
def get_upcoming_rally(session: SessionDep):
    """
    Get all upcoming rally: status = upcoming, scheduled
    """
    sql = text("""
        SELECT id, name, status, meta_data, created_at, updated_at
        FROM rally
        WHERE lower(status) IN ('upcoming', 'scheduled')
        ORDER BY created_at DESC, id
    """)
    rows = session.exec(sql).mappings().all()
    rally_items = [
        RallyItem(
            id=r["id"],
            name=r["name"],
            status=r["status"],
            meta_data=normalize_map(r.get("meta_data")),
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
        for r in rows
    ]
    return {"rallies": rally_items}


@router.get("/rally/{rally_id}/stages", response_model=StageListResponseWithRally)
def get_stages_for_rally(session: SessionDep, rally_id: uuid.UUID):
    """Get all stages for a rally."""

    chk = text("""
        SELECT 1
        FROM rally
        WHERE CAST(id AS VARCHAR) = :rally_id
        LIMIT 1
    """).bindparams(rally_id=str(rally_id))

    if not session.exec(chk).first():
        raise HTTPException(status_code=404, detail="rally not found")

    sql = text("""
        SELECT DISTINCT
            s.id,
            s.name,
            s.meta_data,
            s.track_data,
            s.roi_segmentation,
            s.created_at,
            s.updated_at,
            msd.rally_id AS rally_id
        FROM stage AS s
        JOIN meta_stage_driver AS msd
          ON CAST(msd.stage_id AS VARCHAR) = CAST(s.id AS VARCHAR)
        WHERE CAST(msd.rally_id AS VARCHAR) = :rally_id
        ORDER BY s.created_at DESC, s.id
    """).bindparams(rally_id=str(rally_id))

    rows = session.exec(sql).mappings().all()

    stage_items = [
        StageWithRallyItem(
            id=r["id"],
            name=r["name"],
            meta_data=normalize_map(r.get("meta_data")),
            track_data=normalize_map(r.get("track_data")),
            roi_segmentation=normalize_map(r.get("roi_segmentation")),
            created_at=r["created_at"],
            updated_at=r["updated_at"],
            rally_id=r["rally_id"],  # from meta_stage_driver
        )
        for r in rows
    ]
    return {"stages": stage_items}


@router.get("/rally/{rally_id}/drivers", response_model=DriverListResponse)
def get_drivers_for_rally(session: SessionDep, rally_id: uuid.UUID):
    """
    Get all unique drivers participating in a specific rally.
    """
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
        WHERE CAST(msd.rally_id AS VARCHAR) = :rally_id
        ORDER BY d.created_at DESC, d.id
    """).bindparams(rally_id=str(rally_id))

    rows = session.exec(sql).mappings().all()
    if not rows:
        raise HTTPException(
            status_code=404, detail="rally or drivers not found")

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
