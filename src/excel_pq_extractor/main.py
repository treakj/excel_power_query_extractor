"""
Main application entry point for Excel Power Query Extractor.

This module provides the primary entry point for the application and coordinates
between different interfaces (CLI, GUI, API).
"""

import asyncio
import sys
from pathlib import Path
from typing import Optional

from .core.orchestrator import OrchestrationManager
from .utils.config import ConfigurationManager
from .utils.logging import setup_logging
from .interfaces.cli.main import cli_main
from .interfaces.gui.main_window import gui_main
from .interfaces.api.app import api_main


async def initialize_application(config_path: Optional[Path] = None) -> OrchestrationManager:
    """
    Initialize the application with configuration and logging.
    
    Args:
        config_path: Optional path to configuration file
        
    Returns:
        Initialized OrchestrationManager instance
    """
    # Initialize configuration
    config_manager = ConfigurationManager(config_path)
    await config_manager.initialize()
    
    # Setup logging
    setup_logging(config_manager.get("logging", {}))
    
    # Initialize orchestrator
    orchestrator = OrchestrationManager(config_manager)
    await orchestrator.initialize()
    
    return orchestrator


def main():
    """Main entry point for the application."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Excel Power Query Extractor and Analyzer",
        prog="excel-pq-extractor"
    )
    
    parser.add_argument(
        "--interface", "-i",
        choices=["cli", "gui", "api"],
        default="cli",
        help="Interface to launch (default: cli)"
    )
    
    parser.add_argument(
        "--config", "-c",
        type=Path,
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--version", "-v",
        action="version",
        version=f"Excel PQ Extractor {__import__('excel_pq_extractor').__version__}"
    )
    
    args = parser.parse_args()
    
    try:
        if args.interface == "cli":
            # CLI interface handles its own async loop
            cli_main(args.config)
        elif args.interface == "gui":
            # GUI interface handles its own async loop
            gui_main(args.config)
        elif args.interface == "api":
            # API interface handles its own async loop
            api_main(args.config)
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()