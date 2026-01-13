"""RF4 Smart Assistant - Main entry point.

Usage:
    python -m rf4_assistant [command] [options]
"""

import sys
from rf4_assistant.ui.cli.main import main as cli_main


def main():
    """Main entry point for RF4 Smart Assistant."""
    cli_main()


if __name__ == "__main__":
    sys.exit(main())
