from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum

class EditType(str, Enum):
    GENERATE = "generate"
    EDIT = "edit"
    BLEND = "blend"
    COMPARE = "compare"
    STYLE_TRANSFER = "style_transfer"
    REMOVE_OBJECT = "remove_object"
    ADD_OBJECT = "add_object"
    CHANGE_BACKGROUND = "change_background"
    TRANSFORM_STYLE = "transform_style"

class ImageRequest(BaseModel):
    prompt: str = Field(..., description="Text prompt for image generation/editing")
    edit_type: EditType = Field(..., description="Type of edit operation")
    preserve_identity: bool = Field(True, description="Preserve character identity")
    style_reference: Optional[str] = Field(None, description="Style reference image path")
    strength: float = Field(0.7, ge=0.0, le=1.0, description="Edit strength")

class MultiImageRequest(BaseModel):
    prompts: List[str] = Field(..., description="List of prompts for multiple images")
    base_image: Optional[str] = Field(None, description="Base image to modify")
    reference_images: List[str] = Field(default_factory=list, description="Reference images")
    output_count: int = Field(1, ge=1, le=4, description="Number of outputs")

class BatchEditRequest(BaseModel):
    image_paths: List[str] = Field(..., description="List of image paths to edit")
    prompt: str = Field(..., description="Edit prompt to apply to all images")
    batch_operation: str = Field("apply_to_all", description="Batch operation mode")

class CompareRequest(BaseModel):
    image1: str = Field(..., description="First image path")
    image2: str = Field(..., description="Second image path")
    comparison_type: str = Field("similarity", description="Type of comparison")

class ImageResponse(BaseModel):
    success: bool
    message: str
    output_paths: List[str] = []
    metadata: Dict[str, Any] = {}
    processing_time: float