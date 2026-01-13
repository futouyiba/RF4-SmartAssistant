"""Detection Service.

Provides functionality for detecting in-game elements using
image recognition and pixel color analysis.

Based on RF4S detection.py module.
"""

from typing import Optional, Tuple, List
from pathlib import Path
from functools import partial
from loguru import logger

try:
    import pyautogui as pag
    import cv2
    import numpy as np
    from PIL import Image
    HAS_DETECTION = True
except ImportError:
    HAS_DETECTION = False
    logger.warning("Detection dependencies not available")

from rf4_assistant.services.window import Window
from rf4_assistant.resources import ResourceLoader, get_resources


# Color constants
CRITICAL_COLOR = (206, 56, 21)
WARNING_COLOR = (227, 149, 23)
WHITE = (255, 255, 255)

MIN_GRAY_SCALE_LEVEL = 160
YELLOW_FRICTION_BRAKE = (200, 214, 63)
ORANGE_FRICTION_BRAKE = (229, 188, 0)
RED_FRICTION_BRAKE = (206, 56, 21)
COLOR_TOLERANCE = 32

# Coordinate offsets for different resolutions
COORD_OFFSETS = {
    "1600x900": {
        "friction_brake_very_high": (502, 872),
        "friction_brake_high": (459, 872),
        "friction_brake_medium": (417, 872),
        "friction_brake_low": (396, 872),
        "fish_icon": (389, 844),
        "clip_icon": (1042, 844),
        "spool_icon": (1077, 844),
        "reel_burning_icon": (1112, 842),
        "snag_icon": (1147, 829),
        "float_camera": (720, 654),
        "bait_icon": (35, 31),
    },
    "1920x1080": {
        "friction_brake_very_high": (662, 1052),
        "friction_brake_high": (619, 1052),
        "friction_brake_medium": (577, 1052),
        "friction_brake_low": (556, 1052),
        "fish_icon": (549, 1024),
        "clip_icon": (1202, 1024),
        "spool_icon": (1237, 1024),
        "reel_burning_icon": (1271, 1023),
        "snag_icon": (1307, 1009),
        "float_camera": (880, 834),
        "bait_icon": (35, 31),
    },
    "1920x1200": {
        # Adjusted from 1920x1080 with Y offset (+120 for most bottom elements)
        "friction_brake_very_high": (662, 1172),
        "friction_brake_high": (619, 1172),
        "friction_brake_medium": (577, 1172),
        "friction_brake_low": (556, 1172),
        "fish_icon": (549, 1144),
        "clip_icon": (1202, 1144),
        "spool_icon": (1237, 1144),
        "reel_burning_icon": (1271, 1143),
        "snag_icon": (1307, 1129),
        "float_camera": (880, 954),
        "bait_icon": (35, 31),
    },
    "2560x1440": {
        "friction_brake_very_high": (982, 1412),
        "friction_brake_high": (939, 1412),
        "friction_brake_medium": (897, 1412),
        "friction_brake_low": (876, 1412),
        "fish_icon": (869, 1384),
        "clip_icon": (1522, 1384),
        "spool_icon": (1557, 1384),
        "reel_burning_icon": (1593, 1383),
        "snag_icon": (1627, 1369),
        "float_camera": (1200, 1194),
        "bait_icon": (35, 31),
    },
}


class Detection:
    """Game element detection service.
    
    Provides methods for detecting various in-game elements such as fish,
    icons, and UI components using image recognition and pixel color analysis.
    
    Attributes:
        window: Game window controller
        resources: Resource loader for templates
        coord_offsets: Coordinate offsets for current resolution
    """
    
    def __init__(
        self,
        window: Optional[Window] = None,
        resources: Optional[ResourceLoader] = None,
        language: str = "en"
    ):
        """Initialize detection service.
        
        Args:
            window: Game window controller
            resources: Resource loader for template images
            language: Language for image files
        """
        self.window = window or Window()
        self.resources = resources or get_resources(language)
        
        # Set up coordinates if resolution is supported
        self.coord_offsets = {}
        self._coords_initialized = False
        
        if self.window.is_game_running() and self.window.is_size_supported():
            self._setup_coordinates()
            self._preload_templates()

    
    def _setup_coordinates(self) -> None:
        """Set up absolute coordinates based on window position and size."""
        resolution = self.window.get_resolution_str()
        
        if resolution not in COORD_OFFSETS:
            logger.warning(f"Resolution {resolution} not supported for pixel detection")
            return
        
        self.coord_offsets = COORD_OFFSETS[resolution]
        
        for key in self.coord_offsets:
            setattr(self, f"{key}_coord", self._get_absolute_coord(key))
        
        self._coords_initialized = True
        logger.debug(f"Coordinates initialized for {resolution}")
    
    def _preload_templates(self) -> None:
        """Preload commonly used template images."""
        templates = [
            "fish_icon", "keep", "quit", "ok", "yes",
            "broke", "ready", "disconnected", "keepnet_is_full"
        ]
        loaded = self.resources.preload_images(templates)
        logger.debug(f"Preloaded {loaded} templates")
    
    def _get_absolute_coord(self, offset_key: str) -> List[int]:
        """Calculate absolute coordinate from offset key.
        
        Args:
            offset_key: Key in the offset dictionary
            
        Returns:
            List of [x, y] absolute coordinates
        """
        box = self.window.get_box()
        offset = self.coord_offsets.get(offset_key, (0, 0))
        return [box[0] + offset[0], box[1] + offset[1]]
    
    def _get_pixel_color(self, coord: List[int]) -> Tuple[int, int, int]:
        """Get RGB color at specified coordinate.
        
        Args:
            coord: [x, y] coordinate
            
        Returns:
            Tuple of (R, G, B)
        """
        if not HAS_DETECTION:
            return (0, 0, 0)
        
        return pag.pixel(coord[0], coord[1])
    
    def _is_color_match(
        self,
        coord: List[int],
        target_color: Tuple[int, int, int],
        tolerance: int = COLOR_TOLERANCE
    ) -> bool:
        """Check if pixel color matches target within tolerance.
        
        Args:
            coord: [x, y] coordinate
            target_color: Target (R, G, B) color
            tolerance: Color matching tolerance
            
        Returns:
            True if colors match within tolerance
        """
        if not HAS_DETECTION:
            return False
        
        try:
            return pag.pixelMatchesColor(
                coord[0], coord[1],
                target_color,
                tolerance=tolerance
            )
        except Exception:
            return False
    
    def _locate_image(
        self,
        image_name: str,
        confidence: float = 0.9
    ) -> Optional[Tuple[int, int, int, int]]:
        """Locate image on screen using template matching.
        
        Args:
            image_name: Base name of the image (without .png)
            confidence: Matching confidence
            
        Returns:
            Box (x, y, width, height) if found, None otherwise
        """
        if not HAS_DETECTION:
            return None
        
        # Get template from resources
        template = self.resources.get_template(image_name)
        if template is None:
            logger.warning(f"Template not found: {image_name}")
            return None
        
        try:
            # Use pyautogui with the template file path
            image_path = self.resources.images_dir / f"{image_name}.png"
            if image_path.exists():
                return pag.locateOnScreen(str(image_path), confidence=confidence)
            return None
        except Exception as e:
            logger.debug(f"Image not found on screen: {image_name} ({e})")
            return None

    
    # ==================== Fish Detection ====================
    
    def is_fish_hooked(self) -> bool:
        """Check if a fish is hooked.
        
        Uses pixel detection if coordinates are initialized,
        otherwise falls back to image detection.
        
        Returns:
            True if fish is hooked
        """
        if self._coords_initialized:
            return self.is_fish_hooked_pixel()
        return self.is_fish_hooked_image()
    
    def is_fish_hooked_pixel(self) -> bool:
        """Check if fish is hooked using pixel detection.
        
        Returns:
            True if fish icon pixel is bright enough
        """
        if not hasattr(self, "fish_icon_coord"):
            return False
        
        try:
            color = self._get_pixel_color(self.fish_icon_coord)
            # Convert to grayscale and check level
            gray = int(0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2])
            return gray > MIN_GRAY_SCALE_LEVEL
        except Exception:
            return False
    
    def is_fish_hooked_image(self) -> bool:
        """Check if fish is hooked using image detection.
        
        Returns:
            True if fish icon image found
        """
        return self._locate_image("fish_icon", confidence=0.9) is not None
    
    def is_fish_captured(self) -> bool:
        """Check if fish has been captured (keep dialog shown).
        
        Returns:
            True if "keep" image is found
        """
        return self._locate_image("keep", confidence=0.8) is not None
    
    # ==================== Line/Tackle Detection ====================
    
    def is_line_snagged(self) -> bool:
        """Check if the line is snagged.
        
        Returns:
            True if snag icon shows critical color
        """
        if not hasattr(self, "snag_icon_coord"):
            return False
        
        return self._is_color_match(self.snag_icon_coord, CRITICAL_COLOR)
    
    def is_retrieval_finished(self) -> bool:
        """Check if line retrieval is finished (spool icon visible).
        
        Returns:
            True if spool is fully retrieved
        """
        return self._locate_image("spool", confidence=0.7) is not None
    
    def is_tackle_broken(self) -> bool:
        """Check if tackle is broken.
        
        Returns:
            True if "broke" message is found
        """
        return self._locate_image("broke", confidence=0.7) is not None
    
    def is_tackle_ready(self) -> bool:
        """Check if tackle is ready.
        
        Returns:
            True if "ready" indicator is found
        """
        return self._locate_image("ready", confidence=0.7) is not None
    
    # ==================== Friction Brake Detection ====================
    
    def is_friction_brake_high(self) -> bool:
        """Check if friction brake tension is too high.
        
        Returns:
            True if friction brake shows red/warning color
        """
        if not hasattr(self, "friction_brake_coord"):
            return False
        
        return (
            self._is_color_match(self.friction_brake_coord, RED_FRICTION_BRAKE)
            or self._is_color_match(self.friction_brake_coord, ORANGE_FRICTION_BRAKE)
        )
    
    def is_reel_burning(self) -> bool:
        """Check if reel is overheating.
        
        Returns:
            True if reel burning icon is orange/warning
        """
        if not hasattr(self, "reel_burning_icon_coord"):
            return False
        
        return self._is_color_match(self.reel_burning_icon_coord, WARNING_COLOR)
    
    # ==================== UI Detection ====================
    
    def is_disconnected(self) -> bool:
        """Check if disconnected from server.
        
        Returns:
            True if disconnected message is shown
        """
        return self._locate_image("disconnected", confidence=0.7) is not None
    
    def is_keepnet_full(self) -> bool:
        """Check if keepnet is full.
        
        Returns:
            True if keepnet full message is shown
        """
        return self._locate_image("keepnet_is_full", confidence=0.7) is not None


# Export convenience functions
def create_detection(language: str = "en") -> Detection:
    """Create a detection service with default settings.
    
    Args:
        language: Language for image files
        
    Returns:
        Configured Detection instance
    """
    window = Window()
    return Detection(window=window, language=language)
