"""Bot Control Frame.

Fishing bot control interface.
"""

import customtkinter as ctk
from typing import Optional
import threading
from loguru import logger


class BotFrame(ctk.CTkFrame):
    """Bot control frame.
    
    Provides:
    - Bot start/stop controls
    - Status display
    - Live statistics
    - Configuration options
    """
    
    def __init__(self, parent):
        super().__init__(parent, corner_radius=10)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self._bot_running = False
        self._bot_thread: Optional[threading.Thread] = None
        
        self._create_header()
        self._create_controls()
        self._create_status()
        self._create_stats()
    
    def _create_header(self) -> None:
        """Create header section."""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        
        title = ctk.CTkLabel(
            header,
            text="🎣 Fishing Bot",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(anchor="w")
        
        subtitle = ctk.CTkLabel(
            header,
            text="Automated fishing with data collection",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        subtitle.pack(anchor="w", pady=(5, 0))
    
    def _create_controls(self) -> None:
        """Create control section."""
        controls = ctk.CTkFrame(self, corner_radius=10)
        controls.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        controls.grid_columnconfigure((0, 1), weight=1)
        
        # Left side - Start/Stop
        left = ctk.CTkFrame(controls, fg_color="transparent")
        left.grid(row=0, column=0, padx=15, pady=15, sticky="w")
        
        self.start_btn = ctk.CTkButton(
            left,
            text="▶ Start Bot",
            font=ctk.CTkFont(size=18, weight="bold"),
            width=150,
            height=50,
            corner_radius=10,
            fg_color="#28a745",
            hover_color="#218838",
            command=self._toggle_bot
        )
        self.start_btn.pack(side="left", padx=5)
        
        # Right side - Options
        right = ctk.CTkFrame(controls, fg_color="transparent")
        right.grid(row=0, column=1, padx=15, pady=15, sticky="e")
        
        # Profile selector
        profile_label = ctk.CTkLabel(right, text="Profile:")
        profile_label.pack(side="left", padx=5)
        
        self.profile_menu = ctk.CTkOptionMenu(
            right,
            values=["Default", "Spin", "Float", "Bottom"],
            width=120
        )
        self.profile_menu.pack(side="left", padx=5)
        
        # Data collection toggle
        self.data_var = ctk.BooleanVar(value=True)
        self.data_check = ctk.CTkCheckBox(
            right,
            text="Collect Data",
            variable=self.data_var
        )
        self.data_check.pack(side="left", padx=15)
    
    def _create_status(self) -> None:
        """Create status display section."""
        status_frame = ctk.CTkFrame(self, corner_radius=10)
        status_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        status_frame.grid_columnconfigure(0, weight=1)
        status_frame.grid_rowconfigure(1, weight=1)
        
        # Status header
        status_header = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_header.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
        
        self.status_label = ctk.CTkLabel(
            status_header,
            text="Status: Stopped",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.status_label.pack(side="left")
        
        self.status_indicator = ctk.CTkLabel(
            status_header,
            text="⚫",
            font=ctk.CTkFont(size=20)
        )
        self.status_indicator.pack(side="left", padx=10)
        
        # Log display
        self.log_display = ctk.CTkTextbox(
            status_frame,
            corner_radius=5,
            font=ctk.CTkFont(family="Consolas", size=12),
            state="disabled"
        )
        self.log_display.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 15))
        
        self._log("Bot initialized. Ready to start.")
    
    def _create_stats(self) -> None:
        """Create live statistics section."""
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        stats_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        
        stats = [
            ("Casts", "0"),
            ("Bites", "0"),
            ("Landed", "0"),
            ("Kept", "0"),
            ("Released", "0"),
        ]
        
        self.stat_labels = {}
        
        for i, (name, value) in enumerate(stats):
            frame = ctk.CTkFrame(stats_frame, corner_radius=8)
            frame.grid(row=0, column=i, padx=3, pady=5, sticky="ew")
            
            val_label = ctk.CTkLabel(
                frame,
                text=value,
                font=ctk.CTkFont(size=20, weight="bold")
            )
            val_label.pack(pady=(10, 2))
            
            name_label = ctk.CTkLabel(
                frame,
                text=name,
                font=ctk.CTkFont(size=11),
                text_color="gray"
            )
            name_label.pack(pady=(0, 10))
            
            self.stat_labels[name.lower()] = val_label
    
    def _toggle_bot(self) -> None:
        """Toggle bot on/off."""
        if self._bot_running:
            self.stop_bot()
        else:
            self.start_bot()
    
    def start_bot(self) -> None:
        """Start the fishing bot."""
        if self._bot_running:
            return
        
        self._bot_running = True
        
        # Update UI
        self.start_btn.configure(
            text="⏹ Stop Bot",
            fg_color="#dc3545",
            hover_color="#c82333"
        )
        self.status_label.configure(text="Status: Running")
        self.status_indicator.configure(text="🟢")
        self.profile_menu.configure(state="disabled")
        self.data_check.configure(state="disabled")
        
        self._log("Starting bot...")
        self._log(f"Profile: {self.profile_menu.get()}")
        self._log(f"Data collection: {'enabled' if self.data_var.get() else 'disabled'}")
        
        # Start bot in background thread
        self._bot_thread = threading.Thread(target=self._run_bot, daemon=True)
        self._bot_thread.start()
    
    def stop_bot(self) -> None:
        """Stop the fishing bot."""
        if not self._bot_running:
            return
        
        self._bot_running = False
        
        # Update UI
        self.start_btn.configure(
            text="▶ Start Bot",
            fg_color="#28a745",
            hover_color="#218838"
        )
        self.status_label.configure(text="Status: Stopped")
        self.status_indicator.configure(text="⚫")
        self.profile_menu.configure(state="normal")
        self.data_check.configure(state="normal")
        
        self._log("Bot stopped.")
    
    def _run_bot(self) -> None:
        """Run bot in background thread."""
        try:
            from rf4_assistant.core.bot import FishingBot
            
            bot = FishingBot(
                profile=self.profile_menu.get().lower(),
                collect_data=self.data_var.get()
            )
            
            self._log("Bot started. Press Stop to end.")
            
            # Simplified demo loop
            import time
            import random
            
            casts = bites = landed = kept = released = 0
            
            while self._bot_running:
                # Simulate fishing
                casts += 1
                self._update_stat("casts", casts)
                self._log(f"Cast #{casts}...")
                
                time.sleep(2)
                
                if not self._bot_running:
                    break
                
                # Simulate bite (70% chance)
                if random.random() < 0.7:
                    bites += 1
                    self._update_stat("bites", bites)
                    self._log("Fish hooked!")
                    
                    time.sleep(1)
                    
                    # Simulate landing (80% chance)
                    if random.random() < 0.8:
                        landed += 1
                        self._update_stat("landed", landed)
                        
                        # Keep or release
                        if random.random() < 0.7:
                            kept += 1
                            self._update_stat("kept", kept)
                            self._log("Fish kept!")
                        else:
                            released += 1
                            self._update_stat("released", released)
                            self._log("Fish released!")
                    else:
                        self._log("Fish escaped!")
                else:
                    self._log("No bite, recasting...")
                
                time.sleep(1)
            
        except Exception as e:
            self._log(f"Error: {e}")
            logger.error(f"Bot error: {e}")
        finally:
            # Ensure UI is reset
            if self._bot_running:
                self.after(0, self.stop_bot)
    
    def _log(self, message: str) -> None:
        """Add message to log display."""
        def update():
            self.log_display.configure(state="normal")
            self.log_display.insert("end", f"{message}\n")
            self.log_display.see("end")
            self.log_display.configure(state="disabled")
        
        self.after(0, update)
    
    def _update_stat(self, name: str, value: int) -> None:
        """Update a stat display."""
        def update():
            if name in self.stat_labels:
                self.stat_labels[name].configure(text=str(value))
        
        self.after(0, update)
    
    def on_show(self) -> None:
        """Called when frame becomes visible."""
        pass
