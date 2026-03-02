"""CSV export endpoints.

GET /watchlist.csv — download watchlist as CSV
GET /state/{state}.csv — download state data as CSV
"""

from __future__ import annotations

import csv
import io

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from api.database import get_database

router = APIRouter()


def _dict_list_to_csv(data: list[dict]) -> str:
    """Convert a list of dicts to a CSV string."""
    if not data:
        return ""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=data[0].keys())
    writer.writeheader()
    writer.writerows(data)
    return output.getvalue()


@router.get("/watchlist.csv")
async def export_watchlist():
    """Download the full watchlist as CSV."""
    db = get_database()
    data = db.export_watchlist_csv()

    csv_content = _dict_list_to_csv(data)
    return StreamingResponse(
        io.BytesIO(csv_content.encode("utf-8")),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=medicaidlens_watchlist.csv"},
    )


@router.get("/state/{state_code}.csv")
async def export_state(state_code: str):
    """Download state provider data as CSV."""
    db = get_database()
    data = db.export_state_csv(state_code.upper())
    if not data:
        raise HTTPException(status_code=404, detail=f"No data for state {state_code}")

    csv_content = _dict_list_to_csv(data)
    return StreamingResponse(
        io.BytesIO(csv_content.encode("utf-8")),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=medicaidlens_{state_code.upper()}.csv"
        },
    )
