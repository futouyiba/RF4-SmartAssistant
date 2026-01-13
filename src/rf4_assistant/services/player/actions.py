"""Player Actions Service.

Provides game input simulation for fishing automation.
Based on RF4S player control logic.
"""

import time
import random
from typing import Optional, Tuple
from loguru import logger

try:
    import pyautogui as pag
    from pynput import keyboard, mouse
    HAS_INPUT = True
except ImportError:
    HAS_INPUT = False
    logger.warning("Input libraries not available")


# Disable pyautogui failsafe for automation
if HAS_INPUT:
    pag.FAILSAFE = False
    pag.PAUSE = 0.05


class PlayerActions:
    """Player action controller.
    
    Provides methods for simulating player input including:
    - Mouse clicks and holds
    - Keyboard presses
    - Casting and reeling
    
    Attributes:
        click_lock: Whether to use ClickLock for mouse holds
    """
    
    def __init__(self, click_lock: bool = False):
        """Initialize player actions.
        
        Args:
            click_lock: Whether to use Windows ClickLock feature
        """
        self.click_lock = click_lock
        self._mouse_held = False
        self._keyboard_held = set()
        
        if HAS_INPUT:
            self.mouse_controller = mouse.Controller()
            self.keyboard_controller = keyboard.Controller()
    
    def press_key(self, key: str, duration: float = 0.1) -> None:
        """Press and release a key.
        
        Args:
            key: Key to press
            duration: How long to hold the key
        """
        if not HAS_INPUT:
            logger.warning("Input not available")
            return
        
        logger.debug(f"Pressing key: {key}")
        pag.keyDown(key)
        time.sleep(duration)
        pag.keyUp(key)
    
    def hold_key(self, key: str) -> None:
        """Hold down a key.
        
        Args:
            key: Key to hold
        """
        if not HAS_INPUT:
            return
        
        if key not in self._keyboard_held:
            logger.debug(f"Holding key: {key}")
            pag.keyDown(key)
            self._keyboard_held.add(key)
    
    def release_key(self, key: str) -> None:
        """Release a held key.
        
        Args:
            key: Key to release
        """
        if not HAS_INPUT:
            return
        
        if key in self._keyboard_held:
            logger.debug(f"Releasing key: {key}")
            pag.keyUp(key)
            self._keyboard_held.discard(key)
    
    def release_all_keys(self) -> None:
        """Release all held keys."""
        for key in list(self._keyboard_held):
            self.release_key(key)
    
    def click(
        self,
        button: str = "left",
        clicks: int = 1,
        interval: float = 0.1
    ) -> None:
        """Perform mouse click(s).
        
        Args:
            button: Mouse button ("left", "right", "middle")
            clicks: Number of clicks
            interval: Interval between clicks
        """
        if not HAS_INPUT:
            return
        
        logger.debug(f"Clicking {button} x{clicks}")
        pag.click(button=button, clicks=clicks, interval=interval)
    
    def hold_mouse(self, button: str = "left") -> None:
        """Hold down mouse button.
        
        Args:
            button: Mouse button to hold
        """
        if not HAS_INPUT:
            return
        
        if self.click_lock:
            # ClickLock: double-click and release
            pag.click(button=button, clicks=2, interval=0.1)
        else:
            pag.mouseDown(button=button)
        
        self._mouse_held = True
        logger.debug(f"Mouse {button} held")
    
    def release_mouse(self, button: str = "left") -> None:
        """Release mouse button.
        
        Args:
            button: Mouse button to release
        """
        if not HAS_INPUT:
            return
        
        if self._mouse_held:
            if self.click_lock:
                # ClickLock: click to release
                pag.click(button=button)
            else:
                pag.mouseUp(button=button)
            
            self._mouse_held = False
            logger.debug(f"Mouse {button} released")
    
    def move_mouse(
        self,
        x: int,
        y: int,
        duration: float = 0.2
    ) -> None:
        """Move mouse to position.
        
        Args:
            x: Target X coordinate
            y: Target Y coordinate
            duration: Movement duration
        """
        if not HAS_INPUT:
            return
        
        pag.moveTo(x, y, duration=duration)
    
    def move_mouse_relative(
        self,
        dx: int,
        dy: int,
        duration: float = 0.1
    ) -> None:
        """Move mouse relative to current position.
        
        Args:
            dx: X offset
            dy: Y offset
            duration: Movement duration
        """
        if not HAS_INPUT:
            return
        
        pag.moveRel(dx, dy, duration=duration)
    
    def scroll(self, clicks: int, direction: str = "down") -> None:
        """Scroll mouse wheel.
        
        Args:
            clicks: Number of scroll clicks
            direction: "up" or "down"
        """
        if not HAS_INPUT:
            return
        
        amount = clicks if direction == "up" else -clicks
        pag.scroll(amount)
    
    # ==================== Fishing Actions ====================
    
    def cast(
        self,
        power: int = 100,
        random_move: bool = True
    ) -> None:
        """Perform casting action.
        
        Args:
            power: Cast power percentage (0-100)
            random_move: Whether to add random mouse movement
        """
        logger.info(f"Casting with power {power}%")
        
        # Optional random mouse movement to appear more human-like
        if random_move:
            dx = random.randint(-50, 50)
            dy = random.randint(-30, 30)
            self.move_mouse_relative(dx, dy, duration=0.1)
        
        # Hold mouse to charge cast
        self.hold_mouse("left")
        
        # Wait based on power (approximate timing)
        charge_time = (power / 100) * 2.5  # Max ~2.5 seconds
        time.sleep(charge_time)
        
        # Release to cast
        self.release_mouse("left")
        
        logger.debug("Cast completed")
    
    def reel(self, speed: int = 3) -> None:
        """Perform one reel action (scroll up while left mouse held).
        
        Note: Call start_reel() first to hold left mouse button.
        
        Args:
            speed: Reel speed (1-5 scroll clicks)
        """
        # Just scroll - assumes left mouse is already held
        self.scroll(speed, direction="up")
    
    def start_reel(self) -> None:
        """Start reeling by holding left mouse button."""
        self.hold_mouse("left")  # RF4 uses LEFT mouse for reeling!
        logger.debug("Started reeling (left mouse held)")
    
    def stop_reel(self) -> None:
        """Stop reeling."""
        self.release_mouse("left")  # Release left mouse
        logger.debug("Stopped reeling")
    
    def hook(self) -> None:
        """Perform hooking action (lift rod)."""
        logger.debug("Hooking fish")
        
        # Quick scroll up to lift rod
        self.scroll(5, direction="up")
    
    def keep_fish(self) -> None:
        """Keep the caught fish."""
        logger.debug("Keeping fish")
        self.press_key("space", duration=0.1)
    
    def release_fish(self) -> None:
        """Release the caught fish."""
        logger.debug("Releasing fish")
        self.press_key("backspace", duration=0.1)
    
    def drink_tea(self, hotkey: str = "1") -> None:
        """Drink tea to restore energy.
        
        Args:
            hotkey: Hotkey bound to tea
        """
        logger.debug(f"Drinking tea (key: {hotkey})")
        self.press_key(hotkey, duration=0.1)
    
    def drink_coffee(self, hotkey: str = "2") -> None:
        """Drink coffee during fish fight.
        
        Args:
            hotkey: Hotkey bound to coffee
        """
        logger.debug(f"Drinking coffee (key: {hotkey})")
        self.press_key(hotkey, duration=0.1)
    
    def open_menu(self) -> None:
        """Open escape menu."""
        self.press_key("escape", duration=0.1)
    
    def close_menu(self) -> None:
        """Close escape menu."""
        self.press_key("escape", duration=0.1)
    
    def cleanup(self) -> None:
        """Release all held inputs."""
        self.release_all_keys()
        self.release_mouse("left")
        self.release_mouse("right")
        logger.debug("All inputs released")


def create_player_actions(click_lock: bool = False) -> PlayerActions:
    """Create a PlayerActions instance.
    
    Args:
        click_lock: Whether to use ClickLock
        
    Returns:
        PlayerActions instance
    """
    return PlayerActions(click_lock=click_lock)
