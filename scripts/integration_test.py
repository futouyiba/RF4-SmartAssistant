"""RF4 Smart Assistant - Integration Test Script.

This script tests the integration with Russian Fishing 4 game.
Run this while the game is running to verify functionality.

Usage:
    python scripts/integration_test.py
"""

import sys
import time
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from loguru import logger
from rich import print
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

console = Console()


def test_window_service():
    """Test window detection service."""
    console.rule("[bold blue]Testing Window Service")
    
    from rf4_assistant.services.window import Window
    
    window = Window()
    
    results = {
        "Game Running": window.is_game_running(),
        "Window Handle": window._hwnd if hasattr(window, '_hwnd') else "N/A",
        "Resolution": window.get_resolution_str() if window.is_game_running() else "N/A",
        "Size Supported": window.is_size_supported() if window.is_game_running() else False,
    }
    
    table = Table(title="Window Service", box=box.ROUNDED)
    table.add_column("Test", style="cyan")
    table.add_column("Result", style="green")
    
    for key, value in results.items():
        status = "✅" if value and value != "N/A" else "❌"
        table.add_row(f"{status} {key}", str(value))
    
    console.print(table)
    
    if not results["Game Running"]:
        console.print("[red]⚠️ Game not running! Please start Russian Fishing 4[/red]")
        return False
    
    return results["Game Running"]


def test_resource_loader():
    """Test resource loader."""
    console.rule("[bold blue]Testing Resource Loader")
    
    from rf4_assistant.resources import ResourceLoader, get_resources
    
    resources = get_resources("en")
    
    # List available images
    images = resources.list_images()
    
    console.print(f"[green]Found {len(images)} template images[/green]")
    console.print(f"[dim]First 10: {', '.join(images[:10])}...[/dim]")
    
    # Test loading
    fish_icon = resources.get_template("fish_icon")
    keep_icon = resources.get_template("keep")
    
    results = {
        "Images Found": len(images),
        "fish_icon Loaded": fish_icon is not None,
        "keep Loaded": keep_icon is not None,
    }
    
    table = Table(title="Resource Loader", box=box.ROUNDED)
    table.add_column("Test", style="cyan")
    table.add_column("Result", style="green")
    
    for key, value in results.items():
        status = "✅" if value else "❌"
        table.add_row(f"{status} {key}", str(value))
    
    console.print(table)
    
    return len(images) > 0


def test_detection_service():
    """Test detection service."""
    console.rule("[bold blue]Testing Detection Service")
    
    from rf4_assistant.services.window import Window
    from rf4_assistant.services.detection import Detection
    
    window = Window()
    
    if not window.is_game_running():
        console.print("[red]Game not running, skipping detection tests[/red]")
        return False
    
    detection = Detection(window=window)
    
    console.print("[yellow]Running detection tests (5 seconds)...[/yellow]")
    console.print("[dim]Look at the game screen - we'll detect current state[/dim]")
    
    # Take multiple readings
    readings = []
    for i in range(5):
        reading = {
            "fish_hooked": detection.is_fish_hooked(),
            "fish_captured": detection.is_fish_captured(),
            "tackle_broken": detection.is_tackle_broken(),
            "disconnected": detection.is_disconnected(),
            "keepnet_full": detection.is_keepnet_full(),
        }
        readings.append(reading)
        console.print(f"  [{i+1}/5] Fish: {reading['fish_hooked']}, Captured: {reading['fish_captured']}")
        time.sleep(1)
    
    # Show summary
    table = Table(title="Detection Results", box=box.ROUNDED)
    table.add_column("State", style="cyan")
    table.add_column("Detected", style="green")
    
    final = readings[-1]
    for key, value in final.items():
        status = "🟢" if value else "⚫"
        table.add_row(f"{status} {key.replace('_', ' ').title()}", str(value))
    
    console.print(table)
    
    return True


def test_ocr_service():
    """Test OCR service."""
    console.rule("[bold blue]Testing OCR Service")
    
    try:
        from rf4_assistant.services.ocr import OCRService, OCR_AVAILABLE
        
        if not OCR_AVAILABLE:
            console.print("[yellow]OCR dependencies not installed, skipping[/yellow]")
            return False
        
        console.print("[yellow]Initializing OCR (may take 10-30 seconds)...[/yellow]")
        
        ocr = OCRService()
        
        console.print("[green]OCR Service initialized![/green]")
        console.print(f"[dim]GPU: {ocr._use_gpu}[/dim]")
        
        # Test screen capture
        console.print("[yellow]Capturing screen region...[/yellow]")
        
        # Capture a test region (top-left corner)
        img = ocr.capture_region((100, 100, 300, 50), filename="test_capture.png")
        
        if img is not None:
            console.print(f"[green]Captured image shape: {img.shape}[/green]")
            console.print("[dim]Saved to test_capture.png[/dim]")
            
            # Try OCR
            texts, raw = ocr.recognize(img)
            console.print(f"[cyan]OCR Result: {texts}[/cyan]")
        else:
            console.print("[red]Screen capture failed[/red]")
        
        return True
        
    except Exception as e:
        console.print(f"[red]OCR Error: {e}[/red]")
        return False


def test_player_service():
    """Test player service (non-destructive)."""
    console.rule("[bold blue]Testing Player Service")
    
    try:
        from rf4_assistant.services.player import PlayerActions, PLAYER_AVAILABLE
        
        if not PLAYER_AVAILABLE:
            console.print("[yellow]Player dependencies not installed, skipping[/yellow]")
            return False
        
        player = PlayerActions()
        
        console.print("[green]Player Service initialized![/green]")
        console.print("[yellow]⚠️ Skipping input tests to avoid game interference[/yellow]")
        
        # Just verify initialization
        results = {
            "Service Available": True,
            "Click Lock": player.click_lock,
        }
        
        table = Table(title="Player Service", box=box.ROUNDED)
        table.add_column("Test", style="cyan")
        table.add_column("Result", style="green")
        
        for key, value in results.items():
            status = "✅" if value or value is False else "❌"
            table.add_row(f"{status} {key}", str(value))
        
        console.print(table)
        
        return True
        
    except Exception as e:
        console.print(f"[red]Player Error: {e}[/red]")
        return False


def test_config_service():
    """Test configuration service."""
    console.rule("[bold blue]Testing Config Service")
    
    from rf4_assistant.config import ConfigManager, get_config
    
    config = get_config()
    
    results = {
        "Profile": config.config.profile_name,
        "Cast Power": config.get("bot.cast_power"),
        "OCR Language": config.get("ocr.language"),
        "Theme": config.get("display.theme"),
    }
    
    table = Table(title="Configuration", box=box.ROUNDED)
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")
    
    for key, value in results.items():
        table.add_row(key, str(value))
    
    console.print(table)
    
    return True


def run_all_tests():
    """Run all integration tests."""
    console.print(Panel.fit(
        "[bold cyan]RF4 Smart Assistant - Integration Test[/bold cyan]\n"
        f"[dim]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]",
        border_style="blue"
    ))
    
    console.print("\n[yellow]Make sure Russian Fishing 4 is running![/yellow]\n")
    
    results = {}
    
    # Run tests
    results["Window"] = test_window_service()
    console.print()
    
    results["Resources"] = test_resource_loader()
    console.print()
    
    results["Config"] = test_config_service()
    console.print()
    
    if results["Window"]:
        results["Detection"] = test_detection_service()
        console.print()
        
        results["OCR"] = test_ocr_service()
        console.print()
        
        results["Player"] = test_player_service()
        console.print()
    
    # Summary
    console.rule("[bold green]Summary")
    
    table = Table(title="Test Results", box=box.HEAVY)
    table.add_column("Service", style="cyan")
    table.add_column("Status", style="green")
    
    for service, passed in results.items():
        status = "[green]✅ PASS[/green]" if passed else "[red]❌ FAIL[/red]"
        table.add_row(service, status)
    
    console.print(table)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    if passed == total:
        console.print(f"\n[bold green]All {total} tests passed! ✨[/bold green]")
    else:
        console.print(f"\n[yellow]{passed}/{total} tests passed[/yellow]")
    
    return results


if __name__ == "__main__":
    try:
        run_all_tests()
    except KeyboardInterrupt:
        console.print("\n[yellow]Test interrupted[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()
