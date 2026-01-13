"""GUI Main Application.

Modern GUI interface for RF4 Smart Assistant using CustomTkinter.
"""

import customtkinter as ctk
from typing import Optional, Callable
from loguru import logger
import threading
import sys

from rf4_assistant.version import __version__
from rf4_assistant.ui.gui.frames.home import HomeFrame
from rf4_assistant.ui.gui.frames.bot import BotFrame
from rf4_assistant.ui.gui.frames.data import DataFrame
from rf4_assistant.ui.gui.frames.settings import SettingsFrame


# Appearance settings
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    """Main application window.
    
    Attributes:
        width: Window width
        height: Window height
        current_frame: Currently displayed frame
    """
    
    WIDTH = 1000
    HEIGHT = 700
    
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title(f"RF4 Smart Assistant v{__version__}")
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}")
        self.minsize(800, 600)
        
        # Center window
        self._center_window()
        
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self._create_sidebar()
        
        # Create frames
        self.frames = {}
        self._create_frames()
        
        # Show home by default
        self.current_frame: Optional[str] = None
        self.show_frame("home")
        
        # Bind close event
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        logger.info("GUI initialized")
    
    def _center_window(self) -> None:
        """Center window on screen."""
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - self.WIDTH) // 2
        y = (screen_height - self.HEIGHT) // 2
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}+{x}+{y}")
    
    def _create_sidebar(self) -> None:
        """Create navigation sidebar."""
        # Sidebar frame
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(6, weight=1)
        
        # Logo/Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="RF4 Assistant",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.version_label = ctk.CTkLabel(
            self.sidebar,
            text=f"v{__version__}",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.version_label.grid(row=1, column=0, padx=20, pady=(0, 20))
        
        # Navigation buttons
        self.nav_buttons = {}
        
        nav_items = [
            ("home", "🏠 Home", 2),
            ("bot", "🎣 Fishing Bot", 3),
            ("data", "📊 Data", 4),
            ("settings", "⚙️ Settings", 5),
        ]
        
        for name, text, row in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                font=ctk.CTkFont(size=14),
                height=40,
                corner_radius=8,
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                anchor="w",
                command=lambda n=name: self.show_frame(n)
            )
            btn.grid(row=row, column=0, padx=10, pady=5, sticky="ew")
            self.nav_buttons[name] = btn
        
        # Appearance mode
        self.appearance_label = ctk.CTkLabel(
            self.sidebar,
            text="Appearance:",
            anchor="w"
        )
        self.appearance_label.grid(row=7, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.appearance_menu = ctk.CTkOptionMenu(
            self.sidebar,
            values=["Dark", "Light", "System"],
            command=self._change_appearance
        )
        self.appearance_menu.grid(row=8, column=0, padx=20, pady=(5, 20), sticky="ew")
        self.appearance_menu.set("Dark")
    
    def _create_frames(self) -> None:
        """Create all content frames."""
        self.frames["home"] = HomeFrame(self)
        self.frames["bot"] = BotFrame(self)
        self.frames["data"] = DataFrame(self)
        self.frames["settings"] = SettingsFrame(self)
        
        # Position all frames
        for frame in self.frames.values():
            frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
    
    def show_frame(self, name: str) -> None:
        """Show a specific frame.
        
        Args:
            name: Frame name to show
        """
        if name not in self.frames:
            logger.warning(f"Unknown frame: {name}")
            return
        
        # Update button states
        for btn_name, btn in self.nav_buttons.items():
            if btn_name == name:
                btn.configure(fg_color=("gray75", "gray25"))
            else:
                btn.configure(fg_color="transparent")
        
        # Show frame
        self.frames[name].tkraise()
        self.current_frame = name
        
        # Notify frame it's now visible
        if hasattr(self.frames[name], "on_show"):
            self.frames[name].on_show()
    
    def _change_appearance(self, mode: str) -> None:
        """Change appearance mode.
        
        Args:
            mode: "Dark", "Light", or "System"
        """
        ctk.set_appearance_mode(mode.lower())
    
    def _on_closing(self) -> None:
        """Handle window close."""
        # Stop bot if running
        if "bot" in self.frames and hasattr(self.frames["bot"], "stop_bot"):
            self.frames["bot"].stop_bot()
        
        logger.info("Application closing")
        self.destroy()


def main():
    """Start the GUI application."""
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
