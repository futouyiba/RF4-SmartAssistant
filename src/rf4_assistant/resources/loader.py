"""Resource Loader Module.

Provides access to static resources like images and templates.
"""

from pathlib import Path
from typing import Dict, Optional, Any
from loguru import logger

try:
    import cv2
    import numpy as np
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
    logger.warning("OpenCV not installed, image loading disabled")


class ResourceLoader:
    """Resource loader for static files.
    
    Provides cached access to:
    - Template images for detection
    - Configuration files
    - Localized resources
    
    Attributes:
        resources_dir: Base resources directory
        language: Current language code
    """
    
    def __init__(
        self,
        resources_dir: Optional[Path] = None,
        language: str = "en"
    ):
        """Initialize resource loader.
        
        Args:
            resources_dir: Path to resources directory
            language: Language code for localized resources
        """
        if resources_dir is None:
            # Go from src/rf4_assistant/resources/loader.py to project root/resources
            resources_dir = Path(__file__).parents[3] / "resources"
        
        self.resources_dir = Path(resources_dir)
        self.language = language
        
        self._image_cache: Dict[str, Any] = {}
        
        logger.debug(f"Resource loader initialized: {self.resources_dir}")
    
    @property
    def images_dir(self) -> Path:
        """Get images directory for current language."""
        return self.resources_dir / "images" / self.language
    
    def get_image(self, name: str, cache: bool = True) -> Optional[Any]:
        """Load an image resource.
        
        Args:
            name: Image name (without extension)
            cache: Whether to cache the image
            
        Returns:
            OpenCV image (numpy array) or None if not found
        """
        if not HAS_CV2:
            logger.warning("Cannot load images without OpenCV")
            return None
        
        # Check cache
        cache_key = f"{self.language}/{name}"
        if cache and cache_key in self._image_cache:
            return self._image_cache[cache_key]
        
        # Find image file
        image_path = self._find_image(name)
        if image_path is None:
            logger.warning(f"Image not found: {name}")
            return None
        
        # Load image
        try:
            img = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
            if img is None:
                logger.error(f"Failed to load image: {image_path}")
                return None
            
            if cache:
                self._image_cache[cache_key] = img
            
            return img
        except Exception as e:
            logger.error(f"Error loading image {name}: {e}")
            return None
    
    def _find_image(self, name: str) -> Optional[Path]:
        """Find image file by name.
        
        Args:
            name: Image name
            
        Returns:
            Path to image or None
        """
        # Try language-specific first
        for ext in [".png", ".jpg", ".bmp"]:
            path = self.images_dir / f"{name}{ext}"
            if path.exists():
                return path
        
        # Fall back to common/default
        common_dir = self.resources_dir / "images" / "common"
        for ext in [".png", ".jpg", ".bmp"]:
            path = common_dir / f"{name}{ext}"
            if path.exists():
                return path
        
        return None
    
    def get_template(self, name: str) -> Optional[Any]:
        """Get template image for matching.
        
        Alias for get_image() with caching enabled.
        
        Args:
            name: Template name
            
        Returns:
            Template image
        """
        return self.get_image(name, cache=True)
    
    def list_images(self) -> list:
        """List available images for current language.
        
        Returns:
            List of image names (without extension)
        """
        images = []
        if self.images_dir.exists():
            for f in self.images_dir.glob("*.png"):
                images.append(f.stem)
            for f in self.images_dir.glob("*.jpg"):
                images.append(f.stem)
        return sorted(images)
    
    def set_language(self, language: str) -> None:
        """Set resource language.
        
        Clears image cache when language changes.
        
        Args:
            language: Language code (e.g., "en", "ru")
        """
        if language != self.language:
            self._image_cache.clear()
            self.language = language
            logger.info(f"Resource language set to: {language}")
    
    def preload_images(self, names: list) -> int:
        """Preload multiple images into cache.
        
        Args:
            names: List of image names to preload
            
        Returns:
            Number of images successfully loaded
        """
        loaded = 0
        for name in names:
            if self.get_image(name, cache=True) is not None:
                loaded += 1
        logger.info(f"Preloaded {loaded}/{len(names)} images")
        return loaded
    
    def clear_cache(self) -> None:
        """Clear image cache."""
        self._image_cache.clear()


# Global resource loader instance
_resource_loader: Optional[ResourceLoader] = None


def get_resources(language: str = "en") -> ResourceLoader:
    """Get global resource loader instance.
    
    Args:
        language: Language code
        
    Returns:
        ResourceLoader instance
    """
    global _resource_loader
    if _resource_loader is None:
        _resource_loader = ResourceLoader(language=language)
    elif _resource_loader.language != language:
        _resource_loader.set_language(language)
    return _resource_loader


def get_template(name: str) -> Optional[Any]:
    """Get a template image.
    
    Args:
        name: Template name
        
    Returns:
        Template image
    """
    return get_resources().get_template(name)


# Common template names
TEMPLATES = {
    # UI Elements
    "fish_icon": "fish_icon",
    "keep": "keep",
    "quit": "quit",
    "ok": "ok",
    "yes": "yes",
    "confirm": "confirm",
    "warning": "warning",
    
    # Status indicators
    "energy": "energy",
    "food": "food",
    "comfort": "comfort",
    "coffee": "coffee",
    "tea": "tea",
    
    # Fishing
    "bait_icon": "bait_icon",
    "cast": "cast",
    "broke": "broke",
    "lure_is_broken": "lure_is_broken",
    
    # Dialogs
    "keepnet_is_full": "keepnet_is_full",
    "disconnected": "disconnected",
    
    # Tags
    "blue_tag": "blue_tag",
    "green_tag": "green_tag",
    "yellow_tag": "yellow_tag",
    "pink_tag": "pink_tag",
    "purple_tag": "purple_tag",
}
