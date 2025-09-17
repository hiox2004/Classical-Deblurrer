"""
Pydantic models for request and response validation.

This module defines the data structures used for API communication
in the Image Deblurrer application.
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, validator


class BlurType(str, Enum):
    """Enumeration of supported blur types."""
    AUTO = "auto"
    GAUSSIAN = "gaussian"
    MOTION = "motion"


class DeblurRequest(BaseModel):
    """Request model for image deblurring parameters."""
    
    blur_type: BlurType = Field(
        default=BlurType.AUTO,
        description="Type of blur to correct"
    )
    iterations: int = Field(
        default=30,
        ge=10,
        le=100,
        description="Number of Richardson-Lucy iterations"
    )
    motion_length: Optional[float] = Field(
        default=15.0,
        ge=5.0,
        le=50.0,
        description="Length of motion blur in pixels"
    )
    motion_angle: Optional[float] = Field(
        default=0.0,
        ge=0.0,
        le=180.0,
        description="Angle of motion blur in degrees"
    )
    gaussian_sigma: Optional[float] = Field(
        default=1.0,
        ge=0.5,
        le=3.0,
        description="Sigma parameter for Gaussian blur"
    )

    @validator('motion_length')
    def validate_motion_length(cls, v, values):
        """Validate motion_length is provided when blur_type is motion."""
        if values.get('blur_type') == BlurType.MOTION and v is None:
            raise ValueError('motion_length is required for motion blur type')
        return v

    @validator('motion_angle')
    def validate_motion_angle(cls, v, values):
        """Validate motion_angle is provided when blur_type is motion."""
        if values.get('blur_type') == BlurType.MOTION and v is None:
            raise ValueError('motion_angle is required for motion blur type')
        return v

    @validator('gaussian_sigma')
    def validate_gaussian_sigma(cls, v, values):
        """Validate gaussian_sigma is provided when blur_type is gaussian."""
        if values.get('blur_type') == BlurType.GAUSSIAN and v is None:
            raise ValueError('gaussian_sigma is required for gaussian blur type')
        return v


class DeblurResponse(BaseModel):
    """Response model for successful image deblurring."""
    
    file_id: str = Field(
        description="Unique identifier for the processed image file"
    )
    download_url: str = Field(
        description="API URL to download the processed image"
    )
    message: str = Field(
        default="Image processed successfully",
        description="Success message"
    )
    processing_time: float = Field(
        description="Time taken to process the image in seconds"
    )
    parameters_used: DeblurRequest = Field(
        description="Parameters used for processing"
    )
    preview_data_url: Optional[str] = Field(
        default=None,
        description="Small base64 data URL preview of the processed image"
    )


class ErrorResponse(BaseModel):
    """Response model for error cases."""
    
    error: str = Field(
        description="Error message"
    )
    detail: Optional[str] = Field(
        default=None,
        description="Detailed error information"
    )


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    
    status: str = Field(
        description="Service status"
    )
    service: str = Field(
        description="Service name"
    )


class FileInfo(BaseModel):
    """Model for file information."""
    
    filename: str = Field(
        description="Original filename"
    )
    content_type: str = Field(
        description="MIME type of the file"
    )
    size: int = Field(
        description="File size in bytes"
    )
    file_id: str = Field(
        description="Unique file identifier"
    )
