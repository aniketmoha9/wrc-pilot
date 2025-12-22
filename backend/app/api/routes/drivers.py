import uuid
import json
from typing import Any, Dict, List
from sqlalchemy import text
from fastapi import APIRouter, HTTPException, Path, status
from app.api.deps import SessionDep
from app.utils.presto_helpers import normalize_map, normalize_array, to_dt, fmt_ts, process_driving_styles, process_highlight_styles
from app.models import DriverItem, DriverListResponse, CarItem, CarListResponse, DriverSeasonResponse, DriverRallyResponse, DriverStageResponse


router = APIRouter()


@router.get("/drivers/", response_model=DriverListResponse)
def get_drivers(session: SessionDep):
    """Get list of drivers"""

    sql = text("""
        SELECT id, full_name, image_url, overall_driving_styles, meta_data, created_at, updated_at
        FROM driver
        ORDER BY created_at DESC, id
    """)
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


@router.get("/drivers/{driver_id}", response_model=DriverItem)
def get_driver_by_id(session: SessionDep, driver_id: uuid.UUID):
    """Get driver by ID"""

    sql = text("""
        SELECT id, full_name, image_url, overall_driving_styles, meta_data, created_at, updated_at
        FROM driver
        WHERE CAST(id AS VARCHAR) = :driver_id
        LIMIT 1
    """).bindparams(driver_id=str(driver_id))

    row = session.exec(sql).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Driver not found")
    return DriverItem(
        id=row["id"],
        full_name=row["full_name"],
        image_url=row.get("image_url"),
        overall_driving_styles=normalize_map(
            row.get("overall_driving_styles")),
        meta_data=normalize_map(row.get("meta_data")),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


@router.get("/drivers/{driver_id}/cars", response_model=CarListResponse)
def get_cars_for_driver(session: SessionDep, driver_id: uuid.UUID):
    """Get all cars assigned to a driver"""

    chk_sql = text("""
        SELECT 1
        FROM driver
        WHERE CAST(id AS VARCHAR) = :driver_id
        LIMIT 1
    """).bindparams(driver_id=str(driver_id))
    if not session.exec(chk_sql).first():
        raise HTTPException(status_code=404, detail="Driver not found")

    sql = text("""
        SELECT DISTINCT c.id, c.name, c.meta_data, c.created_at, c.updated_at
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


@router.get("/drivers/rally/{rally_id}", response_model=DriverListResponse)
def get_drivers_by_rally(session: SessionDep, rally_id: uuid.UUID):
    """Get all unique drivers participating in a specific rally"""

    sql = text("""
        SELECT DISTINCT d.id, d.full_name, d.image_url, d.overall_driving_styles, d.meta_data, d.created_at, d.updated_at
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


@router.get("/analysis/driver/{driver_id}", response_model=DriverSeasonResponse)
def get_driver_analysis(
    session: SessionDep,
    driver_id: uuid.UUID = Path(..., description="Driver ID")
):
    """Get driver overall analysis for a specific season"""

    query = """
        SELECT DISTINCT
            d.id as driver_id,
            d.full_name as driver_name,
            d.image_url as driver_image,
            d.overall_driving_styles as overall_driving_styles,
            d.meta_data as driver_meta_data
        FROM meta_stage_driver msd
        JOIN driver d ON d.id = msd.driver_id
        WHERE CAST(msd.driver_id AS VARCHAR) = :driver_id
    """

    params = {"driver_id": str(driver_id)}
    stmt = text(query).bindparams(**params)
    rows = session.exec(stmt).mappings().all()

    if not rows:
        raise HTTPException(
            status_code=404, detail="Driver season data not found")

    row = rows[0]
    meta_data = normalize_map(row.get("driver_meta_data"))
    meta_data = process_highlight_styles(meta_data)
    return DriverSeasonResponse(
        driver_id=row["driver_id"],
        driver_name=row["driver_name"],
        driver_image=row["driver_image"],
        overall_driving_styles=meta_data,
        meta_data=normalize_map(row.get("driver_meta_data"))
    )


@router.get("/analysis/driver/{driver_id}/rally/{rally_id}", response_model=DriverRallyResponse)
def get_driver_rally_analysis(
    session: SessionDep,
    driver_id: uuid.UUID = Path(..., description="Driver ID"),
    rally_id: uuid.UUID = Path(..., description="Rally ID")
):
    """Get driver analysis for a specific rally in a season"""

    query = """
        SELECT DISTINCT
            d.id as driver_id,
            d.full_name as driver_name,
            d.image_url as driver_image,
            d.overall_driving_styles as overall_driving_styles,
            d.meta_data as driver_meta_data,
            rsd.rally_specific_driving_styles_json as rally_specific_driving_styles
        FROM meta_stage_driver msd
        JOIN driver d ON d.id = msd.driver_id
        LEFT JOIN rally_specific_driving rsd ON rsd.id = msd.rally_specific_driving_id
        WHERE CAST(msd.rally_id AS VARCHAR) = :rally_id
            AND CAST(msd.driver_id AS VARCHAR) = :driver_id
    """

    params = {"rally_id": str(rally_id), "driver_id": str(driver_id)}
    stmt = text(query).bindparams(**params)
    rows = session.exec(stmt).mappings().all()

    if not rows:
        raise HTTPException(
            status_code=404, detail="Driver rally data not found")

    row = rows[0]
    meta_data = normalize_map(row.get("driver_meta_data"))
    meta_data = process_highlight_styles(meta_data)
    return DriverRallyResponse(
        rally_id=rally_id,
        driver_id=row["driver_id"],
        driver_name=row["driver_name"],
        driver_image=row["driver_image"],
        overall_driving_styles=normalize_map(
            row.get("overall_driving_styles")),
        meta_data=meta_data,
        rally_specific_driving_styles=normalize_map(
            row.get("rally_specific_driving_styles"))
    )


@router.get("/analysis/driver/{driver_id}/stage/{stage_id}", response_model=DriverStageResponse)
def get_driver_stage_analysis(
    session: SessionDep,
    driver_id: uuid.UUID = Path(..., description="Driver ID"),
    stage_id: uuid.UUID = Path(..., description="Stage ID")
):
    """Get driver analysis for a specific stage with ROI data"""

    query = """
        SELECT DISTINCT
            d.id as driver_id,
            d.full_name as driver_name,
            d.image_url as driver_image,
            d.overall_driving_styles as overall_driving_styles,
            d.meta_data as driver_meta_data,
            ssd.stagespecific_driving_styles_json as stage_specific_driving_styles,
            ssd.roi_class_specific_driving_styles_json as roi_specific_driving_styles
        FROM meta_stage_driver msd
        JOIN driver d ON d.id = msd.driver_id
        LEFT JOIN stage_specific_driving ssd ON ssd.id = msd.stage_specific_driving_id
        WHERE CAST(msd.stage_id AS VARCHAR) = :stage_id
            AND CAST(msd.driver_id AS VARCHAR) = :driver_id
    """

    params = {
        "stage_id": str(stage_id),
        "driver_id": str(driver_id)
    }
    stmt = text(query).bindparams(**params)
    rows = session.exec(stmt).mappings().all()

    if not rows:
        raise HTTPException(
            status_code=404, detail="Driver stage data not found")

    row = rows[0]
    meta_data = normalize_map(row.get("driver_meta_data"))
    meta_data = process_highlight_styles(meta_data)
    return DriverStageResponse(
        stage_id=stage_id,
        driver_id=row["driver_id"],
        driver_name=row["driver_name"],
        driver_image=row["driver_image"],
        overall_driving_styles=normalize_map(
            row.get("overall_driving_styles")),
        meta_data=meta_data,
        stage_specific_driving_styles=process_driving_styles(
            normalize_map(row.get("stage_specific_driving_styles"))),
        roi_specific_driving_styles=normalize_map(
            row.get("roi_specific_driving_styles"))
    )

# @router.get("/analysis/driver/{driver_id}/season/{season_id}", response_model=DriverSeasonResponse)
# def get_driver_season_analysis(
#     session: SessionDep,
#     driver_id: uuid.UUID = Path(..., description="Driver ID"),
#     season_id: uuid.UUID = Path(..., description="Season ID")
# ):
#     """Get driver overall analysis for a specific season"""

#     query = """
#         SELECT DISTINCT
#             s.id as season_id,
#             s.year as season_year,
#             d.id as driver_id,
#             d.full_name as driver_name,
#             d.image_url as driver_image,
#             d.overall_driving_styles as overall_driving_styles,
#             d.meta_data as driver_meta_data
#         FROM meta_stage_driver msd
#         JOIN season s ON s.id = msd.season_id
#         JOIN driver d ON d.id = msd.driver_id
#         WHERE CAST(s.id AS VARCHAR) = :season_id
#             AND CAST(msd.driver_id AS VARCHAR) = :driver_id
#     """

#     params = {"season_id": str(season_id), "driver_id": str(driver_id)}
#     stmt = text(query).bindparams(**params)
#     rows = session.exec(stmt).mappings().all()

#     if not rows:
#         raise HTTPException(status_code=404, detail="Driver season data not found")

#     row = rows[0]
#     return DriverSeasonResponse(
#         driver_id=row["driver_id"],
#         season_id=row["season_id"],
#         season_year=row["season_year"],
#         driver_name=row["driver_name"],
#         driver_image=row["driver_image"],
#         overall_driving_styles=normalize_map(row.get("overall_driving_styles")),
#         meta_data=normalize_map(row.get("driver_meta_data"))
#     )


# @router.get("/analysis/driver/{driver_id}/season/{season_id}/rally/{rally_id}", response_model=DriverRallyResponse)
# def get_driver_rally_analysis(
#     session: SessionDep,
#     driver_id: uuid.UUID = Path(..., description="Driver ID"),
#     season_id: uuid.UUID = Path(..., description="Season ID"),
#     rally_id: uuid.UUID = Path(..., description="Rally ID")
# ):
#     """Get driver analysis for a specific rally in a season"""

#     query = """
#         SELECT DISTINCT
#             s.id as season_id,
#             s.year as season_year,
#             d.id as driver_id,
#             d.full_name as driver_name,
#             d.image_url as driver_image,
#             d.overall_driving_styles as overall_driving_styles,
#             d.meta_data as driver_meta_data,
#             rsd.rally_specific_driving_styles_json as rally_specific_driving_styles
#         FROM meta_stage_driver msd
#         JOIN season s ON s.id = msd.season_id
#         JOIN driver d ON d.id = msd.driver_id
#         LEFT JOIN rally_specific_driving rsd ON rsd.id = msd.rally_specific_driving_id
#         WHERE CAST(s.id AS VARCHAR) = :season_id
#             AND CAST(msd.rally_id AS VARCHAR) = :rally_id
#             AND CAST(msd.driver_id AS VARCHAR) = :driver_id
#     """

#     params = {"season_id": str(season_id), "rally_id": str(rally_id), "driver_id": str(driver_id)}
#     stmt = text(query).bindparams(**params)
#     rows = session.exec(stmt).mappings().all()

#     if not rows:
#         raise HTTPException(status_code=404, detail="Driver rally data not found")

#     row = rows[0]
#     return DriverRallyResponse(
#         driver_id=row["driver_id"],
#         season_id=row["season_id"],
#         rally_id=rally_id,
#         season_year=row["season_year"],
#         driver_name=row["driver_name"],
#         driver_image=row["driver_image"],
#         overall_driving_styles=normalize_map(row.get("overall_driving_styles")),
#         meta_data=normalize_map(row.get("driver_meta_data")),
#         rally_specific_driving_styles=normalize_map(row.get("rally_specific_driving_styles"))
#     )


# @router.get("/analysis/driver/{driver_id}/season/{season_id}/rally/{rally_id}/stage/{stage_id}", response_model=DriverStageResponse)
# def get_driver_stage_analysis(
#     session: SessionDep,
#     driver_id: uuid.UUID = Path(..., description="Driver ID"),
#     season_id: uuid.UUID = Path(..., description="Season ID"),
#     rally_id: uuid.UUID = Path(..., description="Rally ID"),
#     stage_id: uuid.UUID = Path(..., description="Stage ID")
# ):
#     """Get driver analysis for a specific stage with ROI data"""

#     query = """
#         SELECT DISTINCT
#             s.id as season_id,
#             s.year as season_year,
#             d.id as driver_id,
#             d.full_name as driver_name,
#             d.image_url as driver_image,
#             d.overall_driving_styles as overall_driving_styles,
#             d.meta_data as driver_meta_data,
#             rsd.rally_specific_driving_styles_json as rally_specific_driving_styles,
#             ssd.stagespecific_driving_styles_json as stage_specific_driving_styles,
#             ssd.roi_class_specific_driving_styles_json as roi_specific_driving_styles
#         FROM meta_stage_driver msd
#         JOIN season s ON s.id = msd.season_id
#         JOIN driver d ON d.id = msd.driver_id
#         LEFT JOIN rally_specific_driving rsd ON rsd.id = msd.rally_specific_driving_id
#         LEFT JOIN stage_specific_driving ssd ON ssd.id = msd.stage_specific_driving_id
#         WHERE CAST(s.id AS VARCHAR) = :season_id
#             AND CAST(msd.rally_id AS VARCHAR) = :rally_id
#             AND CAST(msd.stage_id AS VARCHAR) = :stage_id
#             AND CAST(msd.driver_id AS VARCHAR) = :driver_id
#     """

#     params = {
#         "season_id": str(season_id),
#         "rally_id": str(rally_id),
#         "stage_id": str(stage_id),
#         "driver_id": str(driver_id)
#     }
#     stmt = text(query).bindparams(**params)
#     rows = session.exec(stmt).mappings().all()

#     if not rows:
#         raise HTTPException(status_code=404, detail="Driver stage data not found")

#     row = rows[0]
#     return DriverStageResponse(
#         driver_id=row["driver_id"],
#         season_id=row["season_id"],
#         rally_id=rally_id,
#         stage_id=stage_id,
#         season_year=row["season_year"],
#         driver_name=row["driver_name"],
#         driver_image=row["driver_image"],
#         overall_driving_styles=normalize_map(row.get("overall_driving_styles")),
#         meta_data=normalize_map(row.get("driver_meta_data")),
#         rally_specific_driving_styles=normalize_map(row.get("rally_specific_driving_styles")),
#         stage_specific_driving_styles=process_driving_styles(normalize_map(row.get("stage_specific_driving_styles"))),
#         roi_specific_driving_styles=normalize_map(row.get("roi_specific_driving_styles"))
#     )
