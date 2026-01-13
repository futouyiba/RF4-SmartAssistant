"""Data Frame.

Data viewing and analysis interface.
"""

import customtkinter as ctk
from typing import Optional, List


class DataFrame(ctk.CTkFrame):
    """Data viewing frame.
    
    Provides:
    - Recent catches table
    - Search and filter
    - Export options
    - Statistics summary
    """
    
    def __init__(self, parent):
        super().__init__(parent, corner_radius=10)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self._create_header()
        self._create_toolbar()
        self._create_table()
        self._create_summary()
    
    def _create_header(self) -> None:
        """Create header section."""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        
        title = ctk.CTkLabel(
            header,
            text="📊 Fishing Data",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(anchor="w")
        
        subtitle = ctk.CTkLabel(
            header,
            text="View and analyze your catch history",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        subtitle.pack(anchor="w", pady=(5, 0))
    
    def _create_toolbar(self) -> None:
        """Create toolbar with search and filters."""
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        toolbar.grid_columnconfigure(1, weight=1)
        
        # Search
        search_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        search_frame.grid(row=0, column=0, sticky="w")
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search fish...",
            width=200
        )
        self.search_entry.pack(side="left", padx=(0, 10))
        
        search_btn = ctk.CTkButton(
            search_frame,
            text="Search",
            width=80,
            command=self._on_search
        )
        search_btn.pack(side="left")
        
        # Filters
        filter_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        filter_frame.grid(row=0, column=1, sticky="e")
        
        # Map filter
        ctk.CTkLabel(filter_frame, text="Map:").pack(side="left", padx=5)
        self.map_filter = ctk.CTkOptionMenu(
            filter_frame,
            values=["All Maps", "Old Burg", "Mosquito Lake", "Sura River"],
            width=120
        )
        self.map_filter.pack(side="left", padx=5)
        
        # Export button
        export_btn = ctk.CTkButton(
            filter_frame,
            text="📥 Export",
            width=100,
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray40"),
            command=self._on_export
        )
        export_btn.pack(side="left", padx=(15, 0))
    
    def _create_table(self) -> None:
        """Create data table."""
        table_frame = ctk.CTkFrame(self, corner_radius=10)
        table_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(1, weight=1)
        
        # Column headers
        header_frame = ctk.CTkFrame(table_frame, fg_color=("gray85", "gray20"))
        header_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        columns = ["Time", "Fish", "Weight", "Map", "Bait", "Action"]
        col_widths = [100, 150, 80, 120, 120, 80]
        
        for i, (col, width) in enumerate(zip(columns, col_widths)):
            header_frame.grid_columnconfigure(i, weight=1 if col == "Fish" else 0)
            label = ctk.CTkLabel(
                header_frame,
                text=col,
                font=ctk.CTkFont(size=12, weight="bold"),
                width=width
            )
            label.grid(row=0, column=i, padx=10, pady=8)
        
        # Data rows (scrollable)
        self.data_scroll = ctk.CTkScrollableFrame(
            table_frame,
            corner_radius=0,
            fg_color="transparent"
        )
        self.data_scroll.grid(row=1, column=0, sticky="nsew", padx=5, pady=(0, 5))
        
        for i in range(len(columns)):
            self.data_scroll.grid_columnconfigure(
                i,
                weight=1 if columns[i] == "Fish" else 0
            )
        
        # Placeholder
        placeholder = ctk.CTkLabel(
            self.data_scroll,
            text="No data yet\n\nStart fishing to collect data!",
            font=ctk.CTkFont(size=14),
            text_color="gray",
            justify="center"
        )
        placeholder.grid(row=0, column=0, columnspan=6, pady=50)
    
    def _create_summary(self) -> None:
        """Create summary statistics."""
        summary_frame = ctk.CTkFrame(self, fg_color="transparent")
        summary_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        summary_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Total catches
        total_frame = ctk.CTkFrame(summary_frame, corner_radius=8)
        total_frame.grid(row=0, column=0, padx=5, sticky="ew")
        
        ctk.CTkLabel(
            total_frame,
            text="Total Catches",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(pady=(10, 2))
        
        ctk.CTkLabel(
            total_frame,
            text="0",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(pady=(0, 10))
        
        # Total weight
        weight_frame = ctk.CTkFrame(summary_frame, corner_radius=8)
        weight_frame.grid(row=0, column=1, padx=5, sticky="ew")
        
        ctk.CTkLabel(
            weight_frame,
            text="Total Weight",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(pady=(10, 2))
        
        ctk.CTkLabel(
            weight_frame,
            text="0 kg",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(pady=(0, 10))
        
        # Top fish
        top_frame = ctk.CTkFrame(summary_frame, corner_radius=8)
        top_frame.grid(row=0, column=2, padx=5, sticky="ew")
        
        ctk.CTkLabel(
            top_frame,
            text="Most Caught",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(pady=(10, 2))
        
        ctk.CTkLabel(
            top_frame,
            text="-",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(0, 10))
    
    def _on_search(self) -> None:
        """Handle search."""
        query = self.search_entry.get()
        # TODO: Implement search
        print(f"Searching for: {query}")
    
    def _on_export(self) -> None:
        """Handle export."""
        # TODO: Implement export
        print("Export clicked")
    
    def on_show(self) -> None:
        """Called when frame becomes visible."""
        self._load_data()
    
    def _load_data(self) -> None:
        """Load data from storage."""
        # TODO: Load actual data
        pass
