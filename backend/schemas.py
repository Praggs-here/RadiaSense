from pydantic import BaseModel, Field
from typing import Optional, Literal
class PatientIn(BaseModel):
    name: str = Field(min_length=1, max_length=80); age: int = Field(ge=0, le=120); gender: Literal["Female", "Male", "Other"]
class StudyIn(BaseModel):
    patient_id: int; modality: Literal["XR", "MRI"]; region: str = Field(min_length=1); study_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$"); department: str = "Radiology"
    priority: Literal["routine", "urgent", "critical"] = "routine"; case_id: Optional[int] = None
class ProcessIn(BaseModel):
    image_id: int; brightness: float = Field(1.0, ge=0, le=3); contrast: float = Field(1.0, ge=0, le=3); invert: bool = False; rotate: int = 0; flip: bool = False; grayscale: bool = False
class AnnIn(BaseModel):
    study_id: int; image_id: int; kind: Literal["box", "polygon"]; label: str = Field("Region of interest", min_length=1, max_length=60); data: dict
class AnnPut(BaseModel):
    label: str = Field(min_length=1, max_length=60)
class ReportCreate(BaseModel):
    study_id: int
class ReportPut(BaseModel):
    indication: Optional[str] = None; technique: Optional[str] = None; findings: Optional[str] = None; impression: Optional[str] = None; comparison: Optional[str] = None
    reviewer_notes: Optional[str] = None; status: Optional[Literal["draft", "submitted", "approved", "rejected"]] = None; reviewer: Optional[str] = None
class ReviewPatch(BaseModel):
    reviewer: Optional[str] = None; review_notes: Optional[str] = None; action: Optional[Literal["assign", "under_review", "request_info", "approve", "reject", "complete"]] = None
class PredictIn(BaseModel):
    modality: Literal["XR", "MRI"]; image_id: Optional[int] = None
