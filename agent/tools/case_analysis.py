"""Comprehensive vehicle defect case analysis tool."""
from langchain_core.tools import tool
from agent.tools.symptom_search import search_complaints_by_symptom
from agent.tools.geography import get_complaint_geography
from agent.tools.trends import analyze_defect_trends
from agent.tools.case_strength import get_case_strength_indicators
from agent.tools.component_utils import normalize_component
from database.connection import SessionLocal
from database.models import Recall
from sqlalchemy import func


@tool
def analyze_vehicle_defect_case(
    make: str,
    model: str,
    year: int | None = None,
    symptom_description: str | None = None,
    component: str | None = None
) -> dict:
    """
    Comprehensive case analysis for vehicle defects. Answers all key questions:
    - Is this a known issue? (similar complaints)
    - Is there a recall? (manufacturer acknowledgment)
    - How widespread? (isolated vs pattern)
    - Case strength? (crashes, injuries, fires)
    - Geographic pattern? (regional vs nationwide)
    
    Args:
        make: Vehicle make (e.g., "Honda")
        model: Vehicle model (e.g., "Accord")
        year: Model year (optional, e.g., 2021)
        symptom_description: Description of the problem (e.g., "transmission slipping")
        component: Component name (optional, e.g., "TRANSMISSION")
    
    Returns:
        Comprehensive case analysis dictionary
    """
    # 1. Search for similar complaints
    symptom_results = {}
    if symptom_description:
        symptom_results = search_complaints_by_symptom.invoke({
            "symptom_description": symptom_description,
            "make": make,
            "model": model,
            "year": year,
            "limit": 50,
        })
    
    # 2. Check for recalls
    db = SessionLocal()
    try:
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
            # Normalize component for consistent matching
            normalized_component = normalize_component(component)
            recalls_query = recalls_query.filter(
                func.upper(Recall.component).ilike(f"%{normalized_component}%")
            )
        
        recalls = recalls_query.all()
        
        recall_info = {
            "has_recalls": len(recalls) > 0,
            "recall_count": len(recalls),
            "recalls": [
                {
                    "recall_number": r.recall_number,
                    "date": str(r.recall_date) if r.recall_date else None,
                    "component": r.component,
                    "defect_description": r.defect_description[:200] if r.defect_description else None,
                }
                for r in recalls[:10]
            ],
        }
    finally:
        db.close()
    
    # 3. Get case strength indicators
    strength_results = get_case_strength_indicators.invoke({
        "make": make,
        "model": model,
        "component": component,
        "year": year,
    })
    
    # 4. Get geographic distribution
    geography_results = get_complaint_geography.invoke({
        "make": make,
        "model": model,
        "year": year,
        "component": component,
    })
    
    # 5. Get trend analysis
    trend_results = analyze_defect_trends.invoke({
        "make": make,
        "model": model,
        "component": component,
        "year": year,
        "months": 24,
    })
    
    # Synthesize comprehensive response
    known_issue = symptom_results.get("results_count", 0) > 0 if symptom_results else False
    widespread = strength_results["metrics"]["total_complaints"] >= 20
    pattern_type = "Emerging pattern" if trend_results["trend_analysis"]["direction"] == "increasing" else "Stable pattern"
    
    return {
        "vehicle": {
            "make": make,
            "model": model,
            "year": year,
            "component": component,
            "symptom": symptom_description,
        },
        "known_issue": {
            "is_known": known_issue,
            "similar_complaints_count": symptom_results.get("results_count", 0),
            "message": f"{'Yes' if known_issue else 'No'}, {'found ' + str(symptom_results.get('results_count', 0)) + ' similar complaints' if known_issue else 'no similar complaints found'}",
        },
        "recall_status": {
            **recall_info,
            "message": f"{'Yes' if recall_info['has_recalls'] else 'No'}, {'found ' + str(recall_info['recall_count']) + ' recall(s)' if recall_info['has_recalls'] else 'no active recalls'}",
        },
        "widespread_pattern": {
            "is_widespread": widespread,
            "total_complaints": strength_results["metrics"]["total_complaints"],
            "pattern_type": pattern_type,
            "trend": trend_results["trend_analysis"],
            "message": f"{'Widespread pattern' if widespread else 'Isolated cases'}: {strength_results['metrics']['total_complaints']} total complaints. {trend_results['trend_analysis']['pattern']}",
        },
        "case_strength": {
            **strength_results["case_strength"],
            "metrics": strength_results["metrics"],
            "message": f"Case strength: {strength_results['case_strength']['level']} (score: {strength_results['case_strength']['score']}/100). {strength_results['metrics']['crashes']} crashes, {strength_results['metrics']['fires']} fires, {strength_results['metrics']['injuries']} injuries reported.",
        },
        "geographic_distribution": {
            **geography_results["analysis"],
            "top_states": geography_results["top_states"][:5],
            "message": f"{geography_results['analysis']['pattern']}. Top states: {', '.join([s['state'] + ' (' + str(s['percentage']) + '%)' for s in geography_results['top_states'][:3]])}",
        },
        "summary": _generate_summary(
            known_issue,
            recall_info,
            strength_results,
            geography_results,
            trend_results,
        ),
    }


def _generate_summary(known_issue, recall_info, strength_results, geography_results, trend_results) -> str:
    """Generate human-readable summary."""
    parts = []
    
    if known_issue:
        parts.append("This is a known issue with similar complaints reported.")
    else:
        parts.append("Limited similar complaints found.")
    
    if recall_info["has_recalls"]:
        parts.append(f"Manufacturer has acknowledged the defect with {recall_info['recall_count']} recall(s).")
    else:
        parts.append("No active recalls found.")
    
    complaint_count = strength_results["metrics"]["total_complaints"]
    if complaint_count >= 50:
        parts.append(f"Widespread pattern with {complaint_count} complaints.")
    elif complaint_count >= 10:
        parts.append(f"Moderate pattern with {complaint_count} complaints.")
    else:
        parts.append(f"Isolated cases with {complaint_count} complaints.")
    
    if strength_results["metrics"]["crashes"] > 0 or strength_results["metrics"]["injuries"] > 0:
        parts.append(f"Severity indicators: {strength_results['metrics']['crashes']} crashes, {strength_results['metrics']['injuries']} injuries.")
    
    if geography_results["analysis"]["is_regional"]:
        parts.append("Complaints show regional concentration.")
    else:
        parts.append("Complaints distributed nationwide.")
    
    return " ".join(parts)
