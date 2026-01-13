"""Auto Fishing Script.

Run this to start automatic fishing in Russian Fishing 4.

Usage:
    python scripts/auto_fish.py [--power 100] [--keep-all]
"""

import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from rich.console import Console
from rich.panel import Panel
from datetime import datetime

console = Console()


def main():
    parser = argparse.ArgumentParser(description="RF4 Auto Fishing")
    parser.add_argument("--power", type=int, default=100, help="Cast power (0-100)")
    parser.add_argument("--keep-all", action="store_true", help="Keep all fish")
    parser.add_argument("--tag-only", action="store_true", help="Release all fish")
    parser.add_argument("--debug", action="store_true", help="Debug mode")
    args = parser.parse_args()
    
    console.print(Panel.fit(
        "[bold cyan]RF4 Auto Fishing[/bold cyan]\n"
        f"[dim]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]\n"
        "[yellow]Press Ctrl+C to stop[/yellow]",
        border_style="blue"
    ))
    
    # Check game
    from rf4_assistant.services.window import Window
    
    window = Window()
    if not window.is_game_running():
        console.print("[red]Game not running! Start RF4 first.[/red]")
        return
    
    console.print(f"[green]Game found![/green] Resolution: {window.get_resolution_str()}")
    
    if not window.is_size_supported():
        console.print(f"[yellow]Warning: Resolution {window.get_resolution_str()} may not be fully supported[/yellow]")
    
    # Initialize bot
    from rf4_assistant.core.bot import FishingBot, BotConfig
    
    def on_status(status: str):
        console.print(f"[cyan]Status:[/cyan] {status}")
    
    def on_stats(stats):
        console.print(f"[dim]Casts: {stats.casts} | Bites: {stats.bites} | Landed: {stats.landed} | Kept: {stats.kept}[/dim]")
    
    bot = FishingBot(
        profile="default",
        collect_data=True,
        on_status_change=on_status,
        on_stats_change=on_stats
    )
    
    # Configure
    bot.config.cast_power = args.power
    bot.config.tag_only = args.tag_only
    
    console.print(f"\n[yellow]Starting in 3 seconds...[/yellow]")
    console.print(f"[dim]Power: {args.power}%, Tag only: {args.tag_only}[/dim]")
    
    import time
    time.sleep(3)
    
    # Start
    try:
        bot.start()
    except KeyboardInterrupt:
        console.print("\n[yellow]Stopping...[/yellow]")
    finally:
        bot.stop()


if __name__ == "__main__":
    main()
