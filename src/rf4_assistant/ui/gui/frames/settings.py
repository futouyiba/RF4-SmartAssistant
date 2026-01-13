"""Settings Frame.

Application settings interface.
"""

import customtkinter as ctk
from typing import Optional


class SettingsFrame(ctk.CTkFrame):
    """Settings frame.
    
    Provides:
    - Bot configuration
    - OCR settings
    - Display options
    - About info
    """
    
    def __init__(self, parent):
        super().__init__(parent, corner_radius=10)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self._create_header()
        self._create_settings()
    
    def _create_header(self) -> None:
        """Create header section."""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        
        title = ctk.CTkLabel(
            header,
            text="⚙️ Settings",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(anchor="w")
        
        subtitle = ctk.CTkLabel(
            header,
            text="Configure your preferences",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        subtitle.pack(anchor="w", pady=(5, 0))
    
    def _create_settings(self) -> None:
        """Create settings sections."""
        # Scrollable container
        settings_scroll = ctk.CTkScrollableFrame(
            self,
            corner_radius=10,
            fg_color="transparent"
        )
        settings_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        settings_scroll.grid_columnconfigure(0, weight=1)
        
        # Bot Settings
        bot_section = self._create_section(settings_scroll, "Bot Settings", 0)
        
        # Cast Power
        cast_frame = ctk.CTkFrame(bot_section, fg_color="transparent")
        cast_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(cast_frame, text="Cast Power:").pack(side="left")
        self.cast_slider = ctk.CTkSlider(cast_frame, from_=0, to=100, number_of_steps=20)
        self.cast_slider.set(100)
        self.cast_slider.pack(side="left", padx=10, expand=True, fill="x")
        self.cast_value = ctk.CTkLabel(cast_frame, text="100%", width=50)
        self.cast_value.pack(side="left")
        self.cast_slider.configure(command=lambda v: self.cast_value.configure(text=f"{int(v)}%"))
        
        # ClickLock
        self.clicklock_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            bot_section,
            text="Enable ClickLock (for mouse hold)",
            variable=self.clicklock_var
        ).pack(anchor="w", pady=5)
        
        # Auto Coffee
        self.coffee_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            bot_section,
            text="Auto drink coffee during fights",
            variable=self.coffee_var
        ).pack(anchor="w", pady=5)
        
        # OCR Settings
        ocr_section = self._create_section(settings_scroll, "OCR Settings", 1)
        
        # Language
        lang_frame = ctk.CTkFrame(ocr_section, fg_color="transparent")
        lang_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(lang_frame, text="OCR Language:").pack(side="left")
        self.lang_menu = ctk.CTkOptionMenu(
            lang_frame,
            values=["English", "Russian", "Chinese"],
            width=150
        )
        self.lang_menu.pack(side="left", padx=10)
        
        # GPU
        self.gpu_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            ocr_section,
            text="Use GPU for OCR (if available)",
            variable=self.gpu_var
        ).pack(anchor="w", pady=5)
        
        # Data Settings
        data_section = self._create_section(settings_scroll, "Data Settings", 2)
        
        # Auto save
        self.autosave_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            data_section,
            text="Auto-save catches to database",
            variable=self.autosave_var
        ).pack(anchor="w", pady=5)
        
        # Database path
        db_frame = ctk.CTkFrame(data_section, fg_color="transparent")
        db_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(db_frame, text="Database:").pack(side="left")
        self.db_entry = ctk.CTkEntry(db_frame, placeholder_text="data/databases/catches.db")
        self.db_entry.pack(side="left", padx=10, expand=True, fill="x")
        ctk.CTkButton(
            db_frame,
            text="Browse",
            width=70,
            fg_color=("gray70", "gray30"),
            command=self._browse_db
        ).pack(side="left")
        
        # Display Settings
        display_section = self._create_section(settings_scroll, "Display Settings", 3)
        
        # Theme
        theme_frame = ctk.CTkFrame(display_section, fg_color="transparent")
        theme_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(theme_frame, text="Theme:").pack(side="left")
        self.theme_menu = ctk.CTkOptionMenu(
            theme_frame,
            values=["Blue", "Green", "Dark-Blue"],
            width=150,
            command=self._change_theme
        )
        self.theme_menu.pack(side="left", padx=10)
        
        # About Section
        about_section = self._create_section(settings_scroll, "About", 4)
        
        about_text = ctk.CTkLabel(
            about_section,
            text="RF4 Smart Assistant\n"
                 "Version: 0.1.0-dev\n\n"
                 "An integrated auto-fishing and data collection tool\n"
                 "for Russian Fishing 4.\n\n"
                 "Based on:\n"
                 "• RussianFishing4Script by Derek Lee\n"
                 "• Russian-fishing-4-data-syphon",
            justify="left",
            anchor="w"
        )
        about_text.pack(anchor="w", pady=5)
        
        # Save button
        save_frame = ctk.CTkFrame(settings_scroll, fg_color="transparent")
        save_frame.grid(row=5, column=0, sticky="ew", pady=20)
        
        save_btn = ctk.CTkButton(
            save_frame,
            text="💾 Save Settings",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=45,
            width=200,
            command=self._save_settings
        )
        save_btn.pack()
    
    def _create_section(
        self,
        parent,
        title: str,
        row: int
    ) -> ctk.CTkFrame:
        """Create a settings section."""
        section = ctk.CTkFrame(parent, corner_radius=10)
        section.grid(row=row, column=0, sticky="ew", pady=10)
        
        # Title
        title_label = ctk.CTkLabel(
            section,
            text=title,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(anchor="w", padx=15, pady=(15, 10))
        
        # Content frame
        content = ctk.CTkFrame(section, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=(0, 15))
        
        return content
    
    def _browse_db(self) -> None:
        """Browse for database file."""
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(
            defaultextension=".db",
            filetypes=[("SQLite Database", "*.db")]
        )
        if path:
            self.db_entry.delete(0, "end")
            self.db_entry.insert(0, path)
    
    def _change_theme(self, theme: str) -> None:
        """Change color theme."""
        theme_map = {
            "Blue": "blue",
            "Green": "green",
            "Dark-Blue": "dark-blue"
        }
        ctk.set_default_color_theme(theme_map.get(theme, "blue"))
    
    def _save_settings(self) -> None:
        """Save settings to config."""
        # TODO: Implement actual saving
        print("Settings saved!")
    
    def on_show(self) -> None:
        """Called when frame becomes visible."""
        pass
