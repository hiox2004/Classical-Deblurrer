"""
API router for image deblurring endpoints.

This module provides REST API endpoints for uploading images,
processing them with Richardson-Lucy algorithm, and downloading results.
"""

import os
import tempfile
from pathlib import Path
from typing import Dict, Any
import logging

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Form
from fastapi.responses import FileResponse
from fastapi import status
import base64
from io import BytesIO
from PIL import Image

from ..models.schemas import (
    DeblurRequest, 
    DeblurResponse, 
    ErrorResponse, 
    BlurType
)
from ..services.image_processor import ImageProcessor
from ..utils.monitoring import log_api_call, PerformanceMonitor

# Initialize router
router = APIRouter()

# Initialize image processor
image_processor = ImageProcessor()

logger = logging.getLogger(__name__)


def validate_file_type(file: UploadFile) -> None:
    """
    Validate that the uploaded file is a supported image type.
    
    Args:
        file: Uploaded file object
        
    Raises:
        HTTPException: If file type is not supported
    """
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an image"
        )
    
    # Check file extension
    file_ext = Path(file.filename or "").suffix.lower()
    supported_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff'}
    
    if file_ext not in supported_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format. Supported: {', '.join(supported_extensions)}"
        )


def parse_deblur_params(
    blur_type: str = Form("auto"),
    iterations: int = Form(30),
    motion_length: float = Form(15.0),
    motion_angle: float = Form(0.0),
    gaussian_sigma: float = Form(1.0)
) -> DeblurRequest:
    """
    Parse and validate deblurring parameters from form data.
    
    Args:
        blur_type: Type of blur to correct
        iterations: Number of Richardson-Lucy iterations
        motion_length: Length of motion blur in pixels
        motion_angle: Angle of motion blur in degrees
        gaussian_sigma: Sigma parameter for Gaussian blur
        
    Returns:
        Validated DeblurRequest object
        
    Raises:
        HTTPException: If parameters are invalid
    """
    try:
        # Validate blur type
        try:
            blur_type_enum = BlurType(blur_type.lower())
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid blur type. Must be one of: {', '.join([bt.value for bt in BlurType])}"
            )
        
        # Create request object (validation happens in Pydantic)
        request = DeblurRequest(
            blur_type=blur_type_enum,
            iterations=iterations,
            motion_length=motion_length,
            motion_angle=motion_angle,
            gaussian_sigma=gaussian_sigma
        )
        
        return request
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error parsing deblur parameters: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid parameters: {str(e)}"
        )


@router.post(
    "/upload",
    response_model=DeblurResponse,
    status_code=status.HTTP_200_OK,
    summary="Upload and process an image",
    description="Upload a blurry image and process it using Richardson-Lucy deblurring algorithm"
)
@log_api_call
async def upload_and_process_image(
    file: UploadFile = File(..., description="Image file to process"),
    blur_type: str = Form("auto", description="Type of blur to correct"),
    iterations: int = Form(30, ge=10, le=100, description="Number of Richardson-Lucy iterations"),
    motion_length: float = Form(15.0, ge=5.0, le=50.0, description="Length of motion blur in pixels"),
    motion_angle: float = Form(0.0, ge=0.0, le=180.0, description="Angle of motion blur in degrees"),
    gaussian_sigma: float = Form(1.0, ge=0.5, le=3.0, description="Sigma parameter for Gaussian blur")
) -> DeblurResponse:
    """
    Upload and process an image with Richardson-Lucy deblurring.
    
    This endpoint accepts an image file and deblurring parameters,
    processes the image using the Richardson-Lucy algorithm, and
    returns information about the processed image.
    
    Args:
        file: Image file to process
        blur_type: Type of blur to correct (auto, gaussian, motion)
        iterations: Number of Richardson-Lucy iterations (10-100)
        motion_length: Length of motion blur in pixels (5-50)
        motion_angle: Angle of motion blur in degrees (0-180)
        gaussian_sigma: Sigma parameter for Gaussian blur (0.5-3.0)
        
    Returns:
        DeblurResponse with file ID and processing information
        
    Raises:
        HTTPException: If file processing fails
    """
    temp_file_path = None
    
    try:
        # Validate file type
        validate_file_type(file)
        
        # Parse and validate parameters
        deblur_request = parse_deblur_params(
            blur_type, iterations, motion_length, motion_angle, gaussian_sigma
        )
        
        # Create temporary file for uploaded image
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp_file:
            temp_file_path = temp_file.name
            
            # Read and save uploaded file
            content = await file.read()
            temp_file.write(content)
            temp_file.flush()
        
        logger.info(f"Processing image: {file.filename} with parameters: {deblur_request}")
        
        # Process image with performance monitoring
        with PerformanceMonitor(f"Image processing for {file.filename}"):
            output_path, processing_time = image_processor.process_image(
                temp_file_path, deblur_request
            )
        
        # Generate file ID from output path
        file_id = Path(output_path).stem
        
        # Get image information
        image_info = image_processor.get_image_info(output_path)
        
        logger.info(f"Successfully processed image {file.filename} -> {file_id}")
        
        # Create small preview data URL (base64) to help clients display without extra fetch
        preview_data_url = None
        try:
            with Image.open(output_path) as img:
                # Create a small JPEG preview (max 512px on the longest side)
                img_copy = img.convert("RGB")
                img_copy.thumbnail((512, 512))
                buffer = BytesIO()
                img_copy.save(buffer, format="JPEG", quality=80)
                b64 = base64.b64encode(buffer.getvalue()).decode("ascii")
                preview_data_url = f"data:image/jpeg;base64,{b64}"
        except Exception:
            preview_data_url = None

        return DeblurResponse(
            file_id=file_id,
            download_url=f"/deblur/download/{file_id}",
            message="Image processed successfully",
            processing_time=processing_time,
            parameters_used=deblur_request,
            preview_data_url=preview_data_url
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing image {file.filename}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Image processing failed: {str(e)}"
        )
    finally:
        # Clean up temporary file
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
            except Exception as e:
                logger.warning(f"Failed to clean up temporary file {temp_file_path}: {e}")


@router.get(
    "/download/{file_id}",
    response_class=FileResponse,
    summary="Download processed image",
    description="Download a processed image by its file ID"
)
@log_api_call
async def download_processed_image(file_id: str) -> FileResponse:
    """
    Download a processed image by its file ID.
    
    Args:
        file_id: Unique identifier for the processed image
        
    Returns:
        FileResponse with the processed image
        
    Raises:
        HTTPException: If file is not found
    """
    try:
        # Look for the file with common extensions
        possible_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff']
        
        for ext in possible_extensions:
            file_path = image_processor.get_output_path(file_id, ext)
            if os.path.exists(file_path):
                logger.info(f"Serving processed image: {file_path}")
                return FileResponse(
                    path=file_path,
                    media_type="image/jpeg",
                    filename=f"deblurred_{file_id}{ext}"
                )
        
        # File not found
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Processed image with ID '{file_id}' not found"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading image {file_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Download failed: {str(e)}"
        )


@router.get(
    "/status/{file_id}",
    summary="Check processing status",
    description="Check if a processed image is available for download"
)
@log_api_call
async def check_processing_status(file_id: str) -> Dict[str, Any]:
    """
    Check the processing status of an image.
    
    Args:
        file_id: Unique identifier for the processed image
        
    Returns:
        Dictionary with processing status information
    """
    try:
        # Look for the file with common extensions
        possible_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff']
        
        for ext in possible_extensions:
            file_path = image_processor.get_output_path(file_id, ext)
            if os.path.exists(file_path):
                image_info = image_processor.get_image_info(file_path)
                return {
                    "file_id": file_id,
                    "status": "completed",
                    "available": True,
                    "download_url": f"/deblur/download/{file_id}",
                    "image_info": image_info
                }
        
        return {
            "file_id": file_id,
            "status": "not_found",
            "available": False,
            "message": "Processed image not found"
        }
        
    except Exception as e:
        logger.error(f"Error checking status for {file_id}: {e}")
        return {
            "file_id": file_id,
            "status": "error",
            "available": False,
            "message": f"Error checking status: {str(e)}"
        }


@router.delete(
    "/cleanup/{file_id}",
    summary="Clean up processed image",
    description="Remove a processed image from storage"
)
@log_api_call
async def cleanup_processed_image(file_id: str) -> Dict[str, Any]:
    """
    Clean up a processed image file.
    
    Args:
        file_id: Unique identifier for the processed image
        
    Returns:
        Dictionary with cleanup status
    """
    try:
        # Look for the file with common extensions
        possible_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff']
        
        cleaned_files = []
        for ext in possible_extensions:
            file_path = image_processor.get_output_path(file_id, ext)
            if os.path.exists(file_path):
                if image_processor.cleanup_file(file_path):
                    cleaned_files.append(file_path)
        
        if cleaned_files:
            logger.info(f"Cleaned up {len(cleaned_files)} files for ID {file_id}")
            return {
                "file_id": file_id,
                "status": "cleaned",
                "cleaned_files": cleaned_files
            }
        else:
            return {
                "file_id": file_id,
                "status": "not_found",
                "message": "No files found to clean up"
            }
            
    except Exception as e:
        logger.error(f"Error cleaning up {file_id}: {e}")
        return {
            "file_id": file_id,
            "status": "error",
            "message": f"Cleanup failed: {str(e)}"
        }
