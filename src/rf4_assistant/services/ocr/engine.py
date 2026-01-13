"""OCR Service Module.

Provides OCR functionality for text recognition in game screenshots.
Based on Data Syphon's screen_utils.py.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional, List, Tuple, Dict, Any, Union, TYPE_CHECKING
from loguru import logger

if TYPE_CHECKING:
    import numpy as np

try:
    import cv2
    import numpy as np
    import mss
    import easyocr
    HAS_OCR = True
except ImportError as e:
    HAS_OCR = False
    np = None  # type: ignore
    logger.warning(f"OCR dependencies not available: {e}")


class OCRService:
    """OCR service for text recognition.
    
    Provides functionality for:
    - Screen region capture
    - Text recognition with EasyOCR
    - Character allowlist filtering
    - Result parsing
    
    Attributes:
        reader: EasyOCR reader instance
        language: OCR language code
    """
    
    _instance: Optional[OCRService] = None
    _reader = None
    
    def __new__(cls, *args, **kwargs):
        """Singleton pattern to reuse OCR reader."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, language: str = "en", use_gpu: bool = False):
        """Initialize OCR service.
        
        Args:
            language: OCR language code
            use_gpu: Whether to use GPU acceleration
        """
        if hasattr(self, "_initialized") and self._initialized:
            return
        
        self.language = language
        self._use_gpu = use_gpu
        self._initialized = True
        
        if HAS_OCR and OCRService._reader is None:
            self._init_reader()
    
    def _init_reader(self) -> None:
        """Initialize EasyOCR reader."""
        try:
            logger.info(f"Initializing EasyOCR reader (GPU={self._use_gpu})...")
            OCRService._reader = easyocr.Reader(
                [self.language],
                gpu=self._use_gpu
            )
            logger.info("EasyOCR initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize EasyOCR: {e}")
            OCRService._reader = None
    
    @property
    def is_available(self) -> bool:
        """Check if OCR is available.
        
        Returns:
            True if OCR reader is initialized
        """
        return HAS_OCR and OCRService._reader is not None
    
    def capture_region(
        self,
        region: Tuple[int, int, int, int],
        filename: Optional[str] = None
    ) -> Optional[Any]:
        """Capture a screen region.
        
        Args:
            region: Tuple of (left, top, width, height)
            filename: Optional path to save the screenshot
            
        Returns:
            NumPy array of captured image (BGR format), or None
        """
        if not HAS_OCR:
            logger.warning("OCR dependencies not available")
            return None
        
        left, top, width, height = region
        monitor = {"top": top, "left": left, "width": width, "height": height}
        
        try:
            with mss.mss() as sct:
                sct_img = sct.grab(monitor)
                img = np.array(sct_img)
                # Convert BGRA to BGR
                img_bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
                
                if filename:
                    output_dir = os.path.dirname(filename)
                    if output_dir:
                        os.makedirs(output_dir, exist_ok=True)
                    cv2.imwrite(filename, img_bgr)
                    logger.debug(f"Screenshot saved to: {filename}")
                
                return img_bgr
        except Exception as e:
            logger.error(f"Error capturing region {region}: {e}")
            return None
    
    def recognize(
        self,
        image: Union[str, Any, Path],
        allowlist: Optional[str] = None
    ) -> Tuple[List[str], List[Tuple]]:
        """Perform OCR on an image.
        
        Args:
            image: Image path or NumPy array
            allowlist: Characters to prioritize (e.g., "0123456789.")
            
        Returns:
            Tuple of (detected texts list, raw OCR results)
        """
        if not self.is_available:
            logger.warning("OCR not available")
            return [], []
        
        try:
            # Load image if path provided
            if isinstance(image, (str, Path)):
                image_path = str(image)
                if not os.path.exists(image_path):
                    logger.error(f"Image not found: {image_path}")
                    return [], []
                img = cv2.imread(image_path)
                if img is None:
                    logger.error(f"Could not read image: {image_path}")
                    return [], []
            elif np is not None and isinstance(image, np.ndarray):
                img = image
            else:
                logger.error(f"Invalid image type: {type(image)}")
                return [], []
            
            # OCR options
            ocr_kwargs = {"detail": 1, "paragraph": False}
            if allowlist:
                ocr_kwargs["allowlist"] = allowlist
                logger.debug(f"OCR with allowlist: '{allowlist}'")
            
            # Perform OCR
            result = OCRService._reader.readtext(img, **ocr_kwargs)
            
            detected_texts = [text for (_, text, _) in result]
            logger.debug(f"OCR detected: {detected_texts}")
            
            return detected_texts, result
            
        except Exception as e:
            logger.error(f"OCR error: {e}")
            return [], []
    
    def recognize_region(
        self,
        region: Tuple[int, int, int, int],
        allowlist: Optional[str] = None
    ) -> Tuple[List[str], List[Tuple]]:
        """Capture and recognize text in a screen region.
        
        Args:
            region: Tuple of (left, top, width, height)
            allowlist: Characters to prioritize
            
        Returns:
            Tuple of (detected texts, raw results)
        """
        img = self.capture_region(region)
        if img is None:
            return [], []
        
        return self.recognize(img, allowlist)
    
    def check_text_in_region(
        self,
        region: Tuple[int, int, int, int],
        target_text: str,
        confidence_threshold: float = 0.5
    ) -> bool:
        """Check if text exists in a screen region.
        
        Args:
            region: Screen region to check
            target_text: Text to search for (case-insensitive)
            confidence_threshold: Minimum confidence score
            
        Returns:
            True if text found with sufficient confidence
        """
        logger.debug(f"Checking for '{target_text}' in region {region}")
        
        texts, raw_results = self.recognize_region(region)
        
        if not raw_results:
            return False
        
        target_lower = target_text.lower()
        for (bbox, text, confidence) in raw_results:
            if target_lower in text.lower() and confidence >= confidence_threshold:
                logger.debug(f"Found '{text}' with confidence {confidence:.2f}")
                return True
        
        return False


# Allowlist presets for common OCR tasks
ALLOWLISTS = {
    "digits": "0123456789",
    "weight": "0123456789.gkGK ",
    "time": "0123456789:",
    "temperature": "0123456789.-°C",
    "coordinates": "ABCDEFGHIJ0123456789",
}


def create_ocr_service(language: str = "en") -> OCRService:
    """Create an OCR service instance.
    
    Args:
        language: OCR language code
        
    Returns:
        OCRService instance
    """
    return OCRService(language=language)


# Convenience function
def recognize_text(
    image: Union[str, Any, Path],
    allowlist: Optional[str] = None
) -> List[str]:
    """Quick OCR recognition.
    
    Args:
        image: Image path or array
        allowlist: Character allowlist
        
    Returns:
        List of detected text strings
    """
    service = OCRService()
    texts, _ = service.recognize(image, allowlist)
    return texts
