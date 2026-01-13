"""Unit tests for OCR parser module."""

import pytest
from rf4_assistant.services.ocr.parser import (
    WeightParser,
    TimeParser,
    TemperatureParser,
    WeatherParser,
    CoordinatesParser,
    parse_weight,
    parse_time,
    parse_temperature,
)


class TestWeightParser:
    """Tests for WeightParser."""
    
    @pytest.fixture
    def parser(self):
        return WeightParser()
    
    @pytest.mark.parametrize("input_text,expected", [
        ("1.5 kg", 1500),
        ("1.5kg", 1500),
        ("500 g", 500),
        ("500g", 500),
        ("2 kg", 2000),
        ("0.75 kg", 750),
        ("1234 g", 1234),
        ("1,5 kg", 1500),  # European decimal
    ])
    def test_valid_weights(self, parser, input_text, expected):
        """Test parsing valid weight formats."""
        assert parser.parse(input_text) == expected
    
    def test_invalid_weight(self, parser):
        """Test parsing invalid weight."""
        assert parser.parse("abc") is None
        assert parser.parse("") is None
    
    def test_large_kg_correction(self, parser):
        """Test correction for misread large kg values."""
        # 1234 kg is likely misread, should be treated as grams
        result = parser.parse("1234 kg")
        assert result == 1234


class TestTimeParser:
    """Tests for TimeParser."""
    
    @pytest.fixture
    def parser(self):
        return TimeParser()
    
    @pytest.mark.parametrize("input_text,expected", [
        ("14:30", "14:30"),
        ("9:05", "09:05"),
        ("1430", "14:30"),
        ("0930", "09:30"),
    ])
    def test_valid_times(self, parser, input_text, expected):
        """Test parsing valid time formats."""
        assert parser.parse(input_text) == expected
    
    def test_invalid_time(self, parser):
        """Test parsing invalid time."""
        assert parser.parse("abc") is None
        assert parser.parse("") is None


class TestTemperatureParser:
    """Tests for TemperatureParser."""
    
    @pytest.fixture
    def parser(self):
        return TemperatureParser()
    
    @pytest.mark.parametrize("input_text,expected", [
        ("18.5°C", 18.5),
        ("18.5C", 18.5),
        ("-5°C", -5.0),
        ("25", 25.0),
        ("18,5°C", 18.5),  # European decimal
    ])
    def test_valid_temperatures(self, parser, input_text, expected):
        """Test parsing valid temperature formats."""
        assert parser.parse(input_text) == expected
    
    def test_invalid_temperature(self, parser):
        """Test parsing invalid temperature."""
        assert parser.parse("100°C") is None  # Out of range
        assert parser.parse("abc") is None
    
    def test_format(self, parser):
        """Test temperature formatting."""
        assert parser.format(18.5) == "18.5°C"
        assert parser.format(20.0) == "20.0°C"


class TestWeatherParser:
    """Tests for WeatherParser."""
    
    @pytest.fixture
    def parser(self):
        return WeatherParser()
    
    @pytest.mark.parametrize("input_text,expected", [
        ("calm", "Calm"),
        ("normal", "Normal"),
        ("NE 3.2 m/s", "NE 3.2 m/s"),
        ("SW 5 m/s", "SW 5.0 m/s"),
    ])
    def test_valid_weather(self, parser, input_text, expected):
        """Test parsing valid weather descriptions."""
        assert parser.parse(input_text) == expected
    
    def test_direction_only(self, parser):
        """Test parsing direction only."""
        result = parser.parse("NE wind")
        assert "NE" in result


class TestCoordinatesParser:
    """Tests for CoordinatesParser."""
    
    @pytest.fixture
    def parser(self):
        return CoordinatesParser()
    
    @pytest.mark.parametrize("input_text,expected", [
        ("G5", "G5"),
        ("g5", "G5"),
        ("A10", "A10"),
        ("Position: G5", "G5"),
    ])
    def test_valid_coordinates(self, parser, input_text, expected):
        """Test parsing valid coordinates."""
        assert parser.parse(input_text) == expected
    
    def test_invalid_coordinates(self, parser):
        """Test parsing invalid coordinates."""
        assert parser.parse("123") is None
        assert parser.parse("") is None


class TestConvenienceFunctions:
    """Tests for convenience parsing functions."""
    
    def test_parse_weight(self):
        assert parse_weight("1.5 kg") == 1500
    
    def test_parse_time(self):
        assert parse_time("14:30") == "14:30"
    
    def test_parse_temperature(self):
        assert parse_temperature("18.5°C") == 18.5
