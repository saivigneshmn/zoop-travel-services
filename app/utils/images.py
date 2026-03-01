import logging
from typing import Optional

logger = logging.getLogger("image_utility")

async def get_vehicle_image(vehicle_name: str) -> str:
    """
    Fallback image mapping ONLY when Amadeus doesn't provide imageURL.
    Returns professional vehicle images based on category.
    """
    v_type = vehicle_name.lower()
    
    # Professional fallback images by category
    images = {
        "luxury": "https://images.unsplash.com/photo-1549317661-bd32c8ce0db2?w=500&h=300&fit=crop",
        "suv": "https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=500&h=300&fit=crop",
        "minivan": "https://images.unsplash.com/photo-1529369623266-f5264b696110?w=500&h=300&fit=crop",
        "standard": "https://images.unsplash.com/photo-1449965408869-eaa3f722e40d?w=500&h=300&fit=crop",
        "electric": "https://images.unsplash.com/photo-1560958089-b8a1929cea89?w=500&h=300&fit=crop"
    }
    
    if "first" in v_type or "luxury" in v_type or "premium" in v_type or "fc" in v_type:
        return images["luxury"]
    elif "suv" in v_type or "4x4" in v_type or "bu" in v_type or "business" in v_type:
        return images["suv"]
    elif "van" in v_type or "minibus" in v_type or "large" in v_type or "mn" in v_type:
        return images["minivan"]
    elif "electric" in v_type or "ev" in v_type:
        return images["electric"]
    
    return images["standard"]
