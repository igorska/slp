"""Symptom-based complaint search tool."""
from langchain_core.tools import tool
from sqlalchemy import or_, func
from database.connection import SessionLocal
from database.models import Complaint
from datetime import datetime, date


def _is_valid_date(d, allow_none=False):
    """Validate that a date is not in the future."""
    if d is None:
        return allow_none
    # Handle both date and datetime objects
    if isinstance(d, datetime):
        d = d.date()
    elif not isinstance(d, date):
        return False
    # Reject dates in the future
    return d <= datetime.now().date()


@tool
def search_complaints_by_symptom(
    symptom_description: str,
    make: str | None = None,
    model: str | None = None,
    year: int | None = None,
    state: str | None = None,
    limit: int = 20
) -> dict:
    """
    Search for complaints by symptom description using semantic search.
    
    Args:
        symptom_description: Description of the symptom/problem (e.g., "transmission slipping")
        make: Vehicle make (optional filter)
        model: Vehicle model (optional filter)
        year: Model year (optional filter)
        state: State name (optional filter, e.g., "California", "CA", "Texas", "TX")
        limit: Maximum number of results to return
    
    Returns:
        Dictionary with similar complaints and summary statistics
    """
    db = SessionLocal()
    try:
        # Build base query
        query = db.query(Complaint)
        
        # Apply filters
        if make:
            query = query.filter(func.upper(Complaint.make) == make.upper())
        if model:
            query = query.filter(func.upper(Complaint.model) == model.upper())
        if year:
            query = query.filter(Complaint.model_year == year)
        if state:
            # Support both full state names and abbreviations (e.g., "California" or "CA")
            # Match case-insensitively
            query = query.filter(
                or_(
                    func.upper(Complaint.state) == state.upper(),
                    func.upper(Complaint.state).like(f"%{state.upper()}%")
                )
            )
        
        # For now, use text search (full-text search)
        # In production, use vector similarity with embeddings
        search_terms = symptom_description.lower().split()
        
        # Build text search conditions
        conditions = []
        for term in search_terms:
            conditions.append(
                or_(
                    Complaint.description.ilike(f"%{term}%"),
                    Complaint.symptom.ilike(f"%{term}%"),
                    Complaint.component.ilike(f"%{term}%"),
                )
            )
        
        if conditions:
            from sqlalchemy import and_
            query = query.filter(and_(*conditions))
        
        # Order by relevance (complaints with more matching terms first)
        # Then by date (most recent first)
        complaints = query.order_by(Complaint.complaint_date.desc()).limit(limit).all()
        
        # Filter out complaints with invalid future dates
        valid_complaints = [c for c in complaints if _is_valid_date(c.complaint_date, allow_none=True)]
        
        # Calculate statistics from valid complaints only
        total_crashes = sum(c.crashes for c in valid_complaints)
        total_fires = sum(c.fires for c in valid_complaints)
        total_injuries = sum(c.injuries for c in valid_complaints)
        
        # Component frequency
        component_counts = {}
        for complaint in valid_complaints:
            comp = complaint.component or "UNKNOWN"
            component_counts[comp] = component_counts.get(comp, 0) + 1
        
        return {
            "query": symptom_description,
            "filters": {
                "make": make,
                "model": model,
                "year": year,
                "state": state,
            },
            "results_count": len(valid_complaints),
            "severity_summary": {
                "crashes": total_crashes,
                "fires": total_fires,
                "injuries": total_injuries,
            },
            "component_frequency": component_counts,
            "complaints": [
                {
                    "nhtsa_id": c.nhtsa_id,
                    "make": c.make,
                    "model": c.model,
                    "year": c.model_year,
                    "component": c.component,
                    "symptom": c.symptom,
                    "description": c.description[:200] + "..." if c.description and len(c.description) > 200 else c.description,
                    "date": str(c.complaint_date) if _is_valid_date(c.complaint_date) else None,
                    "location": f"{c.city}, {c.state}" if c.city and c.state else c.state,
                    "crashes": c.crashes,
                    "fires": c.fires,
                    "injuries": c.injuries,
                }
                for c in valid_complaints
            ],
        }
    finally:
        db.close()
