"""Defect trend analysis tool."""
from langchain_core.tools import tool
from sqlalchemy import func, extract
from database.connection import SessionLocal
from database.models import Complaint
from datetime import datetime, timedelta
from agent.tools.component_utils import normalize_component


@tool
def analyze_defect_trends(
    make: str,
    model: str,
    component: str | None = None,
    year: int | None = None,
    months: int = 24
) -> dict:
    """
    Analyze complaint volume trends over time for specific make/model/component.
    
    Args:
        make: Vehicle make
        model: Vehicle model
        component: Component name (optional)
        year: Model year (optional)
        months: Number of months to analyze (default 24)
    
    Returns:
        Dictionary with trend data, volume changes, and pattern analysis
    """
    db = SessionLocal()
    try:
        # Build query
        query = db.query(
            extract("year", Complaint.complaint_date).label("year"),
            extract("month", Complaint.complaint_date).label("month"),
            func.count(Complaint.id).label("count"),
        ).filter(
            func.upper(Complaint.make) == make.upper(),
            func.upper(Complaint.model) == model.upper(),
        )
        
        if component:
            # Normalize component and use LIKE for partial matching
            normalized_component = normalize_component(component)
            query = query.filter(
                func.upper(Complaint.component).like(f"%{normalized_component}%")
            )
        if year:
            query = query.filter(Complaint.model_year == year)
        
        # Filter to last N months
        cutoff_date = datetime.now() - timedelta(days=months * 30)
        query = query.filter(Complaint.complaint_date >= cutoff_date)
        
        query = query.group_by(
            extract("year", Complaint.complaint_date),
            extract("month", Complaint.complaint_date)
        ).order_by(
            extract("year", Complaint.complaint_date),
            extract("month", Complaint.complaint_date)
        )
        
        results = query.all()
        
        # Process results
        monthly_data = []
        for year_val, month_val, count in results:
            monthly_data.append({
                "year": int(year_val) if year_val else None,
                "month": int(month_val) if month_val else None,
                "count": count or 0,
            })
        
        # Calculate trends
        if len(monthly_data) >= 2:
            recent_avg = sum(m["count"] for m in monthly_data[-6:]) / min(6, len(monthly_data))
            older_avg = sum(m["count"] for m in monthly_data[:-6]) / max(1, len(monthly_data) - 6) if len(monthly_data) > 6 else recent_avg
            
            if older_avg > 0:
                percent_change = ((recent_avg - older_avg) / older_avg) * 100
            else:
                percent_change = 100 if recent_avg > 0 else 0
            
            trend_direction = "increasing" if percent_change > 20 else "decreasing" if percent_change < -20 else "stable"
        else:
            percent_change = 0
            trend_direction = "insufficient_data"
        
        total_complaints = sum(m["count"] for m in monthly_data)
        peak_month = max(monthly_data, key=lambda x: x["count"]) if monthly_data else None
        
        return {
            "filters": {
                "make": make,
                "model": model,
                "component": component,
                "year": year,
            },
            "period_months": months,
            "total_complaints": total_complaints,
            "monthly_trends": monthly_data,
            "trend_analysis": {
                "direction": trend_direction,
                "percent_change": round(percent_change, 2),
                "peak_month": peak_month,
                "pattern": "Emerging pattern detected" if trend_direction == "increasing" and percent_change > 50 else "Stable pattern",
            },
        }
    finally:
        db.close()
