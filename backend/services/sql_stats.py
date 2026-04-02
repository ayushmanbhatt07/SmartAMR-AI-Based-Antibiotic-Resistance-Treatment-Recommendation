# services/sql_stats.py
from sqlalchemy import text

from db.database import SessionLocal


def get_historical_stats(souches: str) -> str:
    db = SessionLocal()
    try:
        result = db.execute(
            text(
                """
                SELECT
                    COUNT(*) AS total,
                    SUM(CASE WHEN prediction = 'Resistant' THEN 1 ELSE 0 END) AS resistant,
                    SUM(CASE WHEN prediction = 'Susceptible' THEN 1 ELSE 0 END) AS susceptible
                FROM predictions
                WHERE LOWER(JSON_UNQUOTE(JSON_EXTRACT(input_data, '$.Souches'))) = LOWER(:souches)
                """
            ),
            {"souches": souches},
        ).fetchone()

        total = result.total or 0
        resistant = result.resistant or 0
        susceptible = result.susceptible or 0

        if total == 0:
            return (
                f"No historical cases for '{souches}' found in the local database yet. "
                f"Rely on retrieved guidelines only."
            )

        res_pct = round(resistant / total * 100, 1)
        sus_pct = round(susceptible / total * 100, 1)

        return (
            f"Local database ({total} recorded cases of {souches}): "
            f"{res_pct}% predicted Resistant, "
            f"{sus_pct}% predicted Susceptible."
        )

    except Exception as e:
        print(f"[SQL STATS ERROR] {e}")
        return "Local statistics temporarily unavailable."
    finally:
        db.close()