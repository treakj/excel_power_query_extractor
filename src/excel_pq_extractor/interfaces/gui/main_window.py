"""
Main GUI window for Excel Power Query Extractor.

This module provides the main desktop application window using CustomTkinter
with modern UI design and interactive analysis capabilities.
"""

import asyncio
import tkinter as tk
from pathlib import Path
from typing import Optional

try:
    import customtkinter as ctk
    CTK_AVAILABLE = True
except ImportError:
    CTK_AVAILABLE = False

from ...utils.config import ConfigurationManager
from ...utils.logging import setup_logging, get_logger


logger = get_logger(__name__)


class MainWindow:
    """
    Main application window for the GUI interface.
    
    Provides file selection, processing options, progress tracking,
    and results visualization in a modern desktop interface.
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize the main window.
        
        Args:
            config_path: Optional path to configuration file
        """
        if not CTK_AVAILABLE:
            raise ImportError("CustomTkinter is required for GUI interface. Install with: pip install customtkinter")
        
        self.config_path = config_path
        self.config_manager: Optional[ConfigurationManager] = None
        
        # Initialize CustomTkinter
        ctk.set_appearance_mode("system")  # Modes: system (default), light, dark
        ctk.set_default_color_theme("blue")  # Themes: blue (default), dark-blue, green
        
        # Create main window
        self.root = ctk.CTk()
        self.root.title("Excel Power Query Extractor")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # Initialize UI components
        self._setup_ui()
        
        # Initialize application
        asyncio.create_task(self._initialize_app())
    
    def _setup_ui(self) -> None:
        """Set up the user interface components."""
        
        # Configure grid layout
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self._create_sidebar()
        
        # Create main content area
        self._create_main_content()
        
        # Create status bar
        self._create_status_bar()
    
    def _create_sidebar(self) -> None:
        """Create the sidebar with file selection and options."""
        
        # Sidebar frame
        self.sidebar_frame = ctk.CTkFrame(self.root, width=300, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)
        
        # Logo and title
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="Excel PQ Extractor",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        # File selection
        self.file_button = ctk.CTkButton(
            self.sidebar_frame,
            text="Select Excel File",
            command=self._select_file
        )
        self.file_button.grid(row=1, column=0, padx=20, pady=10)
        
        self.file_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="No file selected",
            wraplength=250
        )
        self.file_label.grid(row=2, column=0, padx=20, pady=(0, 10))
        
        # Processing options
        self.options_frame = ctk.CTkFrame(self.sidebar_frame)
        self.options_frame.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        
        self.options_label = ctk.CTkLabel(
            self.options_frame,
            text="Processing Options",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.options_label.grid(row=0, column=0, padx=10, pady=(10, 5))
        
        # Security scan option
        self.security_var = ctk.BooleanVar(value=True)
        self.security_checkbox = ctk.CTkCheckBox(
            self.options_frame,
            text="Security Scan",
            variable=self.security_var
        )
        self.security_checkbox.grid(row=1, column=0, padx=10, pady=5, sticky="w")
        
        # Dependency analysis option
        self.dependencies_var = ctk.BooleanVar(value=True)
        self.dependencies_checkbox = ctk.CTkCheckBox(
            self.options_frame,
            text="Dependency Analysis",
            variable=self.dependencies_var
        )
        self.dependencies_checkbox.grid(row=2, column=0, padx=10, pady=5, sticky="w")
        
        # Output format selection
        self.format_label = ctk.CTkLabel(
            self.options_frame,
            text="Output Formats:"
        )
        self.format_label.grid(row=3, column=0, padx=10, pady=(10, 5), sticky="w")
        
        self.json_var = ctk.BooleanVar(value=True)
        self.json_checkbox = ctk.CTkCheckBox(
            self.options_frame,
            text="JSON",
            variable=self.json_var
        )
        self.json_checkbox.grid(row=4, column=0, padx=20, pady=2, sticky="w")
        
        self.html_var = ctk.BooleanVar(value=False)
        self.html_checkbox = ctk.CTkCheckBox(
            self.options_frame,
            text="HTML",
            variable=self.html_var
        )
        self.html_checkbox.grid(row=5, column=0, padx=20, pady=2, sticky="w")
        
        self.excel_var = ctk.BooleanVar(value=False)
        self.excel_checkbox = ctk.CTkCheckBox(
            self.options_frame,
            text="Excel",
            variable=self.excel_var
        )
        self.excel_checkbox.grid(row=6, column=0, padx=20, pady=2, sticky="w")
        
        # Process button
        self.process_button = ctk.CTkButton(
            self.sidebar_frame,
            text="Analyze File",
            command=self._process_file,
            state="disabled"
        )
        self.process_button.grid(row=5, column=0, padx=20, pady=20)
    
    def _create_main_content(self) -> None:
        """Create the main content area with tabs."""
        
        # Main content frame
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # Create tabview
        self.tabview = ctk.CTkTabview(self.main_frame)
        self.tabview.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        
        # Add tabs
        self.tabview.add("Overview")
        self.tabview.add("Queries")
        self.tabview.add("Security")
        self.tabview.add("Dependencies")
        
        # Overview tab
        self.overview_text = ctk.CTkTextbox(
            self.tabview.tab("Overview"),
            wrap="word"
        )
        self.overview_text.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.overview_text.insert("0.0", "Select an Excel file to begin analysis...")
        
        # Configure tab grids
        for tab_name in ["Overview", "Queries", "Security", "Dependencies"]:
            self.tabview.tab(tab_name).grid_columnconfigure(0, weight=1)
            self.tabview.tab(tab_name).grid_rowconfigure(0, weight=1)
    
    def _create_status_bar(self) -> None:
        """Create the status bar at the bottom."""
        
        self.status_frame = ctk.CTkFrame(self.root, height=30)
        self.status_frame.grid(row=1, column=1, padx=20, pady=(0, 20), sticky="ew")
        
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Ready",
            anchor="w"
        )
        self.status_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        
        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(self.status_frame)
        self.progress_bar.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        self.progress_bar.set(0)
        
        self.status_frame.grid_columnconfigure(1, weight=1)
    
    def _select_file(self) -> None:
        """Handle file selection."""
        
        from tkinter import filedialog
        
        file_path = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=[
                ("Excel files", "*.xlsx *.xlsm *.xlsb"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.selected_file = Path(file_path)
            self.file_label.configure(text=f"Selected: {self.selected_file.name}")
            self.process_button.configure(state="normal")
            self._update_status(f"File selected: {self.selected_file.name}")
    
    def _process_file(self) -> None:
        """Handle file processing."""
        
        if not hasattr(self, 'selected_file'):
            return
        
        # TODO: Implement actual file processing
        # This would:
        # - Create processing options from UI settings
        # - Initialize orchestrator
        # - Process file asynchronously
        # - Update UI with results
        
        self._update_status("Processing file...")
        self.progress_bar.set(0.5)
        
        # Placeholder implementation
        self.overview_text.delete("0.0", "end")
        self.overview_text.insert("0.0", f"Processing {self.selected_file.name}...\n\nThis is a placeholder implementation.")
        
        self._update_status("Processing complete")
        self.progress_bar.set(1.0)
    
    def _update_status(self, message: str) -> None:
        """Update the status bar message."""
        self.status_label.configure(text=message)
        logger.debug("Status updated", message=message)
    
    async def _initialize_app(self) -> None:
        """Initialize the application asynchronously."""
        
        try:
            # Initialize configuration
            self.config_manager = ConfigurationManager(self.config_path)
            await self.config_manager.initialize()
            
            # Setup logging
            setup_logging(self.config_manager.get("logging", {}))
            
            self._update_status("Application initialized")
            logger.info("GUI application initialized successfully")
            
        except Exception as e:
            self._update_status(f"Initialization error: {e}")
            logger.error("GUI application initialization failed", error=str(e))
    
    def run(self) -> None:
        """Run the GUI application."""
        
        try:
            logger.info("Starting GUI application")
            self.root.mainloop()
        except Exception as e:
            logger.error("GUI application error", error=str(e))
            raise


def gui_main(config_path: Optional[Path] = None) -> None:
    """Main entry point for GUI interface."""
    
    try:
        app = MainWindow(config_path)
        app.run()
        
    except ImportError as e:
        print(f"GUI Error: {e}")
        print("To use the GUI interface, install the gui dependencies:")
        print("pip install excel-pq-extractor[gui]")
        return
        
    except Exception as e:
        print(f"GUI Error: {e}")
        return


if __name__ == '__main__':
    gui_main()