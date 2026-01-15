"""VIN lookup tool."""
from langchain_core.tools import tool
from database.connection import SessionLocal
from database.models import Vehicle, Complaint, Recall
import requests
from config.settings import settings


@tool
def lookup_vin_defects(vin: str) -> dict:
    """
    Look up defects and recalls for a vehicle by VIN.
    
    Args:
        vin: Vehicle Identification Number (11 or 17 characters). 
             - 11 characters: Partial VIN (most common in NHTSA data, e.g., "1FAPP6045NH")
             - 17 characters: Full VIN (complete vehicle identification)
    
    Returns:
        Dictionary with vehicle info, complaints, recalls, and defect summary.
        If partial VIN (11 chars) matches multiple vehicles, returns list of matches
        with prompt to select or provide more information.
    """
    db = SessionLocal()
    try:
        vin = vin.strip().upper()
        original_vin = vin  # Store original VIN for fallback tracking
        
        # Validate VIN length
        if len(vin) != 11 and len(vin) != 17:
            return {
                "error": f"Invalid VIN length. Expected 11 or 17 characters, got {len(vin)}",
                "vin": vin,
                "complaints_count": 0,
                "recalls_count": 0,
            }
        
        is_partial = len(vin) == 11
        
        # Decode VIN if needed (using NHTSA vPIC API)
        vehicle_info = _decode_vin(vin)
        
        # Initialize variables
        vehicle = None
        all_complaints = []
        
        # For partial VINs, search for all vehicles/complaints that start with this prefix
        if is_partial:
            # Find all unique vehicles matching this partial VIN
            matching_vehicles = db.query(Vehicle).filter(Vehicle.vin.like(f"{vin}%")).all()
            
            # Find all unique VINs from complaints that match
            from sqlalchemy import distinct
            matching_complaint_vins = db.query(distinct(Complaint.vin)).filter(
                Complaint.vin.like(f"{vin}%")
            ).all()
            matching_complaint_vins = [v[0] for v in matching_complaint_vins if v[0]]
            
            # Combine and get unique vehicle info
            all_matching_vins = set()
            if matching_vehicles:
                all_matching_vins.update([v.vin for v in matching_vehicles])
            all_matching_vins.update(matching_complaint_vins)
            
            # Get complaints for all matching VINs
            all_complaints = db.query(Complaint).filter(
                Complaint.vin.like(f"{vin}%")
            ).all()
            
            # Group complaints by VIN and get unique vehicle info
            vin_groups = {}
            for complaint in all_complaints:
                if complaint.vin:
                    if complaint.vin not in vin_groups:
                        vin_groups[complaint.vin] = {
                            "vin": complaint.vin,
                            "make": complaint.make,
                            "model": complaint.model,
                            "year": complaint.model_year,
                            "complaints": [],
                        }
                    vin_groups[complaint.vin]["complaints"].append(complaint)
            
            # If multiple matches, return selection prompt
            if len(vin_groups) > 1:
                matches = []
                for vin_key, group_data in sorted(vin_groups.items()):
                    matches.append({
                        "vin": vin_key,
                        "make": group_data["make"],
                        "model": group_data["model"],
                        "year": group_data["year"],
                        "complaints_count": len(group_data["complaints"]),
                    })
                
                return {
                    "vin": vin,
                    "partial_vin": True,
                    "multiple_matches": True,
                    "matches_found": len(vin_groups),
                    "matches": matches[:20],  # Limit to 20 matches
                    "message": f"Found {len(vin_groups)} vehicles matching partial VIN '{vin}'. Please provide the full VIN or select from the matches above.",
                    "total_complaints": len(all_complaints),
                }
            
            # Single match - use that VIN
            if len(vin_groups) == 1:
                vin = list(vin_groups.keys())[0]
                all_complaints = vin_groups[vin]["complaints"]
                vehicle = db.query(Vehicle).filter_by(vin=vin).first()
                if not vehicle and vin_groups[vin]["make"]:
                    # Create vehicle record from complaint data
                    vehicle = Vehicle(
                        vin=vin,
                        make=vin_groups[vin]["make"],
                        model=vin_groups[vin]["model"],
                        year=vin_groups[vin]["year"],
                    )
                    db.add(vehicle)
                    db.commit()
                    db.refresh(vehicle)
            else:
                # No matches found
                return {
                    "vin": vin,
                    "partial_vin": True,
                    "multiple_matches": False,
                    "matches_found": 0,
                    "message": f"No vehicles found matching partial VIN '{vin}'. Please verify the VIN or provide more characters.",
                    "complaints_count": 0,
                    "recalls_count": 0,
                }
        else:
            # Full 17-character VIN
            vehicle = db.query(Vehicle).filter_by(vin=vin).first()
            # Only create vehicle record if we have decoded info
            if not vehicle and vehicle_info:
                vehicle = Vehicle(
                    vin=vin,
                    make=vehicle_info.get("Make"),
                    model=vehicle_info.get("Model"),
                    year=vehicle_info.get("ModelYear"),
                    trim=vehicle_info.get("Trim"),
                    body_class=vehicle_info.get("BodyClass"),
                )
                db.add(vehicle)
                db.commit()
                db.refresh(vehicle)
            
            # Get complaints for this exact VIN
            all_complaints = db.query(Complaint).filter_by(vin=vin).all()
            
            # If no results found with full VIN, try with rightmost 11 characters
            if not vehicle and not all_complaints:
                # Extract rightmost 11 characters (trim from left, keep right 11)
                partial_vin = vin[-11:] if len(vin) >= 11 else vin
                
                # Find all unique vehicles matching this partial VIN
                matching_vehicles = db.query(Vehicle).filter(Vehicle.vin.like(f"{partial_vin}%")).all()
                
                # Find all unique VINs from complaints that match
                from sqlalchemy import distinct
                matching_complaint_vins = db.query(distinct(Complaint.vin)).filter(
                    Complaint.vin.like(f"{partial_vin}%")
                ).all()
                matching_complaint_vins = [v[0] for v in matching_complaint_vins if v[0]]
                
                # Get complaints for all matching VINs
                all_complaints = db.query(Complaint).filter(
                    Complaint.vin.like(f"{partial_vin}%")
                ).all()
                
                # Group complaints by VIN and get unique vehicle info
                vin_groups = {}
                for complaint in all_complaints:
                    if complaint.vin:
                        if complaint.vin not in vin_groups:
                            vin_groups[complaint.vin] = {
                                "vin": complaint.vin,
                                "make": complaint.make,
                                "model": complaint.model,
                                "year": complaint.model_year,
                                "complaints": [],
                            }
                        vin_groups[complaint.vin]["complaints"].append(complaint)
                
                # If multiple matches, return selection prompt
                if len(vin_groups) > 1:
                    matches = []
                    for vin_key, group_data in sorted(vin_groups.items()):
                        matches.append({
                            "vin": vin_key,
                            "make": group_data["make"],
                            "model": group_data["model"],
                            "year": group_data["year"],
                            "complaints_count": len(group_data["complaints"]),
                        })
                    
                    return {
                        "vin": original_vin,
                        "partial_vin": True,
                        "fallback_search": True,
                        "fallback_vin": partial_vin,
                        "multiple_matches": True,
                        "matches_found": len(vin_groups),
                        "matches": matches[:20],  # Limit to 20 matches
                        "message": f"No exact match found for VIN '{original_vin}'. Found {len(vin_groups)} vehicles matching partial VIN '{partial_vin}' (rightmost 11 characters). Please select from the matches above.",
                        "total_complaints": len(all_complaints),
                    }
                
                # Single match - use that VIN
                if len(vin_groups) == 1:
                    vin = list(vin_groups.keys())[0]
                    all_complaints = vin_groups[vin]["complaints"]
                    vehicle = db.query(Vehicle).filter_by(vin=vin).first()
                    if not vehicle and vin_groups[vin]["make"]:
                        # Create vehicle record from complaint data
                        vehicle = Vehicle(
                            vin=vin,
                            make=vin_groups[vin]["make"],
                            model=vin_groups[vin]["model"],
                            year=vin_groups[vin]["year"],
                        )
                        db.add(vehicle)
                        db.commit()
                        db.refresh(vehicle)
                else:
                    # Still no matches found even with partial search
                    return {
                        "vin": original_vin,
                        "partial_vin": False,
                        "fallback_search": True,
                        "fallback_vin": partial_vin,
                        "message": f"No vehicles found for VIN '{original_vin}' or partial VIN '{partial_vin}' (rightmost 11 characters). Please verify the VIN.",
                        "complaints_count": 0,
                        "recalls_count": 0,
                    }
        
        # Get recalls (by make/model/year if available)
        recalls = []
        if vehicle:
            recalls = db.query(Recall).filter(
                Recall.make == vehicle.make,
                Recall.model == vehicle.model,
                Recall.year_start <= vehicle.year,
                Recall.year_end >= vehicle.year
            ).all()
        elif all_complaints and all_complaints[0].make:
            # Try to get recalls by make/model/year from complaints
            make = all_complaints[0].make
            model = all_complaints[0].model
            year = all_complaints[0].model_year
            if make and model and year:
                recalls = db.query(Recall).filter(
                    Recall.make == make,
                    Recall.model == model,
                    Recall.year_start <= year,
                    Recall.year_end >= year
                ).all()
        
        # Calculate severity indicators
        total_crashes = sum(c.crashes for c in all_complaints)
        total_fires = sum(c.fires for c in all_complaints)
        total_injuries = sum(c.injuries for c in all_complaints)
        total_deaths = sum(c.deaths for c in all_complaints)
        
        # Component breakdown
        component_counts = {}
        for complaint in all_complaints:
            comp = complaint.component or "UNKNOWN"
            component_counts[comp] = component_counts.get(comp, 0) + 1
        
        # Check if we used fallback search (for full VIN that didn't match exactly)
        used_fallback = not is_partial and len(original_vin) == 17 and vin != original_vin
        
        return {
            "vin": vin,
            "original_vin": original_vin if used_fallback else None,
            "partial_vin": is_partial or used_fallback,
            "fallback_search": used_fallback,
            "fallback_vin": vin[-11:] if used_fallback else None,
            "vehicle_info": {
                "make": vehicle.make if vehicle else (all_complaints[0].make if all_complaints else vehicle_info.get("Make")),
                "model": vehicle.model if vehicle else (all_complaints[0].model if all_complaints else vehicle_info.get("Model")),
                "year": vehicle.year if vehicle else (all_complaints[0].model_year if all_complaints else vehicle_info.get("ModelYear")),
                "trim": vehicle.trim if vehicle else vehicle_info.get("Trim"),
            },
            "complaints_count": len(all_complaints),
            "recalls_count": len(recalls),
            "severity_indicators": {
                "crashes": total_crashes,
                "fires": total_fires,
                "injuries": total_injuries,
                "deaths": total_deaths,
            },
            "component_breakdown": component_counts,
            "recalls": [
                {
                    "recall_number": r.recall_number,
                    "date": str(r.recall_date) if r.recall_date else None,
                    "component": r.component,
                    "defect_description": r.defect_description,
                }
                for r in recalls[:10]  # Limit to 10 most recent
            ],
            "recent_complaints": [
                {
                    "component": c.component,
                    "symptom": c.symptom,
                    "date": str(c.complaint_date) if c.complaint_date else None,
                    "crashes": c.crashes,
                    "fires": c.fires,
                    "injuries": c.injuries,
                }
                for c in sorted(all_complaints, key=lambda x: x.complaint_date or x.date_received or "", reverse=True)[:10]
            ],
        }
    finally:
        db.close()


def _decode_vin(vin: str) -> dict:
    """Decode VIN using NHTSA vPIC API."""
    try:
        url = f"{settings.nhtsa_api_base_url}/vehicles/DecodeVin/{vin}?format=json"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("Results"):
            result = {}
            for item in data["Results"]:
                variable = item.get("Variable")
                value = item.get("Value")
                if variable and value and value != "Not Applicable":
                    result[variable] = value
            return result
    except Exception as e:
        print(f"Error decoding VIN: {e}")
    
    return {}
