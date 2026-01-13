"""Fishing Scenario Test Script.

Tests the detection and bot functionality with actual fishing scenarios.
Run this while actively fishing in the game.

Usage:
    python scripts/fishing_test.py
"""

import sys
import time
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich import box

console = Console()


def monitor_fishing_state():
    """Monitor fishing state in real-time."""
    console.print(Panel.fit(
        "[bold cyan]RF4 Fishing Monitor[/bold cyan]\n"
        f"[dim]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]\n"
        "[yellow]Press Ctrl+C to stop[/yellow]",
        border_style="blue"
    ))
    
    # Check game window
    from rf4_assistant.services.window import Window
    
    window = Window()
    if not window.is_game_running():
        console.print("[red]Game not running![/red]")
        return
    
    console.print(f"[green]Game found![/green] Resolution: {window.get_resolution_str()}")
    
    # Initialize detection
    from rf4_assistant.services.detection import Detection
    
    detection = Detection(window=window)
    
    # Monitor loop
    console.print("\n[cyan]Monitoring fishing state... (Go fish in the game!)[/cyan]\n")
    
    event_log = []
    last_state = {}
    
    try:
        while True:
            current_state = {
                "Fish Hooked": detection.is_fish_hooked(),
                "Fish Captured": detection.is_fish_captured(),
                "Tackle Broken": detection.is_tackle_broken(),
                "Disconnected": detection.is_disconnected(),
                "Keepnet Full": detection.is_keepnet_full(),
            }
            
            # Detect state changes
            for key, value in current_state.items():
                if key in last_state and last_state[key] != value:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    event = f"[{timestamp}] {key}: {last_state[key]} → {value}"
                    event_log.append(event)
                    
                    if value:
                        console.print(f"[green]🎣 {key} = TRUE[/green]")
                    else:
                        console.print(f"[dim]{key} = False[/dim]")
            
            last_state = current_state.copy()
            
            # Build status table
            table = Table(title="Current State", box=box.SIMPLE)
            table.add_column("Detection", style="cyan")
            table.add_column("Status", style="green")
            
            for key, value in current_state.items():
                icon = "🟢" if value else "⚫"
                table.add_row(f"{icon} {key}", str(value))
            
            # Print status (clear and reprint)
            console.print(table)
            
            time.sleep(0.5)
            
            # Clear last output for clean display
            console.print("\033[F" * (len(current_state) + 4), end="")
            
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Monitoring stopped[/yellow]")
        
        if event_log:
            console.print("\n[cyan]Event Log:[/cyan]")
            for event in event_log[-20:]:  # Last 20 events
                console.print(f"  {event}")


def test_single_fishing_cycle():
    """Test a single fishing detection cycle."""
    console.print(Panel.fit(
        "[bold cyan]RF4 Single Cycle Test[/bold cyan]\n"
        f"[dim]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]",
        border_style="blue"
    ))
    
    from rf4_assistant.services.window import Window
    from rf4_assistant.services.detection import Detection
    
    window = Window()
    if not window.is_game_running():
        console.print("[red]Game not running![/red]")
        return
    
    detection = Detection(window=window)
    
    console.print("[yellow]Waiting for fish to bite (30 seconds max)...[/yellow]")
    console.print("[dim]Cast your line in the game![/dim]\n")
    
    # Wait for bite
    start = time.time()
    detected_bite = False
    
    while time.time() - start < 30:
        if detection.is_fish_hooked():
            detected_bite = True
            console.print("[green]🎣 FISH HOOKED![/green]")
            break
        time.sleep(0.2)
        elapsed = int(time.time() - start)
        console.print(f"\r  Waiting... {elapsed}s", end="")
    
    if not detected_bite:
        console.print("\n[yellow]No bite detected in 30 seconds[/yellow]")
        return
    
    # Wait for capture
    console.print("\n[yellow]Waiting for fish capture...[/yellow]")
    
    start = time.time()
    detected_capture = False
    
    while time.time() - start < 60:
        if detection.is_fish_captured():
            detected_capture = True
            console.print("[green]✅ FISH CAPTURED![/green]")
            break
        
        if detection.is_tackle_broken():
            console.print("[red]❌ Tackle broken![/red]")
            return
        
        time.sleep(0.3)
        elapsed = int(time.time() - start)
        console.print(f"\r  Fighting... {elapsed}s", end="")
    
    if detected_capture:
        console.print("\n[green]Fishing cycle completed successfully![/green]")
    else:
        console.print("\n[yellow]Capture not detected within timeout[/yellow]")


def main():
    """Main entry point."""
    console.print("\n[bold]RF4 Fishing Test[/bold]")
    console.print("1. Monitor mode (continuous)")
    console.print("2. Single cycle test")
    
    try:
        choice = console.input("\n[cyan]Choose mode (1/2): [/cyan]")
        
        if choice == "1":
            monitor_fishing_state()
        elif choice == "2":
            test_single_fishing_cycle()
        else:
            console.print("[yellow]Invalid choice[/yellow]")
    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled[/yellow]")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()
