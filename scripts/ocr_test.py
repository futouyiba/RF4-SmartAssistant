"""OCR Test Script for Russian Fishing 4.

Tests OCR functionality with the running game.
"""

import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

console = Console()


def test_ocr_with_game():
    """Test OCR with the running game."""
    console.print(Panel.fit(
        "[bold cyan]RF4 OCR Test[/bold cyan]\n"
        f"[dim]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]",
        border_style="blue"
    ))
    
    # Check game window
    from rf4_assistant.services.window import Window
    
    window = Window()
    if not window.is_game_running():
        console.print("[red]Game not running![/red]")
        return
    
    console.print(f"[green]Game found![/green] Resolution: {window.get_resolution_str()}")
    
    # Initialize OCR
    console.print("\n[yellow]Initializing OCR (first time may download models ~100MB)...[/yellow]")
    
    from rf4_assistant.services.ocr import OCRService, OCR_AVAILABLE
    
    if not OCR_AVAILABLE:
        console.print("[red]OCR dependencies not available![/red]")
        return
    
    ocr = OCRService(language="en", use_gpu=False)
    console.print("[green]OCR initialized![/green]")
    
    # Define test regions (relative to game window)
    # These are approximate regions for common UI elements
    box_coords = window.get_box()
    width, height = box_coords[2], box_coords[3]
    
    # Common regions to test
    test_regions = {
        "Top Left (Map/Location)": (10, 10, 300, 50),
        "Top Center (Time/Weather)": (width//2 - 150, 10, 300, 50),
        "Bottom Left (Fish Info)": (10, height - 100, 400, 80),
        "Center (Dialog)": (width//2 - 200, height//2 - 50, 400, 100),
    }
    
    console.print("\n[cyan]Testing OCR on game regions...[/cyan]\n")
    
    results = []
    
    for region_name, region in test_regions.items():
        console.print(f"[dim]Capturing: {region_name}[/dim]")
        
        try:
            # Capture region
            img = ocr.capture_region(region)
            
            if img is None:
                results.append((region_name, "Capture failed", []))
                continue
            
            # Run OCR
            texts, raw = ocr.recognize(img)
            
            # Save image for debugging
            safe_name = region_name.replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
            filename = f"ocr_test_{safe_name}.png"
            ocr.capture_region(region, filename=filename)
            
            results.append((region_name, "OK", texts))
            
        except Exception as e:
            results.append((region_name, f"Error: {e}", []))
    
    # Display results
    table = Table(title="OCR Results", box=box.ROUNDED)
    table.add_column("Region", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Text Found", style="yellow")
    
    for region_name, status, texts in results:
        text_str = " | ".join(texts[:3]) if texts else "(none)"
        if len(texts) > 3:
            text_str += f" (+{len(texts)-3} more)"
        table.add_row(region_name, status, text_str)
    
    console.print(table)
    
    # Test parsers
    console.print("\n[cyan]Testing OCR Parsers...[/cyan]\n")
    
    from rf4_assistant.services.ocr.parser import (
        parse_weight, parse_time, parse_temperature, parse_weather
    )
    
    # Combine all found texts
    all_texts = []
    for _, _, texts in results:
        all_texts.extend(texts)
    
    parser_results = []
    
    for text in all_texts:
        weight = parse_weight(text)
        time = parse_time(text)
        temp = parse_temperature(text)
        weather = parse_weather(text)
        
        if any([weight, time, temp, weather]):
            parser_results.append({
                "text": text,
                "weight": weight,
                "time": time,
                "temp": temp,
                "weather": weather,
            })
    
    if parser_results:
        table = Table(title="Parser Results", box=box.ROUNDED)
        table.add_column("Original Text", style="cyan")
        table.add_column("Weight", style="green")
        table.add_column("Time", style="yellow")
        table.add_column("Temp", style="magenta")
        table.add_column("Weather", style="blue")
        
        for r in parser_results:
            table.add_row(
                r["text"][:30],
                str(r["weight"]) if r["weight"] else "-",
                r["time"] if r["time"] else "-",
                str(r["temp"]) if r["temp"] else "-",
                r["weather"] if r["weather"] else "-",
            )
        
        console.print(table)
    else:
        console.print("[yellow]No parseable data found in captured text[/yellow]")
    
    console.print("\n[green]OCR test complete![/green]")
    console.print("[dim]Check ocr_test_*.png files for captured regions[/dim]")


if __name__ == "__main__":
    try:
        test_ocr_with_game()
    except KeyboardInterrupt:
        console.print("\n[yellow]Test interrupted[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()
