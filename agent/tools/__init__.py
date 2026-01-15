"""LangChain tools for vehicle defect analysis."""
from agent.tools.vin_lookup import lookup_vin_defects
from agent.tools.case_analysis import analyze_vehicle_defect_case
from agent.tools.symptom_search import search_complaints_by_symptom
from agent.tools.geography import get_complaint_geography
from agent.tools.trends import analyze_defect_trends
from agent.tools.case_strength import get_case_strength_indicators

__all__ = [
    "lookup_vin_defects",
    "analyze_vehicle_defect_case",
    "search_complaints_by_symptom",
    "get_complaint_geography",
    "analyze_defect_trends",
    "get_case_strength_indicators",
]

# Tool list for agent
TOOLS = [
    analyze_vehicle_defect_case,
    lookup_vin_defects,
    search_complaints_by_symptom,
    get_complaint_geography,
    analyze_defect_trends,
    get_case_strength_indicators,
]
