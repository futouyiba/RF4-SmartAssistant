"""Home Frame.

Welcome/dashboard view for RF4 Smart Assistant.
"""

import customtkinter as ctk
from typing import Optional
from datetime import datetime


class HomeFrame(ctk.CTkFrame):
    """Home/Dashboard frame.
    
    Shows:
    - Welcome message
    - Quick stats
    - Recent activity
    - Quick actions
    """
    
    def __init__(self, parent):
        super().__init__(parent, corner_radius=10)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self._create_header()
        self._create_stats()
        self._create_recent_activity()
        self._create_quick_actions()
    
    def _create_header(self) -> None:
        """Create welcome header."""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        
        # Welcome text
        welcome = ctk.CTkLabel(
            header,
            text="Welcome to RF4 Smart Assistant",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        welcome.pack(anchor="w")
        
        # Subtitle
        subtitle = ctk.CTkLabel(
            header,
            text="Your intelligent fishing companion",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        subtitle.pack(anchor="w", pady=(5, 0))
    
    def _create_stats(self) -> None:
        """Create stats cards."""
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        stats = [
            ("Total Catches", "0", "🐟"),
            ("Today's Catches", "0", "📅"),
            ("Best Weight", "0 g", "🏆"),
            ("Active Sessions", "0", "⏱️"),
        ]
        
        for i, (title, value, icon) in enumerate(stats):
            card = self._create_stat_card(stats_frame, title, value, icon)
            card.grid(row=0, column=i, padx=5, pady=5, sticky="nsew")
    
    def _create_stat_card(
        self,
        parent,
        title: str,
        value: str,
        icon: str
    ) -> ctk.CTkFrame:
        """Create a stat card widget."""
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid_columnconfigure(0, weight=1)
        
        # Icon
        icon_label = ctk.CTkLabel(
            card,
            text=icon,
            font=ctk.CTkFont(size=30)
        )
        icon_label.grid(row=0, column=0, padx=15, pady=(15, 5))
        
        # Value
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=24, weight="bold")
        )
        value_label.grid(row=1, column=0, padx=15, pady=5)
        
        # Title
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        title_label.grid(row=2, column=0, padx=15, pady=(0, 15))
        
        return card
    
    def _create_recent_activity(self) -> None:
        """Create recent activity section."""
        activity_frame = ctk.CTkFrame(self, corner_radius=10)
        activity_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        activity_frame.grid_columnconfigure(0, weight=1)
        activity_frame.grid_rowconfigure(1, weight=1)
        
        # Header
        header = ctk.CTkLabel(
            activity_frame,
            text="Recent Activity",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        header.grid(row=0, column=0, padx=15, pady=(15, 10), sticky="w")
        
        # Activity list
        activity_list = ctk.CTkScrollableFrame(
            activity_frame,
            corner_radius=5,
            fg_color="transparent"
        )
        activity_list.grid(row=1, column=0, padx=10, pady=(0, 15), sticky="nsew")
        activity_list.grid_columnconfigure(0, weight=1)
        
        # Placeholder message
        placeholder = ctk.CTkLabel(
            activity_list,
            text="No recent activity\n\nStart fishing to see your catches here!",
            font=ctk.CTkFont(size=14),
            text_color="gray",
            justify="center"
        )
        placeholder.grid(row=0, column=0, pady=50)
        
        self.activity_list = activity_list
    
    def _create_quick_actions(self) -> None:
        """Create quick action buttons."""
        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        actions_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Start Bot button
        start_btn = ctk.CTkButton(
            actions_frame,
            text="🎣 Start Fishing",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50,
            corner_radius=10,
            command=self._on_start_fishing
        )
        start_btn.grid(row=0, column=0, padx=5, sticky="ew")
        
        # View Data button
        data_btn = ctk.CTkButton(
            actions_frame,
            text="📊 View Data",
            font=ctk.CTkFont(size=16),
            height=50,
            corner_radius=10,
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray40"),
            command=self._on_view_data
        )
        data_btn.grid(row=0, column=1, padx=5, sticky="ew")
        
        # Settings button
        settings_btn = ctk.CTkButton(
            actions_frame,
            text="⚙️ Settings",
            font=ctk.CTkFont(size=16),
            height=50,
            corner_radius=10,
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray40"),
            command=self._on_settings
        )
        settings_btn.grid(row=0, column=2, padx=5, sticky="ew")
    
    def _on_start_fishing(self) -> None:
        """Handle start fishing button click."""
        self.master.show_frame("bot")
    
    def _on_view_data(self) -> None:
        """Handle view data button click."""
        self.master.show_frame("data")
    
    def _on_settings(self) -> None:
        """Handle settings button click."""
        self.master.show_frame("settings")
    
    def on_show(self) -> None:
        """Called when frame becomes visible."""
        self._update_stats()
    
    def _update_stats(self) -> None:
        """Update statistics display."""
        # TODO: Load actual stats from storage
        pass
