import uuid
from datetime import datetime
from typing import Optional, Any, Dict, List
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy import text
from app.api.deps import SessionDep  
from app.utils.presto_helpers import normalize_array, fmt_ts
from app.models import NewsItem, NewsListResponse, NewsSummary


router = APIRouter()


@router.get("/news/", response_model=NewsListResponse)
def get_news(
    session: SessionDep,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    clauses = []
    params: Dict[str, Any] = {}

    if start_date:
        clauses.append("published_date >= CAST(:start_dt AS TIMESTAMP)")
        params["start_dt"] = fmt_ts(start_date)
    if end_date:
        clauses.append("published_date <= CAST(:end_dt AS TIMESTAMP)")
        params["end_dt"] = fmt_ts(end_date)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    sql = text(f"""
        SELECT
            id,
            title,
            content,
            image_url,
            tags,
            published_date
        FROM news
        {where_sql}
        ORDER BY published_date DESC, id
    """).bindparams(**params)

    rows = session.exec(sql).mappings().all()
    news_items = [
        NewsItem(
            id=r["id"],
            title=r["title"],
            content=r["content"],
            image_url=r["image_url"],
            tags=normalize_array(r.get("tags")),
            published_date=r["published_date"]
        )
        for r in rows
    ]
    return {"news": news_items}


@router.get("/news/{news_id}", response_model=NewsItem)
def get_news_by_id(session: SessionDep, news_id: uuid.UUID):
    sql = text("""
        SELECT
            id,
            title,
            content,
            image_url,
            tags,
            published_date
        FROM news
        WHERE CAST(id AS VARCHAR) = :news_id
        LIMIT 1
    """).bindparams(news_id=str(news_id))

    row = session.exec(sql).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="News not found")

    return NewsItem(
        id=row["id"],
        title=row["title"],
        content=row["content"],
        image_url=row["image_url"],
        tags=normalize_array(row.get("tags")),
        published_date=row["published_date"]
    )

@router.get("/news-digest", response_model=NewsSummary)
def get_news_digest(session: SessionDep):
    sql = text("""
        SELECT
            id, 
            genai_summary,
            tags,
            published_date
        FROM news_summary
        LIMIT 1
    """)

    row = session.exec(sql).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="News not found")

    return NewsSummary(
        id=row["id"],
        genai_summary=row["genai_summary"],
        tags=normalize_array(row.get("tags")),
        published_date=row["published_date"]
    )