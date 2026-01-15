"""Case strength analysis tool."""
from langchain_core.tools import tool
from sqlalchemy import func
from database.connection import SessionLocal
from database.models import Complaint, Recall
from agent.tools.component_utils import normalize_component


@tool
def get_case_strength_indicators(
    make: str,
    model: str,
    component: str | None = None,
    year: int | None = None
) -> dict:
    """
    Get case strength indicators: crashes, fires, injuries, complaint volume, recall status.
    
    Args:
        make: Vehicle make
        model: Vehicle model
        component: Component name (optional)
        year: Model year (optional)
    
    Returns:
        Dictionary with case strength metrics and assessment
    """
    db = SessionLocal()
    try:
        # Build complaints query
        complaints_query = db.query(Complaint).filter(
            func.upper(Complaint.make) == make.upper(),
            func.upper(Complaint.model) == model.upper(),
        )
        
        if component:
            # Normalize component and use LIKE for partial matching
            normalized_component = normalize_component(component)
            complaints_query = complaints_query.filter(
                func.upper(Complaint.component).like(f"%{normalized_component}%")
            )
        if year:
            complaints_query = complaints_query.filter(Complaint.model_year == year)
        
        # Get aggregates
        complaints = complaints_query.all()
        
        total_complaints = len(complaints)
        total_crashes = sum(c.crashes for c in complaints)
        total_fires = sum(c.fires for c in complaints)
        total_injuries = sum(c.injuries for c in complaints)
        total_deaths = sum(c.deaths for c in complaints)
        
        # Check for recalls
        recalls_query = db.query(Recall).filter(
            func.upper(Recall.make) == make.upper(),
            func.upper(Recall.model) == model.upper(),
        )
        
        if year:
            recalls_query = recalls_query.filter(
                Recall.year_start <= year,
                Recall.year_end >= year
            )
        if component:
            recalls_query = recalls_query.filter(
                func.upper(Recall.component).ilike(f"%{component.upper()}%")
            )
        
        recalls = recalls_query.all()
        
        # Calculate case strength score (0-100)
        score = 0
        
        # Complaint volume (max 30 points)
        if total_complaints >= 100:
            score += 30
        elif total_complaints >= 50:
            score += 20
        elif total_complaints >= 20:
            score += 10
        elif total_complaints >= 5:
            score += 5
        
        # Severity indicators (max 40 points)
        if total_deaths > 0:
            score += 40
        elif total_injuries >= 10:
            score += 30
        elif total_injuries >= 5:
            score += 20
        elif total_injuries > 0:
            score += 10
        
        if total_crashes >= 10:
            score += 20
        elif total_crashes >= 5:
            score += 10
        elif total_crashes > 0:
            score += 5
        
        if total_fires >= 5:
            score += 20
        elif total_fires > 0:
            score += 10
        
        # Recall status (max 30 points)
        if recalls:
            score += 30  # Manufacturer has acknowledged issue
        
        score = min(100, score)
        
        # Determine strength level
        if score >= 70:
            strength = "Strong"
        elif score >= 40:
            strength = "Moderate"
        elif score >= 20:
            strength = "Weak"
        else:
            strength = "Very Weak"
        
        return {
            "filters": {
                "make": make,
                "model": model,
                "component": component,
                "year": year,
            },
            "metrics": {
                "total_complaints": total_complaints,
                "crashes": total_crashes,
                "fires": total_fires,
                "injuries": total_injuries,
                "deaths": total_deaths,
            },
            "recall_status": {
                "has_recalls": len(recalls) > 0,
                "recall_count": len(recalls),
                "recalls": [
                    {
                        "recall_number": r.recall_number,
                        "date": str(r.recall_date) if r.recall_date else None,
                        "component": r.component,
                    }
                    for r in recalls[:5]
                ],
            },
            "case_strength": {
                "score": score,
                "level": strength,
                "assessment": f"Case strength: {strength}. {'Manufacturer has acknowledged issue with recalls.' if recalls else 'No recalls found.'}",
            },
        }
    finally:
        db.close()
