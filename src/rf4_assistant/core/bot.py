"""Fishing Bot Core Module.

This module contains the main FishingBot class that coordinates
all fishing automation activities.
"""

import time
from typing import Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from loguru import logger

from rf4_assistant.core.session import Session
from rf4_assistant.core.collector import DataCollector


@dataclass
class BotConfig:
    """Configuration for the fishing bot."""
    profile: str = "default"
    collect_data: bool = True
    
    # Fishing settings
    cast_power: int = 100
    retrieval_timeout: int = 60
    bite_window: int = 120
    
    # Features
    auto_friction_brake: bool = False
    tag_only: bool = False
    coffee: bool = False
    refill: bool = False
    click_lock: bool = False


@dataclass
class BotStats:
    """Statistics for the fishing session."""
    casts: int = 0
    bites: int = 0
    landed: int = 0
    kept: int = 0
    released: int = 0
    broken: int = 0
    start_time: datetime = field(default_factory=datetime.now)
    
    @property
    def bite_rate(self) -> float:
        """Calculate bite rate."""
        return self.bites / self.casts if self.casts > 0 else 0
    
    @property
    def landing_rate(self) -> float:
        """Calculate landing rate."""
        return self.landed / self.bites if self.bites > 0 else 0
    
    @property
    def duration(self) -> float:
        """Get session duration in seconds."""
        return (datetime.now() - self.start_time).total_seconds()


class FishingBot:
    """Main fishing bot class.
    
    This class coordinates all fishing automation activities including:
    - Casting
    - Bite detection
    - Fish fighting
    - Data collection
    
    Attributes:
        config: Bot configuration
        stats: Session statistics
        session: Current fishing session
        collector: Data collector instance
        running: Whether the bot is running
    """
    
    def __init__(
        self,
        profile: str = "default",
        collect_data: bool = True,
        on_status_change: Optional[Callable[[str], None]] = None,
        on_stats_change: Optional[Callable[[BotStats], None]] = None
    ):
        """Initialize the fishing bot.
        
        Args:
            profile: Profile name to load
            collect_data: Whether to collect fishing data
            on_status_change: Callback for status updates
            on_stats_change: Callback for stats updates
        """
        self.config = BotConfig(
            profile=profile,
            collect_data=collect_data
        )
        self.stats = BotStats()
        self.session = Session()
        self.collector = DataCollector() if collect_data else None
        self.running = False
        self._paused = False
        
        # Callbacks
        self._on_status_change = on_status_change
        self._on_stats_change = on_stats_change
        
        # Services (lazy loaded)
        self._window = None
        self._detection = None
        self._player = None
        
        logger.info(f"Bot initialized with profile: {profile}")
    
    def _init_services(self) -> bool:
        """Initialize detection and player services.
        
        Returns:
            True if all services initialized successfully
        """
        try:
            from rf4_assistant.services.window import Window
            from rf4_assistant.services.detection import Detection
            from rf4_assistant.services.player import PlayerActions
            
            self._window = Window()
            
            if not self._window.is_game_running():
                logger.error("Game not running!")
                self._notify_status("Error: Game not running")
                return False
            
            self._detection = Detection(window=self._window)
            self._player = PlayerActions(click_lock=self.config.click_lock)
            
            logger.info(f"Services initialized - Resolution: {self._window.get_resolution_str()}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize services: {e}")
            self._notify_status(f"Error: {e}")
            return False
    
    def _notify_status(self, status: str) -> None:
        """Notify status change via callback."""
        logger.info(status)
        if self._on_status_change:
            self._on_status_change(status)
    
    def _notify_stats(self) -> None:
        """Notify stats change via callback."""
        if self._on_stats_change:
            self._on_stats_change(self.stats)
    
    def start(self) -> None:
        """Start the fishing bot.
        
        Main loop that handles:
        1. Casting
        2. Waiting for bite
        3. Fish fighting
        4. Data collection
        """
        # Initialize services
        if not self._init_services():
            return
        
        self.running = True
        self.session.start()
        
        self._notify_status("Bot started")
        logger.info("Press Ctrl+C to stop")
        
        # Activate game window
        if self._window:
            self._window.activate_game_window()
        
        try:
            while self.running:
                if self._paused:
                    time.sleep(0.5)
                    continue
                
                self._fishing_loop()
                
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        finally:
            self.stop()
    
    def stop(self) -> None:
        """Stop the fishing bot."""
        self.running = False
        self.session.end()
        
        # Cleanup player actions
        if self._player:
            self._player.cleanup()
        
        # Display final stats
        self._display_stats()
        self._notify_status("Bot stopped")
        
        logger.info("Bot stopped")
    
    def pause(self) -> None:
        """Pause the bot."""
        self._paused = True
        self._notify_status("Bot paused")
    
    def resume(self) -> None:
        """Resume the bot."""
        self._paused = False
        self._notify_status("Bot resumed")
    
    def _fishing_loop(self) -> None:
        """Main fishing loop iteration."""
        # Cast
        self._notify_status(f"Casting... (#{self.stats.casts + 1})")
        self._cast()
        self.stats.casts += 1
        self._notify_stats()
        
        if not self.running:
            return
        
        # Wait for retrieval
        self._notify_status("Waiting for retrieval...")
        self._wait_retrieval()
        
        if not self.running:
            return
        
        # Wait for bite
        self._notify_status("Waiting for bite...")
        bite_detected = self._wait_for_bite()
        
        if not self.running:
            return
        
        if bite_detected:
            self.stats.bites += 1
            self._notify_status("Fish hooked!")
            self._notify_stats()
            
            # Collect environment data
            if self.collector:
                self.collector.collect_on_event("ON_FISH_HOOKED", {
                    "session_id": self.session.id
                })
            
            # Fight fish
            self._notify_status("Fighting fish...")
            fight_result = self._fight_fish()
            
            if fight_result == "landed":
                self.stats.landed += 1
                self._notify_status("Fish landed!")
                
                # Collect data if enabled
                if self.collector:
                    self.collector.collect_on_event("ON_FISH_LANDED", {
                        "session_id": self.session.id,
                        "stats": self.stats
                    })
                
                # Handle fish (keep/release)
                action = self._handle_fish()
                if action == "kept":
                    self.stats.kept += 1
                    self._notify_status("Fish kept!")
                else:
                    self.stats.released += 1
                    self._notify_status("Fish released!")
                    
            elif fight_result == "broken":
                self.stats.broken += 1
                self._notify_status("Line broken!")
                
            elif fight_result == "escaped":
                self._notify_status("Fish escaped!")
            
            self._notify_stats()
        else:
            self._notify_status("No bite, recasting...")
    
    def _cast(self) -> None:
        """Execute cast action."""
        if self._player:
            self._player.cast(power=self.config.cast_power)
        else:
            # Fallback for demo
            logger.debug(f"Casting with power: {self.config.cast_power}%")
            time.sleep(0.5)
    
    def _wait_retrieval(self) -> None:
        """Wait for retrieval to complete."""
        timeout = self.config.retrieval_timeout
        start = time.time()
        
        while self.running and (time.time() - start) < timeout:
            if self._detection and self._detection.is_retrieval_finished():
                return
            time.sleep(0.2)
        
        # Fallback timeout
        time.sleep(1.0)
    
    def _wait_for_bite(self) -> bool:
        """Wait for fish to bite.
        
        Returns:
            True if bite detected, False if timeout
        """
        timeout = self.config.bite_window
        start = time.time()
        
        while self.running and (time.time() - start) < timeout:
            # Check for bite using detection service
            if self._detection:
                if self._detection.is_fish_hooked():
                    # Hook the fish
                    if self._player:
                        self._player.hook()
                    return True
                
                # Check for problems
                if self._detection.is_line_snagged():
                    logger.warning("Line snagged!")
                    return False
            else:
                # Demo mode: random bite
                time.sleep(2.0)
                import random
                return random.random() > 0.3
            
            time.sleep(0.1)
        
        return False
    
    def _fight_fish(self) -> str:
        """Fight the hooked fish.
        
        Returns:
            "landed", "broken", or "escaped"
        """
        fight_start = time.time()
        
        # Start reeling (hold right mouse)
        if self._player:
            self._player.start_reel()
        
        try:
            while self.running:
                # Check if fish is caught (keep dialog shown)
                if self._detection and self._detection.is_fish_captured():
                    logger.info(f"Fish caught! Fight duration: {time.time() - fight_start:.1f}s")
                    return "landed"
                
                # Check for tackle broken
                if self._detection and self._detection.is_tackle_broken():
                    logger.warning("Tackle broken!")
                    return "broken"
                
                # Continuous reeling action (scroll up)
                if self._player:
                    self._player.reel(speed=3)
                    
                    # Auto friction brake - DECREASE when too high
                    if self.config.auto_friction_brake and self._detection:
                        if self._detection.is_friction_brake_high() or self._detection.is_reel_burning():
                            # Scroll DOWN to decrease friction brake
                            self._player.scroll(2, "down")
                            time.sleep(0.1)
                
                time.sleep(0.15)  # Small delay between reel actions
                
                # Safety timeout (5 minutes max fight)
                if time.time() - fight_start > 300:
                    logger.warning("Fight timeout!")
                    return "escaped"
        
        finally:
            # Always stop reeling when done
            if self._player:
                self._player.stop_reel()
        
        return "escaped"
    
    def _handle_fish(self) -> str:
        """Handle caught fish (keep or release).
        
        Returns:
            "kept" or "released"
        """
        if self._player:
            # For now, always keep
            # TODO: Implement tag_only logic
            if self.config.tag_only:
                self._player.release_fish()
                return "released"
            else:
                self._player.keep_fish()
                return "kept"
        else:
            # Demo mode
            time.sleep(0.5)
            import random
            return "kept" if random.random() > 0.3 else "released"
    
    def _display_stats(self) -> None:
        """Display session statistics."""
        try:
            from rich.table import Table
            from rich import print
            from rich import box
            
            duration_mins = self.stats.duration / 60
            
            table = Table(
                title="Session Statistics",
                box=box.HEAVY,
                show_header=False
            )
            
            table.add_row("Duration", f"{duration_mins:.1f} minutes")
            table.add_row("Casts", str(self.stats.casts))
            table.add_row("Bites", f"{self.stats.bites} ({self.stats.bite_rate:.1%})")
            table.add_row("Landed", f"{self.stats.landed} ({self.stats.landing_rate:.1%})")
            table.add_row("Kept", str(self.stats.kept))
            table.add_row("Released", str(self.stats.released))
            table.add_row("Broken", str(self.stats.broken))
            
            print(table)
        except Exception as e:
            logger.error(f"Failed to display stats: {e}")
