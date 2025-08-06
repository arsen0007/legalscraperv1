# models/lso_models.py
from pydantic import BaseModel, Field
from typing import Optional, List

class LawyerProfile(BaseModel):
    """
    Pydantic model to validate and structure the data for a single lawyer/paralegal profile
    from the Law Society of Ontario API.
    """
    # Use Field(alias=...) to map the JSON key to our model's attribute name
    law_society_number: str = Field(alias="membernumber")
    full_name: str = Field(alias="memberfullname")
    
    # The API returns lists for these fields
    licence_type: List[str] = Field(alias="memberlicencetype", default=[])
    status: List[str] = Field(alias="memberwebstatus", default=[])
    city: List[str] = Field(alias="membercitynormalized", default=[])
    
    # Optional fields that might be null or missing
    postal_code: Optional[str] = Field(alias="memberpostalcode", default=None)
    province: Optional[str] = Field(alias="memberprovincetext", default=None)
    
    areas_of_service: List[str] = Field(alias="memberareasofservicenamesenglish", default=[])
    
    class Config:
        extra = 'ignore'