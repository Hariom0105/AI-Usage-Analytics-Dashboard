from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..dependencies import get_db, get_current_user


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


# =========================================================
# DATE RANGE
# =========================================================

def get_date_range(days: int):
    """
    Returns UTC start and end datetime.

    Example:
    days = 7
    start = 7 days ago
    end   = current time
    """

    end = datetime.now(timezone.utc).replace(tzinfo=None)
    start = end - timedelta(days=days)

    return start, end


# =========================================================
# 1. SUMMARY
# =========================================================

@router.get("/summary")
def get_summary(
    days: int = Query(7, enum=[7, 30, 90]),
    model_id: int | None = None,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user)
):
    start_date, end_date = get_date_range(days)

    query = text("""
        SELECT
            COUNT(*) AS total_requests,

            COALESCE(
                SUM(COALESCE(ue.prompt_tokens, 0)),
                0
            ) AS prompt_tokens,

            COALESCE(
                SUM(COALESCE(ue.completion_tokens, 0)),
                0
            ) AS completion_tokens,

            COALESCE(
                SUM(
                    (
                        COALESCE(ue.prompt_tokens, 0)
                        * mp.input_price_per_1m
                        / 1000000.0
                    )
                    +
                    (
                        COALESCE(ue.completion_tokens, 0)
                        * mp.output_price_per_1m
                        / 1000000.0
                    )
                ),
                0
            ) AS total_cost,

            COALESCE(
                100.0 *
                COUNT(*) FILTER (
                    WHERE ue.status = 'error'
                )
                / NULLIF(COUNT(*), 0),
                0
            ) AS error_rate

        FROM usage_events ue

        JOIN models m
            ON m.id = ue.model_id

        JOIN LATERAL (
            SELECT
                p.input_price_per_1m,
                p.output_price_per_1m
            FROM model_prices p

            WHERE p.model_id = ue.model_id

              AND p.effective_from <= ue.timestamp

              AND (
                    p.effective_to IS NULL
                    OR ue.timestamp < p.effective_to
                  )

            ORDER BY p.effective_from DESC

            LIMIT 1

        ) mp ON TRUE

        WHERE ue.user_id = :user_id

          AND ue.timestamp >= :start_date

          AND ue.timestamp < :end_date

          AND (
                CAST(:model_id AS INTEGER) IS NULL
                OR ue.model_id = CAST(:model_id AS INTEGER)
              )
    """)

    result = db.execute(
        query,
        {
            "user_id": current_user_id,
            "start_date": start_date,
            "end_date": end_date,
            "model_id": model_id
        }
    ).mappings().one()

    prompt_tokens = int(result["prompt_tokens"] or 0)
    completion_tokens = int(result["completion_tokens"] or 0)

    return {
        "total_requests": int(result["total_requests"] or 0),

        "prompt_tokens": prompt_tokens,

        "completion_tokens": completion_tokens,

        "total_tokens": (
            prompt_tokens + completion_tokens
        ),

        "total_cost": round(
            float(result["total_cost"] or 0),
            6
        ),

        "error_rate": round(
            float(result["error_rate"] or 0),
            2
        )
    }


# =========================================================
# 2. TIME SERIES
# =========================================================

@router.get("/timeseries")
def get_timeseries(
    days: int = Query(7, enum=[7, 30, 90]),
    model_id: int | None = None,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user)
):
    start_date, end_date = get_date_range(days)

    # For the current requirement we use daily buckets.
    # 7, 30 and 90 day ranges are all meaningful at daily level.
    bucket = "day"

    query = text(f"""
        WITH time_buckets AS (

            SELECT generate_series(
                date_trunc('{bucket}', :start_date),
                date_trunc('{bucket}', :end_date),
                interval '1 day'
            ) AS bucket
        ),

        usage AS (

            SELECT
                date_trunc(
                    '{bucket}',
                    ue.timestamp
                ) AS bucket,

                COALESCE(
                    SUM(
                        COALESCE(ue.prompt_tokens, 0)
                        +
                        COALESCE(ue.completion_tokens, 0)
                    ),
                    0
                ) AS tokens

            FROM usage_events ue

            WHERE ue.user_id = :user_id

              AND ue.timestamp >= :start_date

              AND ue.timestamp < :end_date

              AND (
                    CAST(:model_id AS INTEGER) IS NULL
                    OR ue.model_id = CAST(:model_id AS INTEGER)
                  )

            GROUP BY
                date_trunc(
                    '{bucket}',
                    ue.timestamp
                )
        )

        SELECT
            tb.bucket,

            COALESCE(
                u.tokens,
                0
            ) AS tokens

        FROM time_buckets tb

        LEFT JOIN usage u
            ON u.bucket = tb.bucket

        ORDER BY tb.bucket
    """)

    rows = db.execute(
        query,
        {
            "user_id": current_user_id,
            "start_date": start_date,
            "end_date": end_date,
            "model_id": model_id
        }
    ).mappings().all()

    return [
        {
            "timestamp": row["bucket"],
            "tokens": int(row["tokens"] or 0)
        }
        for row in rows
    ]


# =========================================================
# 3. BREAKDOWN BY MODEL
# =========================================================

@router.get("/breakdown")
def get_breakdown(
    days: int = Query(7, enum=[7, 30, 90]),
    model_id: int | None = None,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user)
):
    start_date, end_date = get_date_range(days)

    query = text("""
        SELECT
            m.id AS model_id,

            m.name AS model_name,

            m.provider,

            COUNT(*) AS requests,

            COALESCE(
                SUM(
                    COALESCE(
                        ue.prompt_tokens,
                        0
                    )
                ),
                0
            ) AS prompt_tokens,

            COALESCE(
                SUM(
                    COALESCE(
                        ue.completion_tokens,
                        0
                    )
                ),
                0
            ) AS completion_tokens,

            COALESCE(
                SUM(
                    (
                        COALESCE(
                            ue.prompt_tokens,
                            0
                        )
                        * mp.input_price_per_1m
                        / 1000000.0
                    )
                    +
                    (
                        COALESCE(
                            ue.completion_tokens,
                            0
                        )
                        * mp.output_price_per_1m
                        / 1000000.0
                    )
                ),
                0
            ) AS cost

        FROM usage_events ue

        JOIN models m
            ON m.id = ue.model_id

        JOIN LATERAL (
            SELECT
                p.input_price_per_1m,
                p.output_price_per_1m

            FROM model_prices p

            WHERE p.model_id = ue.model_id

              AND p.effective_from <= ue.timestamp

              AND (
                    p.effective_to IS NULL
                    OR ue.timestamp < p.effective_to
                  )

            ORDER BY p.effective_from DESC

            LIMIT 1

        ) mp ON TRUE

        WHERE ue.user_id = :user_id

          AND ue.timestamp >= :start_date

          AND ue.timestamp < :end_date

          AND (
                CAST(:model_id AS INTEGER) IS NULL
                OR ue.model_id = CAST(:model_id AS INTEGER)
              )

        GROUP BY
            m.id,
            m.name,
            m.provider

        ORDER BY cost DESC
    """)

    rows = db.execute(
        query,
        {
            "user_id": current_user_id,
            "start_date": start_date,
            "end_date": end_date,
            "model_id": model_id
        }
    ).mappings().all()

    return [
        {
            "model_id": row["model_id"],

            "model": row["model_name"],

            "provider": row["provider"],

            "requests": int(
                row["requests"] or 0
            ),

            "prompt_tokens": int(
                row["prompt_tokens"] or 0
            ),

            "completion_tokens": int(
                row["completion_tokens"] or 0
            ),

            "total_tokens": (
                int(row["prompt_tokens"] or 0)
                +
                int(row["completion_tokens"] or 0)
            ),

            "cost": round(
                float(row["cost"] or 0),
                6
            )
        }
        for row in rows
    ]


# =========================================================
# 4. ACTIVITY LOG
# =========================================================

@router.get("/activity")
def get_activity(
    days: int = Query(7, enum=[7, 30, 90]),
    model_id: int | None = None,
    status: str | None = None,
    limit: int = Query(
        50,
        ge=1,
        le=100
    ),
    cursor: int | None = None,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user)
):
    start_date, end_date = get_date_range(days)

    query = text("""
        SELECT
            ue.id,

            ue.event_id,

            ue.timestamp,

            ue.status,

            ue.prompt_tokens,

            ue.completion_tokens,

            m.name AS model

        FROM usage_events ue

        JOIN models m
            ON m.id = ue.model_id

        WHERE ue.user_id = :user_id

          AND ue.timestamp >= :start_date

          AND ue.timestamp < :end_date

          AND (
                CAST(:model_id AS INTEGER) IS NULL
                OR ue.model_id = CAST(:model_id AS INTEGER)
              )

          AND (
                CAST(:status AS VARCHAR) IS NULL
                OR ue.status = CAST(:status AS VARCHAR)
              )

          AND (
                CAST(:cursor AS INTEGER) IS NULL
                OR ue.id < CAST(:cursor AS INTEGER)
              )

        ORDER BY ue.id DESC

        LIMIT :limit
    """)

    rows = db.execute(
        query,
        {
            "user_id": current_user_id,
            "start_date": start_date,
            "end_date": end_date,
            "model_id": model_id,
            "status": status,
            "cursor": cursor,
            "limit": limit
        }
    ).mappings().all()

    next_cursor = (
        rows[-1]["id"]
        if rows
        else None
    )

    return {
        "items": [
            {
                "id": row["id"],

                "event_id": row["event_id"],

                "timestamp": row["timestamp"],

                "status": row["status"],

                "model": row["model"],

                "prompt_tokens": (
                    row["prompt_tokens"]
                ),

                "completion_tokens": (
                    row["completion_tokens"]
                ),

                "total_tokens": (
                    (row["prompt_tokens"] or 0)
                    +
                    (row["completion_tokens"] or 0)
                )
            }

            for row in rows
        ],

        "next_cursor": next_cursor
    }