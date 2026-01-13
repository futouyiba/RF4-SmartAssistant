"""CLI Main Entry Point for RF4 Smart Assistant."""

import argparse
import sys
from rich import print
from rich.table import Table
from rich import box

from rf4_assistant.version import __version__


LOGO = """
██████╗ ███████╗██╗  ██╗
██╔══██╗██╔════╝██║  ██║
██████╔╝█████╗  ███████║
██╔══██╗██╔══╝  ╚════██║
██║  ██║██║          ██║
╚═╝  ╚═╝╚═╝          ╚═╝
Smart Assistant
"""

FEATURES = [
    {"id": 0, "name": "Fishing Bot", "command": "bot"},
    {"id": 1, "name": "Data Viewer", "command": "data"},
    {"id": 2, "name": "Analytics", "command": "analytics"},
    {"id": 3, "name": "Settings", "command": "settings"},
]


def setup_parser() -> argparse.ArgumentParser:
    """Configure the argument parser."""
    parser = argparse.ArgumentParser(
        prog="rf4-assistant",
        description="RF4 Smart Assistant - Integrated fishing tool"
    )
    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"RF4 Smart Assistant v{__version__}"
    )
    
    subparsers = parser.add_subparsers(title="commands", dest="command")
    
    # Bot command
    bot_parser = subparsers.add_parser("bot", help="Start fishing bot")
    bot_parser.add_argument(
        "-p", "--profile",
        type=str,
        default="default",
        help="Profile name to use"
    )
    bot_parser.add_argument(
        "-d", "--data",
        action="store_true",
        help="Enable data collection"
    )
    
    # Data command
    data_parser = subparsers.add_parser("data", help="View collected data")
    data_parser.add_argument(
        "-n", "--limit",
        type=int,
        default=10,
        help="Number of records to show"
    )
    
    # Analytics command
    subparsers.add_parser("analytics", help="View analytics")
    
    # Settings command
    subparsers.add_parser("settings", help="Configure settings")
    
    # GUI command
    subparsers.add_parser("gui", help="Launch GUI application")
    
    return parser



def display_features():
    """Display available features."""
    table = Table(
        title="Select a feature",
        show_header=False,
        box=box.HEAVY,
        min_width=40
    )
    for feature in FEATURES:
        table.add_row(f"{feature['id']}. {feature['name']}")
    print(table)


def display_logo():
    """Display the logo."""
    print(f"[cyan]{LOGO}[/cyan]")


def get_user_choice() -> int:
    """Get user's feature choice."""
    print("[yellow]Enter feature number (q to quit):[/yellow]")
    while True:
        user_input = input(">>> ").strip()
        if user_input.lower() == 'q':
            print("Goodbye!")
            sys.exit(0)
        if user_input.isdigit() and 0 <= int(user_input) < len(FEATURES):
            return int(user_input)
        print("[red]Invalid input. Try again.[/red]")


def run_bot(args):
    """Run the fishing bot."""
    from rf4_assistant.core.bot import FishingBot
    
    print(f"[green]Starting bot with profile: {args.profile}[/green]")
    print(f"[green]Data collection: {'enabled' if args.data else 'disabled'}[/green]")
    
    bot = FishingBot(
        profile=args.profile,
        collect_data=args.data
    )
    try:
        bot.start()
    except KeyboardInterrupt:
        print("\n[yellow]Bot stopped by user[/yellow]")
        bot.stop()


def run_data(args):
    """Show collected data."""
    print(f"[cyan]Showing last {args.limit} records...[/cyan]")
    print("[yellow]Data viewer not yet implemented[/yellow]")


def run_analytics(args):
    """Show analytics."""
    print("[cyan]Analytics Dashboard[/cyan]")
    print("[yellow]Analytics not yet implemented[/yellow]")


def run_settings(args):
    """Configure settings."""
    print("[cyan]Settings[/cyan]")
    print("[yellow]Settings not yet implemented[/yellow]")


def main():
    """Main CLI entry point."""
    parser = setup_parser()
    args = parser.parse_args()
    
    display_logo()
    
    # If no command provided, show interactive menu
    if args.command is None:
        display_features()
        choice = get_user_choice()
        command = FEATURES[choice]["command"]
        
        # Re-parse with command
        sys.argv.append(command)
        args = parser.parse_args()
    
    # Route to appropriate function
    command_map = {
        "bot": run_bot,
        "data": run_data,
        "analytics": run_analytics,
        "settings": run_settings,
        "gui": run_gui,
    }
    
    handler = command_map.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()


def run_gui(args):
    """Launch GUI application."""
    print("[cyan]Launching GUI...[/cyan]")
    from rf4_assistant.ui.gui import main as gui_main
    gui_main()



if __name__ == "__main__":
    main()
