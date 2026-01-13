"""OCR service exports."""

from rf4_assistant.services.ocr.engine import (
    OCRService,
    create_ocr_service,
    recognize_text,
    ALLOWLISTS,
    HAS_OCR as OCR_AVAILABLE,
)
from rf4_assistant.services.ocr.parser import (
    parse_weight,
    parse_time,
    parse_temperature,
    parse_weather,
    parse_coordinates,
    WeightParser,
    TimeParser,
    TemperatureParser,
    WeatherParser,
)

__all__ = [
    "OCRService",
    "create_ocr_service",
    "recognize_text",
    "ALLOWLISTS",
    "OCR_AVAILABLE",
    "parse_weight",
    "parse_time",
    "parse_temperature",
    "parse_weather",
    "parse_coordinates",
    "WeightParser",
    "TimeParser",
    "TemperatureParser",
    "WeatherParser",
]

