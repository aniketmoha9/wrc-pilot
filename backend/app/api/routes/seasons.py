import uuid
from sqlalchemy import text
from fastapi import APIRouter, HTTPException, status
from app.api.deps import SessionDep
from app.models import SeasonItem, SeasonListResponse


router = APIRouter()


@router.get("/seasons/", response_model=SeasonListResponse)
def get_seasons(session: SessionDep,):
    """
    Get list of all seasons.
    """
    sql = text("""
        SELECT
            id,
            year
        FROM season
        ORDER BY year DESC, id
    """)

    rows = session.exec(sql).mappings().all()
    return {"seasons": [SeasonItem(id=r["id"], year=r["year"]) for r in rows]}


@router.get("/seasons/{season_id}", response_model=SeasonItem)
def get_season_by_id(session: SessionDep, season_id: uuid.UUID):
    """
    Get specific season by ID.
    """
    sql = text("""
        SELECT
            id,
            year
        FROM season
        WHERE CAST(id AS VARCHAR) = :season_id
        LIMIT 1
    """).bindparams(season_id=str(season_id))

    row = session.exec(sql).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Season not found")

    return SeasonItem(id=row["id"], year=row["year"])