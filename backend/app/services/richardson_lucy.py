"""
Richardson-Lucy deblurring algorithm implementation.

This module implements the Richardson-Lucy deconvolution algorithm
for image deblurring with support for different point spread functions (PSF).
"""

import numpy as np
from scipy import ndimage
from skimage import restoration
from skimage.filters import gaussian
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class RichardsonLucyDeblurrer:
    """
    Richardson-Lucy deblurring algorithm implementation.
    
    This class provides methods to deblur images using the Richardson-Lucy
    deconvolution algorithm with configurable point spread functions.
    """
    
    def __init__(self):
        """Initialize the Richardson-Lucy deblurrer."""
        self.logger = logging.getLogger(__name__)
    
    def create_gaussian_psf(self, shape: Tuple[int, int], sigma: float) -> np.ndarray:
        """
        Create a Gaussian point spread function.
        
        Args:
            shape: Shape of the PSF (height, width)
            sigma: Standard deviation of the Gaussian kernel
            
        Returns:
            Normalized Gaussian PSF
        """
        try:
            # Create a 2D Gaussian kernel centered in the PSF grid
            height, width = shape
            if height % 2 == 0:
                height += 1
            if width % 2 == 0:
                width += 1
            y_indices, x_indices = np.indices((height, width))
            center_y = (height - 1) / 2.0
            center_x = (width - 1) / 2.0
            psf = np.exp(-((x_indices - center_x) ** 2 + (y_indices - center_y) ** 2) / (2.0 * (sigma ** 2)))

            # Normalize to ensure sum equals 1
            sum_psf = np.sum(psf)
            if sum_psf <= 0:
                raise ValueError("Gaussian PSF sum is zero; invalid sigma or shape")
            psf = psf / sum_psf

            self.logger.info(f"Created Gaussian PSF with sigma={sigma}, shape={(height, width)}")
            return psf

        except Exception as e:
            self.logger.error(f"Error creating Gaussian PSF: {e}")
            raise ValueError(f"Failed to create Gaussian PSF: {e}")
    
    def create_motion_psf(self, shape: Tuple[int, int], length: float, angle: float) -> np.ndarray:
        """
        Create a motion blur point spread function.
        
        Args:
            shape: Shape of the PSF (height, width)
            length: Length of motion blur in pixels
            angle: Angle of motion in degrees
            
        Returns:
            Normalized motion blur PSF
        """
        try:
            # Convert angle to radians
            angle_rad = np.radians(angle)
            
            # Calculate motion vector components
            dx = length * np.cos(angle_rad)
            dy = length * np.sin(angle_rad)
            
            # Create motion blur kernel
            psf = np.zeros(shape)
            center_y, center_x = shape[0] // 2, shape[1] // 2
            
            # Generate line of motion
            steps = max(int(length), 1)
            for i in range(steps + 1):
                t = i / steps
                y = int(center_y + dy * t)
                x = int(center_x + dx * t)
                
                if 0 <= y < shape[0] and 0 <= x < shape[1]:
                    psf[y, x] = 1.0
            
            # Normalize
            if np.sum(psf) > 0:
                psf = psf / np.sum(psf)
            else:
                # Fallback to center pixel if no valid motion
                psf[center_y, center_x] = 1.0
            
            self.logger.info(f"Created motion PSF with length={length}, angle={angle}°, shape={shape}")
            return psf
            
        except Exception as e:
            self.logger.error(f"Error creating motion PSF: {e}")
            raise ValueError(f"Failed to create motion PSF: {e}")
    
    def auto_detect_psf(self, image: np.ndarray) -> np.ndarray:
        """
        Automatically detect and create an appropriate PSF for the image.
        
        This is a simplified auto-detection that creates a small Gaussian PSF.
        In a production system, this could be more sophisticated.
        
        Args:
            image: Input blurred image
            
        Returns:
            Estimated PSF
        """
        try:
            # Simple auto-detection: use a small Gaussian PSF
            # In practice, this could involve more sophisticated algorithms
            height, width = image.shape[:2]
            psf_size = min(height, width) // 20  # 5% of image size
            psf_size = max(psf_size, 3)  # Minimum size of 3
            
            # Create square PSF
            psf_shape = (psf_size, psf_size)
            sigma = psf_size / 6.0  # Rule of thumb: sigma = size/6
            
            psf = self.create_gaussian_psf(psf_shape, sigma)
            
            self.logger.info(f"Auto-detected PSF with size={psf_size}, sigma={sigma}")
            return psf
            
        except Exception as e:
            self.logger.error(f"Error in auto PSF detection: {e}")
            raise ValueError(f"Failed to auto-detect PSF: {e}")
    
    def deblur_image(
        self,
        image: np.ndarray,
        blur_type: str,
        iterations: int,
        motion_length: Optional[float] = None,
        motion_angle: Optional[float] = None,
        gaussian_sigma: Optional[float] = None
    ) -> np.ndarray:
        """
        Deblur an image using Richardson-Lucy algorithm.
        
        Args:
            image: Input blurred image (grayscale)
            blur_type: Type of blur ('auto', 'gaussian', 'motion')
            iterations: Number of Richardson-Lucy iterations
            motion_length: Length of motion blur (for motion type)
            motion_angle: Angle of motion blur (for motion type)
            gaussian_sigma: Sigma for Gaussian blur (for gaussian type)
            
        Returns:
            Deblurred image
        """
        try:
            self.logger.info(f"Starting deblur with type={blur_type}, iterations={iterations}")
            
            # Ensure image is grayscale and float
            if len(image.shape) == 3:
                # Convert to grayscale using luminance formula
                image = np.dot(image[..., :3], [0.299, 0.587, 0.114])
            
            # Normalize to [0, 1] range
            image = image.astype(np.float64)
            if image.max() > 1.0:
                image = image / 255.0
            
            # Create appropriate PSF
            if blur_type == "auto":
                psf = self.auto_detect_psf(image)
            elif blur_type == "gaussian":
                if gaussian_sigma is None:
                    raise ValueError("gaussian_sigma is required for gaussian blur type")
                psf_size = min(image.shape) // 10
                psf_size = max(psf_size, 3)
                psf = self.create_gaussian_psf((psf_size, psf_size), gaussian_sigma)
            elif blur_type == "motion":
                if motion_length is None or motion_angle is None:
                    raise ValueError("motion_length and motion_angle are required for motion blur type")
                psf_size = min(image.shape) // 10
                psf_size = max(psf_size, 3)
                psf = self.create_motion_psf((psf_size, psf_size), motion_length, motion_angle)
            else:
                raise ValueError(f"Unsupported blur type: {blur_type}")
            
            # Apply Richardson-Lucy deconvolution
            deblurred = restoration.richardson_lucy(
                image, psf, num_iter=iterations, clip=False
            )
            
            # Clip values to valid range and convert back to uint8
            deblurred = np.clip(deblurred, 0, 1)
            deblurred = (deblurred * 255).astype(np.uint8)
            
            self.logger.info(f"Successfully deblurred image with {iterations} iterations")
            return deblurred
            
        except Exception as e:
            self.logger.error(f"Error in deblur_image: {e}")
            raise ValueError(f"Deblurring failed: {e}")
    
    def process_rgb_image(
        self,
        image: np.ndarray,
        blur_type: str,
        iterations: int,
        motion_length: Optional[float] = None,
        motion_angle: Optional[float] = None,
        gaussian_sigma: Optional[float] = None
    ) -> np.ndarray:
        """
        Process a color (RGB) image by deblurring each channel separately.
        
        Args:
            image: Input RGB image
            blur_type: Type of blur ('auto', 'gaussian', 'motion')
            iterations: Number of Richardson-Lucy iterations
            motion_length: Length of motion blur (for motion type)
            motion_angle: Angle of motion blur (for motion type)
            gaussian_sigma: Sigma for Gaussian blur (for gaussian type)
            
        Returns:
            Deblurred RGB image
        """
        try:
            if len(image.shape) != 3 or image.shape[2] != 3:
                raise ValueError("Input must be a 3-channel RGB image")
            
            self.logger.info("Processing RGB image by deblurring each channel")
            
            # Process each channel separately
            deblurred_channels = []
            for channel in range(3):
                channel_data = image[:, :, channel]
                deblurred_channel = self.deblur_image(
                    channel_data, blur_type, iterations,
                    motion_length, motion_angle, gaussian_sigma
                )
                deblurred_channels.append(deblurred_channel)
            
            # Combine channels
            deblurred_rgb = np.stack(deblurred_channels, axis=2)
            
            self.logger.info("Successfully processed RGB image")
            return deblurred_rgb
            
        except Exception as e:
            self.logger.error(f"Error processing RGB image: {e}")
            raise ValueError(f"RGB image processing failed: {e}")
