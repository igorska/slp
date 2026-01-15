"""Component name normalization utilities."""


# Component name normalization mapping
COMPONENT_NORMALIZATION = {
    "FUEL SYSTEM": "FUEL",
    "FUEL SYSTEMS": "FUEL",
    "FUEL SYSTEM, GASOLINE": "FUEL",
    "FUEL SYSTEM, DIESEL": "FUEL",
    "TRANSMISSION": "TRANSMISSION",
    "TRANSMISSIONS": "TRANSMISSION",
    "ENGINE": "ENGINE",
    "ENGINES": "ENGINE",
    "BRAKES": "BRAKES",
    "BRAKE": "BRAKES",
    "BRAKE SYSTEM": "BRAKES",
    "STEERING": "STEERING",
    "ELECTRICAL": "ELECTRICAL",
    "ELECTRICAL SYSTEM": "ELECTRICAL",
    "SUSPENSION": "SUSPENSION",
    "AIR BAGS": "AIR BAGS",
    "AIRBAG": "AIR BAGS",
    "AIRBAGS": "AIR BAGS",
    "SEAT BELTS": "SEAT BELTS",
    "SEATBELT": "SEAT BELTS",
    "SEATBELTS": "SEAT BELTS",
    "TIRES": "TIRES",
    "TIRE": "TIRES",
}


def normalize_component(component: str | None) -> str | None:
    """
    Normalize component name to match database values.
    
    Args:
        component: Component name (e.g., "FUEL SYSTEM", "fuel system defect")
    
    Returns:
        Normalized component name (e.g., "FUEL") or original if no normalization found
    """
    if not component:
        return component
    
    component_upper = component.upper().strip()
    
    # Check exact match first
    if component_upper in COMPONENT_NORMALIZATION:
        return COMPONENT_NORMALIZATION[component_upper]
    
    # Check if it contains any of the normalized keys
    for key, normalized in COMPONENT_NORMALIZATION.items():
        if key in component_upper or component_upper in key:
            return normalized
    
    # Return uppercase version for partial matching
    return component_upper
