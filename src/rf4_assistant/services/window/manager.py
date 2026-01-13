"""Window Management Service.

Handles game window detection, activation, and information retrieval.
Based on RF4S window.py module.
"""

from pathlib import Path
from time import sleep
from typing import Optional, Tuple
from loguru import logger

try:
    import win32con
    import win32gui
    import pyautogui as pag
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    logger.warning("win32gui not available, window detection disabled")


ANIMATION_DELAY = 0.5
SUPPORTED_RESOLUTIONS = ("2560x1440", "1920x1200", "1920x1080", "1600x900")


class Window:
    """Game window controller.
    
    Handles window focus, size detection, and screenshot functionality
    for the Russian Fishing 4 game window.
    
    Attributes:
        game_title: Title of the game window
        _hwnd: Cached window handle
    """
    
    def __init__(self, game_title: str = "Russian Fishing 4"):
        """Initialize window controller.
        
        Args:
            game_title: Title of the game window to find
        """
        self.game_title = game_title
        self._hwnd: Optional[int] = None
        self._box: Optional[Tuple[int, int, int, int]] = None
        
        if HAS_WIN32:
            self.terminal_hwnd = win32gui.GetForegroundWindow()
    
    def _get_game_hwnd(self) -> int:
        """Get the handle of the game window.
        
        Returns:
            Process handle of the game window
            
        Raises:
            RuntimeError: If game window is not found
        """
        if not HAS_WIN32:
            raise RuntimeError("win32gui not available")
        
        if self._hwnd is None:
            self._hwnd = win32gui.FindWindow(None, self.game_title)
        
        if self._hwnd == 0:
            self._hwnd = None
            raise RuntimeError(
                f"Failed to locate game window: {self.game_title}. "
                "Please open the game and try again."
            )
        
        return self._hwnd
    
    def is_game_running(self) -> bool:
        """Check if the game window exists.
        
        Returns:
            True if game window is found
        """
        if not HAS_WIN32:
            return False
        
        try:
            hwnd = win32gui.FindWindow(None, self.game_title)
            return hwnd != 0
        except Exception:
            return False
    
    def is_title_bar_exist(self) -> bool:
        """Check if the game window is in windowed mode.
        
        Returns:
            True if the game window has a title bar
        """
        if not HAS_WIN32:
            return False
        
        style = win32gui.GetWindowLong(self._get_game_hwnd(), win32con.GWL_STYLE)
        return bool(style & win32con.WS_CAPTION)
    
    def get_box(self) -> Tuple[int, int, int, int]:
        """Get the coordinates and dimensions of the game window.
        
        Returns:
            Tuple of (x, y, width, height)
        """
        if not HAS_WIN32:
            # Return default for testing
            return (0, 0, 1920, 1080)
        
        hwnd = self._get_game_hwnd()
        
        # Absolute coordinates
        base_x, base_y, _, _ = win32gui.GetWindowRect(hwnd)
        if self.is_title_bar_exist():
            base_x += 8
            base_y += 31
        
        # Relative coordinates
        left, top, right, bottom = win32gui.GetClientRect(hwnd)
        return base_x, base_y, right - left, bottom - top
    
    def get_base_coordinates(self) -> Tuple[int, int]:
        """Get the base (top-left) coordinates of the game window.
        
        Returns:
            Tuple of (x, y)
        """
        return self.get_box()[:2]
    
    def get_resolution_str(self) -> str:
        """Get the resolution of the game window as string.
        
        Returns:
            Resolution string like "1920x1080"
        """
        width, height = self.get_box()[2:]
        return f"{width}x{height}"
    
    def is_size_supported(self) -> bool:
        """Check if the game window size is supported for pixel detection.
        
        Returns:
            True if resolution is supported
        """
        return self.get_resolution_str() in SUPPORTED_RESOLUTIONS
    
    def activate_game_window(self) -> None:
        """Focus the game window."""
        if not HAS_WIN32:
            logger.warning("Cannot activate window: win32gui not available")
            return
        
        try:
            pag.press("alt")  # Workaround for SetForegroundWindow bug
            win32gui.SetForegroundWindow(self._get_game_hwnd())
            sleep(ANIMATION_DELAY)
        except Exception as e:
            logger.error(f"Failed to activate game window: {e}")
    
    def activate_terminal_window(self) -> None:
        """Focus the terminal window where script was started."""
        if not HAS_WIN32:
            return
        
        try:
            pag.press("alt")
            win32gui.SetForegroundWindow(self.terminal_hwnd)
            sleep(ANIMATION_DELAY)
        except Exception as e:
            logger.error(f"Failed to activate terminal window: {e}")
    
    def save_screenshot(self, filepath: Path) -> None:
        """Save a screenshot of the game window.
        
        Args:
            filepath: Path to save the screenshot
        """
        try:
            pag.screenshot(
                imageFilename=str(filepath),
                region=self.get_box(),
            )
            logger.debug(f"Screenshot saved to {filepath}")
        except Exception as e:
            logger.error(f"Failed to save screenshot: {e}")
    
    def capture_region(
        self,
        region: Tuple[int, int, int, int]
    ) -> Optional["Image.Image"]:
        """Capture a specific region of the screen.
        
        Args:
            region: Tuple of (x, y, width, height) relative to game window
            
        Returns:
            PIL Image of the captured region
        """
        try:
            from PIL import Image
            import mss
            
            box = self.get_box()
            # Convert relative to absolute coordinates
            abs_region = {
                "left": box[0] + region[0],
                "top": box[1] + region[1],
                "width": region[2],
                "height": region[3],
            }
            
            with mss.mss() as sct:
                screenshot = sct.grab(abs_region)
                return Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
        except Exception as e:
            logger.error(f"Failed to capture region: {e}")
            return None


if __name__ == "__main__":
    # Quick test
    w = Window()
    print(f"Game running: {w.is_game_running()}")
    if w.is_game_running():
        print(f"Box: {w.get_box()}")
        print(f"Resolution: {w.get_resolution_str()}")
        print(f"Supported: {w.is_size_supported()}")
