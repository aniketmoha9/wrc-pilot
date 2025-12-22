import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List
from fastapi import APIRouter, HTTPException, Body
from sqlalchemy import text
from app.api.deps import SessionDep  
from app.utils.presto_helpers import normalize_map, normalize_array, to_dt, fmt_ts
from app.models import (Message, PollItem, PollOptionItem, PollListResponse, PollDetailResponse, PollVoteResponse, PollResultItem, 
                        PollResultsResponse, PollVoterItem, PollVoterListResponse, OptionVoterItem, OptionVoterListResponse)


router = APIRouter()


@router.get("/polls/", response_model=PollListResponse)
def list_polls(session: SessionDep):
    """Get list of all polls"""

    sql = text("""
        SELECT id, question, created_at, updated_at, expires_at
        FROM poll
        ORDER BY created_at DESC, id
    """)
    rows = session.exec(sql).mappings().all()
    return {
        "polls": [
            PollItem(
                id=r["id"],
                question=r["question"],
                created_at=r["created_at"],
                updated_at=r["updated_at"],
                expires_at=r["expires_at"],
            )
            for r in rows
        ]
    }


@router.get("/polls/{poll_id}", response_model=PollItem)
def get_poll(session: SessionDep, poll_id: uuid.UUID):
    """Get a specific poll by ID"""

    sql = text("""
        SELECT id, question, created_at, updated_at, expires_at
        FROM poll
        WHERE CAST(id AS VARCHAR) = :poll_id
        LIMIT 1
    """).bindparams(poll_id=str(poll_id))
    row = session.exec(sql).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Poll not found")

    return PollItem(
        id=row["id"],
        question=row["question"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        expires_at=row["expires_at"],
    )


@router.post("/polls/", response_model=PollDetailResponse)
def create_poll(
    session: SessionDep,
    question: str = Body(..., embed=True),
    options: List[str] = Body(..., embed=True),
):
    now = datetime.utcnow()
    expires = now + timedelta(days=7)
    poll_id = uuid.uuid4()

    poll_stmt = text("""
        INSERT INTO poll (id, question, created_at, updated_at, expires_at)
        VALUES (
            CAST(:id AS UUID),
            :question,
            CAST(:created_at AS TIMESTAMP),
            CAST(:updated_at AS TIMESTAMP),
            CAST(:expires_at AS TIMESTAMP)
        )
    """).bindparams(
        id=str(poll_id),
        question=question,
        created_at=fmt_ts(now),
        updated_at=fmt_ts(now),
        expires_at=fmt_ts(expires),
    )
    session.exec(poll_stmt)

    option_items: List[PollOptionItem] = []
    for opt_text in options:
        opt_id = uuid.uuid4()
        opt_stmt = text("""
            INSERT INTO poll_option (id, text, poll_id)
            VALUES (CAST(:id AS UUID), :text, CAST(:poll_id AS UUID))
        """).bindparams(
            id=str(opt_id),
            text=opt_text,
            poll_id=str(poll_id),
        )
        session.exec(opt_stmt)
        option_items.append(PollOptionItem(id=opt_id, text=opt_text))

    session.commit()

    poll_row = session.exec(text("""
        SELECT id, question, created_at, updated_at, expires_at
        FROM poll
        WHERE CAST(id AS VARCHAR) = :poll_id
        LIMIT 1
    """).bindparams(poll_id=str(poll_id))).mappings().first()

    return PollDetailResponse(
        poll=PollItem(
            id=poll_row["id"],
            question=poll_row["question"],
            created_at=poll_row["created_at"],
            updated_at=poll_row["updated_at"],
            expires_at=poll_row["expires_at"],
        ),
        options=option_items
    )


@router.delete("/polls/{poll_id}", response_model=Message)
def delete_poll(session: SessionDep, poll_id: uuid.UUID):
    """Delete a poll"""

    del_votes = text("""
        DELETE FROM poll_vote
        WHERE CAST(option_id AS VARCHAR) IN (
            SELECT CAST(id AS VARCHAR) FROM poll_option
            WHERE CAST(poll_id AS VARCHAR) = :poll_id
        )
    """).bindparams(poll_id=str(poll_id))
    session.exec(del_votes)

    # Delete options
    del_opts = text("""
        DELETE FROM poll_option
        WHERE CAST(poll_id AS VARCHAR) = :poll_id
    """).bindparams(poll_id=str(poll_id))
    session.exec(del_opts)

    # Delete poll
    del_poll = text("""
        DELETE FROM poll
        WHERE CAST(id AS VARCHAR) = :poll_id
    """).bindparams(poll_id=str(poll_id))
    session.exec(del_poll)

    session.commit()
    return Message(message = "Poll deleted")


@router.get("/polls/{poll_id}/options/", response_model=List[PollOptionItem])
def get_poll_options(session: SessionDep, poll_id: uuid.UUID):
    """Get all options for a given poll"""

    chk = text("""
        SELECT 1 FROM poll WHERE CAST(id AS VARCHAR) = :poll_id LIMIT 1
    """).bindparams(poll_id=str(poll_id))
    if not session.exec(chk).first():
        raise HTTPException(status_code=404, detail="Poll not found")

    sql = text("""
        SELECT id, text
        FROM poll_option
        WHERE CAST(poll_id AS VARCHAR) = :poll_id
        ORDER BY text
    """).bindparams(poll_id=str(poll_id))

    rows = session.exec(sql).mappings().all()
    return [PollOptionItem(id=r["id"], text=r["text"]) for r in rows]


@router.post("/polls/{poll_id}/vote/", response_model=PollVoteResponse)
def vote_poll(
    session: SessionDep,
    poll_id: uuid.UUID,
    user_id: uuid.UUID,
    option_id: uuid.UUID,
):
    """Insert or update a vote for a poll option (last vote counts)"""

    poll_sql = text("""
        SELECT id, question, expires_at
        FROM poll
        WHERE CAST(id AS VARCHAR) = :poll_id
        LIMIT 1
    """).bindparams(poll_id=str(poll_id))
    poll = session.exec(poll_sql).mappings().first()
    if not poll:
        raise HTTPException(status_code=404, detail="Poll not found")

    if datetime.utcnow() > to_dt(poll["expires_at"]):
        raise HTTPException(status_code=400, detail="Poll has expired")

    # Validate option belongs to this poll
    opt_sql = text("""
        SELECT id, text
        FROM poll_option
        WHERE CAST(id AS VARCHAR) = :option_id
          AND CAST(poll_id AS VARCHAR) = :poll_id
        LIMIT 1
    """).bindparams(option_id=str(option_id), poll_id=str(poll_id))
    opt = session.exec(opt_sql).mappings().first()
    if not opt:
        raise HTTPException(status_code=400, detail="Invalid option for this poll")

    # Remove any existing vote(s) by this user for this poll (last vote counts)
    del_old = text("""
        DELETE FROM poll_vote
        WHERE CAST(user_id AS VARCHAR) = :user_id
          AND CAST(option_id AS VARCHAR) IN (
              SELECT CAST(id AS VARCHAR) FROM poll_option
              WHERE CAST(poll_id AS VARCHAR) = :poll_id
          )
    """).bindparams(user_id=str(user_id), poll_id=str(poll_id))
    session.exec(del_old)

    # Insert new vote
    vote_id = uuid.uuid4()
    now = datetime.utcnow()
    ins_vote = text("""
        INSERT INTO poll_vote (id, created_at, user_id, option_id)
        VALUES (
            CAST(:id AS UUID),
            CAST(:created_at AS TIMESTAMP),
            CAST(:user_id AS UUID),
            CAST(:option_id AS UUID)
        )
    """).bindparams(
        id=str(vote_id),
        created_at=fmt_ts(now),
        user_id=str(user_id),
        option_id=str(option_id),
    )
    session.exec(ins_vote)
    session.commit()
    return PollVoteResponse(message="Vote recorded", option_id=str(option_id), vote_id=str(vote_id))


@router.get("/polls/{poll_id}/results/", response_model=PollResultsResponse)
def get_poll_results(session: SessionDep, poll_id: uuid.UUID):
    """Get vote counts for each option in a poll (only last vote per user counts)"""

    # Verify poll exists
    chk = text("""
        SELECT question, expires_at
        FROM poll
        WHERE CAST(id AS VARCHAR) = :poll_id
        LIMIT 1
    """).bindparams(poll_id=str(poll_id))
    poll = session.exec(chk).mappings().first()
    if not poll:
        raise HTTPException(status_code=404, detail="Poll not found")

    # Last vote per (user, poll) using window function
    sql = text("""
        WITH votes AS (
            SELECT
                v.*,
                row_number() OVER (
                    PARTITION BY v.user_id, o.poll_id
                    ORDER BY v.created_at DESC, v.id
                ) AS rn
            FROM poll_vote v
            JOIN poll_option o ON o.id = v.option_id
            WHERE CAST(o.poll_id AS VARCHAR) = :poll_id
        ),
        latest AS (
            SELECT * FROM votes WHERE rn = 1
        )
        SELECT
            o.id AS option_id,
            o.text AS option_text,
            count(l.id) AS votes
        FROM poll_option o
        LEFT JOIN latest l ON l.option_id = o.id
        WHERE CAST(o.poll_id AS VARCHAR) = :poll_id
        GROUP BY o.id, o.text
        ORDER BY votes DESC, option_text
    """).bindparams(poll_id=str(poll_id))

    rows = session.exec(sql).mappings().all()
    return PollResultsResponse(
        poll=poll["question"],
        expires_at=poll["expires_at"],
        results=[
            PollResultItem(
                option_id=r["option_id"],
                option_text=r["option_text"],
                votes=int(r["votes"])
            )
            for r in rows
        ]
    )


@router.get("/polls/{poll_id}/voters/", response_model=PollVoterListResponse)
def get_poll_voters(session: SessionDep, poll_id: uuid.UUID):
    """Get all users who voted in a poll (with their chosen option)"""

    # Verify poll exists
    chk = text("""
        SELECT question
        FROM poll
        WHERE CAST(id AS VARCHAR) = :poll_id
        LIMIT 1
    """).bindparams(poll_id=str(poll_id))
    poll = session.exec(chk).mappings().first()
    if not poll:
        raise HTTPException(status_code=404, detail="Poll not found")

    sql = text("""
        WITH votes AS (
            SELECT
                v.*,
                row_number() OVER (
                    PARTITION BY v.user_id, o.poll_id
                    ORDER BY v.created_at DESC, v.id
                ) AS rn
            FROM poll_vote v
            JOIN poll_option o ON o.id = v.option_id
            WHERE CAST(o.poll_id AS VARCHAR) = :poll_id
        ),
        latest AS (SELECT * FROM votes WHERE rn = 1)
        SELECT
            l.id AS vote_id,
            u.id AS user_id,
            u.full_name AS user_name,
            u.email AS user_email,
            o.id AS option_id,
            o.text AS option_text,
            l.created_at AS voted_at
        FROM latest l
        JOIN users u ON u.id = l.user_id
        JOIN poll_option o ON o.id = l.option_id
        ORDER BY voted_at DESC, user_name
    """).bindparams(poll_id=str(poll_id))

    rows = session.exec(sql).mappings().all()
    return PollVoterListResponse(
        poll=poll["question"],
        total_voters=len(rows), 
        voters=[
            PollVoterItem(
                vote_id=r["vote_id"],
                user_id=r["user_id"],
                user_name=r.get("user_name"),
                user_email=r.get("user_email"),
                option_id=r["option_id"],
                option_text=r["option_text"],
                voted_at=r["voted_at"]
            )
            for r in rows
        ]
    )


@router.get("/polls/{poll_id}/options/{option_id}/voters/", response_model=OptionVoterListResponse)
def get_option_voters(session: SessionDep, poll_id: uuid.UUID, option_id: uuid.UUID):
    """Get all users who voted for a specific option in a poll"""

    opt_chk = text("""
        SELECT text FROM poll_option
        WHERE CAST(id AS VARCHAR) = :option_id
          AND CAST(poll_id AS VARCHAR) = :poll_id
        LIMIT 1
    """).bindparams(option_id=str(option_id), poll_id=str(poll_id))
    opt = session.exec(opt_chk).mappings().first()
    if not opt:
        raise HTTPException(status_code=404, detail="Option not found for this poll")

    sql = text("""
        SELECT
            v.id AS vote_id,
            u.id AS user_id,
            u.full_name AS user_name,
            u.email AS user_email,
            v.created_at AS voted_at
        FROM poll_vote v
        JOIN users u ON u.id = v.user_id
        WHERE CAST(v.option_id AS VARCHAR) = :option_id
        ORDER BY voted_at DESC, user_name
    """).bindparams(option_id=str(option_id))

    rows = session.exec(sql).mappings().all()
    return OptionVoterListResponse(
        option=opt["text"],
        total_voters=len(rows),
        users=[
            OptionVoterItem(
                vote_id=r["vote_id"],
                user_id=r["user_id"],
                user_name=r.get("user_name"),
                user_email=r.get("user_email"),
                voted_at=r["voted_at"]
            ) 
            for r in rows
        ]
    )
    