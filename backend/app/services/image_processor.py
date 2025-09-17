"""
Image processing service for file I/O and deblurring operations.

This module handles image file operations, validation, and coordinates
the deblurring process using the Richardson-Lucy service.
"""

import os
import uuid
import time
from pathlib import Path
from typing import Tuple, Optional
import logging

import numpy as np
from PIL import Image
import cv2

from .richardson_lucy import RichardsonLucyDeblurrer
from ..models.schemas import DeblurRequest, BlurType

logger = logging.getLogger(__name__)


class ImageProcessor:
    """
    Service for processing images with Richardson-Lucy deblurring.
    
    This class handles image file operations, validation, and coordinates
    the deblurring process.
    """
    
    def __init__(self, uploads_dir: str = "uploads"):
        """
        Initialize the image processor.
        
        Args:
            uploads_dir: Directory to store uploaded and processed images
        """
        self.uploads_dir = Path(uploads_dir)
        self.uploads_dir.mkdir(exist_ok=True)
        self.deblurrer = RichardsonLucyDeblurrer()
        self.logger = logging.getLogger(__name__)
        
        # Supported image formats
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff'}
    
    def validate_image_file(self, file_path: str) -> Tuple[bool, str]:
        """
        Validate that the file is a supported image format.
        
        Args:
            file_path: Path to the image file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            file_path = Path(file_path)
            
            # Check file extension
            if file_path.suffix.lower() not in self.supported_formats:
                return False, f"Unsupported file format. Supported: {', '.join(self.supported_formats)}"
            
            # Check if file exists
            if not file_path.exists():
                return False, "File does not exist"
            
            # Try to open with PIL to validate image
            try:
                with Image.open(file_path) as img:
                    img.verify()
                return True, ""
            except Exception as e:
                return False, f"Invalid image file: {str(e)}"
                
        except Exception as e:
            return False, f"Error validating file: {str(e)}"
    
    def load_image(self, file_path: str) -> np.ndarray:
        """
        Load an image file and convert to numpy array.
        
        Args:
            file_path: Path to the image file
            
        Returns:
            Image as numpy array in RGB format
        """
        try:
            # Load image using OpenCV (supports more formats)
            image = cv2.imread(file_path)
            if image is None:
                raise ValueError("Failed to load image")
            
            # Convert BGR to RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            self.logger.info(f"Successfully loaded image: {file_path}, shape: {image.shape}")
            return image
            
        except Exception as e:
            self.logger.error(f"Error loading image {file_path}: {e}")
            raise ValueError(f"Failed to load image: {e}")
    
    def save_image(self, image: np.ndarray, file_path: str, quality: int = 95) -> bool:
        """
        Save a numpy array as an image file.
        
        Args:
            image: Image as numpy array
            file_path: Output file path
            quality: JPEG quality (1-100)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure image is in correct format
            if image.dtype != np.uint8:
                image = np.clip(image, 0, 255).astype(np.uint8)
            
            # Convert RGB to BGR for OpenCV
            if len(image.shape) == 3:
                image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            else:
                image_bgr = image
            
            # Save image
            success = cv2.imwrite(file_path, image_bgr, [cv2.IMWRITE_JPEG_QUALITY, quality])
            
            if success:
                self.logger.info(f"Successfully saved image: {file_path}")
                return True
            else:
                self.logger.error(f"Failed to save image: {file_path}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error saving image {file_path}: {e}")
            return False
    
    def generate_file_id(self) -> str:
        """Generate a unique file identifier."""
        return str(uuid.uuid4())
    
    def get_output_path(self, file_id: str, extension: str = ".jpg") -> str:
        """
        Get the output file path for a processed image.
        
        Args:
            file_id: Unique file identifier
            extension: File extension (default: .jpg)
            
        Returns:
            Full path to the output file
        """
        return str(self.uploads_dir / f"{file_id}{extension}")
    
    def cleanup_file(self, file_path: str) -> bool:
        """
        Remove a file from the filesystem.
        
        Args:
            file_path: Path to the file to remove
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                self.logger.info(f"Cleaned up file: {file_path}")
                return True
            return True
        except Exception as e:
            self.logger.error(f"Error cleaning up file {file_path}: {e}")
            return False
    
    def process_image(
        self,
        input_path: str,
        request: DeblurRequest
    ) -> Tuple[str, float]:
        """
        Process an image with Richardson-Lucy deblurring.
        
        Args:
            input_path: Path to the input image file
            request: Deblurring parameters
            
        Returns:
            Tuple of (output_file_path, processing_time)
            
        Raises:
            ValueError: If processing fails
        """
        start_time = time.time()
        file_id = self.generate_file_id()
        
        try:
            self.logger.info(f"Starting image processing for file: {input_path}")
            
            # Validate input file
            is_valid, error_msg = self.validate_image_file(input_path)
            if not is_valid:
                raise ValueError(f"Invalid input file: {error_msg}")
            
            # Load image
            image = self.load_image(input_path)
            
            # Determine output format
            input_ext = Path(input_path).suffix.lower()
            output_ext = input_ext if input_ext in self.supported_formats else ".jpg"
            output_path = self.get_output_path(file_id, output_ext)
            
            # Process image based on blur type
            if len(image.shape) == 3:  # Color image
                deblurred = self.deblurrer.process_rgb_image(
                    image,
                    request.blur_type.value,
                    request.iterations,
                    request.motion_length,
                    request.motion_angle,
                    request.gaussian_sigma
                )
            else:  # Grayscale image
                deblurred = self.deblurrer.deblur_image(
                    image,
                    request.blur_type.value,
                    request.iterations,
                    request.motion_length,
                    request.motion_angle,
                    request.gaussian_sigma
                )
            
            # Save processed image
            success = self.save_image(deblurred, output_path)
            if not success:
                raise ValueError("Failed to save processed image")
            
            processing_time = time.time() - start_time
            self.logger.info(f"Image processing completed in {processing_time:.2f} seconds")
            
            return output_path, processing_time
            
        except Exception as e:
            # Clean up any partial files
            output_path = self.get_output_path(file_id)
            self.cleanup_file(output_path)
            
            self.logger.error(f"Image processing failed: {e}")
            raise ValueError(f"Image processing failed: {e}")
    
    def get_image_info(self, file_path: str) -> dict:
        """
        Get information about an image file.
        
        Args:
            file_path: Path to the image file
            
        Returns:
            Dictionary with image information
        """
        try:
            with Image.open(file_path) as img:
                return {
                    "width": img.width,
                    "height": img.height,
                    "format": img.format,
                    "mode": img.mode,
                    "size_bytes": os.path.getsize(file_path)
                }
        except Exception as e:
            self.logger.error(f"Error getting image info for {file_path}: {e}")
            return {}
