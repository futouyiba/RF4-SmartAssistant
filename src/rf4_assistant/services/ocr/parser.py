"""OCR Result Parser Module.

Parses OCR results into structured data types.
Based on Data Syphon's parsing logic.
"""

import re
from typing import Optional, Tuple, List
from loguru import logger


class WeightParser:
    """Parser for fish weight text."""
    
    # Pattern: number with optional decimal, followed by kg or g
    PATTERN = re.compile(r"(\d{1,6}(?:[.,]\d{1,3})?)\s*(kg|g|KG|G)\b", re.IGNORECASE)
    
    def parse(self, text: str) -> Optional[int]:
        """Parse weight text to grams.
        
        Args:
            text: OCR text containing weight
            
        Returns:
            Weight in grams, or None if parsing fails
        """
        if not text:
            return None
        
        # Clean text
        text = text.replace(",", ".")
        
        # Try pattern matching
        match = self.PATTERN.search(text)
        if match:
            value_str = match.group(1)
            unit = match.group(2).lower()
            
            try:
                value = float(value_str)
                
                # Convert to grams
                if unit == "kg":
                    # Sanity check: if value >= 1000 with kg, it's likely misread
                    if value >= 1000:
                        return int(value)  # Treat as grams
                    return int(value * 1000)
                else:
                    return int(value)
            except ValueError:
                pass
        
        # Fallback: try to extract just numbers
        numbers = re.findall(r"\d+(?:\.\d+)?", text)
        if numbers:
            try:
                value = float(numbers[0])
                # Heuristic: if small number with decimal, assume kg
                if value < 100 and "." in numbers[0]:
                    return int(value * 1000)
                return int(value)
            except ValueError:
                pass
        
        logger.warning(f"Could not parse weight: '{text}'")
        return None


class TimeParser:
    """Parser for game time text."""
    
    def parse(self, text: str) -> Optional[str]:
        """Parse time text to HH:MM format.
        
        Args:
            text: OCR text containing time
            
        Returns:
            Time string in HH:MM format, or None
        """
        if not text:
            return None
        
        # Clean text
        text = text.strip()
        
        # Already in HH:MM format
        if re.match(r"^\d{1,2}:\d{2}$", text):
            return text.zfill(5)  # Ensure leading zero
        
        # HHMM format (4 digits)
        if len(text) == 4 and text.isdigit():
            return f"{text[:2]}:{text[2:]}"
        
        # Extract digits
        digits = re.findall(r"\d+", text)
        if digits:
            combined = "".join(digits)
            if len(combined) >= 4:
                return f"{combined[:2]}:{combined[2:4]}"
        
        logger.warning(f"Could not parse time: '{text}'")
        return None


class TemperatureParser:
    """Parser for temperature text."""
    
    # Valid temperature range
    MIN_TEMP = -10.0
    MAX_TEMP = 40.0
    
    def parse(self, text: str) -> Optional[float]:
        """Parse temperature text to float.
        
        Args:
            text: OCR text containing temperature
            
        Returns:
            Temperature value, or None
        """
        if not text:
            return None
        
        # Clean text
        text = text.replace(",", ".").replace("°", "").replace("C", "")
        
        # Find all numbers (including negative)
        numbers = re.findall(r"-?\d+(?:\.\d+)?", text)
        
        # Filter to valid range
        valid_temps = []
        for num_str in numbers:
            try:
                value = float(num_str)
                if self.MIN_TEMP <= value <= self.MAX_TEMP:
                    valid_temps.append(value)
            except ValueError:
                continue
        
        if not valid_temps:
            logger.warning(f"Could not parse temperature: '{text}'")
            return None
        
        # Prefer value with decimal point
        for temp in valid_temps:
            if temp != int(temp):
                return temp
        
        return valid_temps[0]
    
    def format(self, value: float) -> str:
        """Format temperature for display.
        
        Args:
            value: Temperature value
            
        Returns:
            Formatted string like "18.5°C"
        """
        return f"{value:.1f}°C"


class WeatherParser:
    """Parser for weather description text."""
    
    WIND_DIRECTIONS = ["NE", "NW", "SE", "SW", "N", "E", "S", "W"]  # Long first
    CALM_KEYWORDS = ["calm", "normal", "reduced"]

    
    def parse(self, text: str) -> str:
        """Parse weather description.
        
        Args:
            text: OCR text containing weather info
            
        Returns:
            Parsed weather description
        """
        if not text:
            return ""
        
        text_lower = text.lower()
        
        # Check for calm keywords
        for keyword in self.CALM_KEYWORDS:
            if keyword in text_lower:
                return keyword.capitalize()
        
        # Try to extract wind direction and speed
        direction = None
        speed = None
        
        # Find direction
        for d in self.WIND_DIRECTIONS:
            if d in text.upper():
                direction = d
                break
        
        # Find speed
        speed_match = re.search(r"(\d+(?:\.\d+)?)\s*m/?s?", text, re.IGNORECASE)
        if speed_match:
            try:
                speed = float(speed_match.group(1))
                if 0 <= speed <= 20:  # Valid wind speed range
                    pass
                else:
                    speed = None
            except ValueError:
                speed = None
        
        if direction and speed is not None:
            return f"{direction} {speed:.1f} m/s"
        elif direction:
            return direction
        
        # Return cleaned text
        return text.strip()


class CoordinatesParser:
    """Parser for fishing coordinates."""
    
    PATTERN = re.compile(r"([A-Ja-j])(\d+)", re.IGNORECASE)
    
    def parse(self, text: str) -> Optional[str]:
        """Parse coordinates text.
        
        Args:
            text: OCR text containing coordinates
            
        Returns:
            Coordinates like "G5", or None
        """
        if not text:
            return None
        
        match = self.PATTERN.search(text)
        if match:
            letter = match.group(1).upper()
            number = match.group(2)
            return f"{letter}{number}"
        
        return None


# Parser instances
weight_parser = WeightParser()
time_parser = TimeParser()
temperature_parser = TemperatureParser()
weather_parser = WeatherParser()
coordinates_parser = CoordinatesParser()


def parse_weight(text: str) -> Optional[int]:
    """Parse weight text to grams."""
    return weight_parser.parse(text)


def parse_time(text: str) -> Optional[str]:
    """Parse time text to HH:MM format."""
    return time_parser.parse(text)


def parse_temperature(text: str) -> Optional[float]:
    """Parse temperature text to float."""
    return temperature_parser.parse(text)


def parse_weather(text: str) -> str:
    """Parse weather description."""
    return weather_parser.parse(text)


def parse_coordinates(text: str) -> Optional[str]:
    """Parse coordinates text."""
    return coordinates_parser.parse(text)
