"""Data management routes."""
from fastapi import APIRouter, HTTPException
from database.connection import SessionLocal
from database.models import Vehicle, Complaint, Recall, ComplaintComponent
from api.models import StatsResponse
from sqlalchemy import func


router = APIRouter(prefix="/api", tags=["data"])


@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get database statistics."""
    db = SessionLocal()
    try:
        vehicles_count = db.query(func.count(Vehicle.id)).scalar() or 0
        complaints_count = db.query(func.count(Complaint.id)).scalar() or 0
        recalls_count = db.query(func.count(Recall.id)).scalar() or 0
        components_count = db.query(func.count(ComplaintComponent.id)).scalar() or 0
        
        return StatsResponse(
            vehicles=vehicles_count,
            complaints=complaints_count,
            recalls=recalls_count,
            components=components_count,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        db.close()


@router.post("/ingest")
async def trigger_ingestion():
    """Trigger data ingestion (admin endpoint)."""
    # This would trigger the ingestion process
    # For now, return a message indicating it should be run manually
    return {
        "message": "Ingestion should be run manually using: python -m ingestion.main",
        "command": "python -m ingestion.main",
    }
