"""Geographic analysis tool."""
from langchain_core.tools import tool
from sqlalchemy import func, or_
from database.connection import SessionLocal
from database.models import Complaint
from agent.tools.component_utils import normalize_component


@tool
def get_complaint_geography(
    make: str | None = None,
    model: str | None = None,
    year: int | None = None,
    component: str | None = None,
    state: str | None = None
) -> dict:
    """
    Get geographic distribution of complaints by state/region.
    
    Args:
        make: Vehicle make (optional filter)
        model: Vehicle model (optional filter)
        year: Model year (optional filter)
        component: Component name (optional filter, e.g., "FUEL SYSTEM", "FUEL", "TRANSMISSION")
        state: State name (optional filter, e.g., "California", "CA", "Texas", "TX")
    
    Returns:
        Dictionary with complaint distribution by state and regional analysis
    """
    db = SessionLocal()
    try:
        # Build query
        query = db.query(
            Complaint.state,
            func.count(Complaint.id).label("count"),
            func.sum(Complaint.crashes).label("crashes"),
            func.sum(Complaint.fires).label("fires"),
            func.sum(Complaint.injuries).label("injuries"),
        ).group_by(Complaint.state)
        
        # Apply filters
        if make:
            query = query.filter(func.upper(Complaint.make) == make.upper())
        if model:
            query = query.filter(func.upper(Complaint.model) == model.upper())
        if year:
            query = query.filter(Complaint.model_year == year)
        if component:
            # Normalize component name
            normalized_component = normalize_component(component)
            # Use LIKE matching to handle variations like "FUEL SYSTEM, GASOLINE" when user says "FUEL SYSTEM"
            # This matches both exact matches and partial matches (e.g., "FUEL" matches "FUEL SYSTEM, GASOLINE")
            query = query.filter(
                func.upper(Complaint.component).like(f"%{normalized_component}%")
            )
        if state:
            # Support both full state names and abbreviations (e.g., "California" or "CA")
            # Match case-insensitively
            query = query.filter(
                or_(
                    func.upper(Complaint.state) == state.upper(),
                    func.upper(Complaint.state).like(f"%{state.upper()}%")
                )
            )
        
        results = query.all()
        
        # Process results
        state_data = []
        total_complaints = 0
        total_crashes = 0
        total_fires = 0
        total_injuries = 0
        
        for state_result, count, crashes, fires, injuries in results:
            if state_result:  # Skip null states
                state_data.append({
                    "state": state_result,
                    "complaint_count": count or 0,
                    "crashes": crashes or 0,
                    "fires": fires or 0,
                    "injuries": injuries or 0,
                })
                total_complaints += count or 0
                total_crashes += crashes or 0
                total_fires += fires or 0
                total_injuries += injuries or 0
        
        # Sort by complaint count
        state_data.sort(key=lambda x: x["complaint_count"], reverse=True)
        
        # Calculate percentages
        for state_info in state_data:
            if total_complaints > 0:
                state_info["percentage"] = round((state_info["complaint_count"] / total_complaints) * 100, 2)
            else:
                state_info["percentage"] = 0
        
        # Regional analysis (top states)
        top_states = state_data[:10]
        top_states_percentage = sum(s["percentage"] for s in top_states)
        
        # Determine if regional or nationwide
        is_regional = top_states_percentage > 50  # If top 10 states account for >50%, it's more regional
        
        return {
            "filters": {
                "make": make,
                "model": model,
                "year": year,
                "component": component,
                "state": state,
            },
            "total_complaints": total_complaints,
            "total_crashes": total_crashes,
            "total_fires": total_fires,
            "total_injuries": total_injuries,
            "state_distribution": state_data,
            "top_states": top_states,
            "analysis": {
                "is_regional": is_regional,
                "top_states_percentage": round(top_states_percentage, 2),
                "pattern": "Regional concentration" if is_regional else "Nationwide distribution",
            },
        }
    finally:
        db.close()
