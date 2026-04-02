import sys
import os
from typing import Optional, Dict

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QMessageBox,
)
from PySide6.QtCore import Qt

from pydantic import BaseModel, Field, ValidationError
from dotenv import load_dotenv
import requests
from loguru import logger
from rich.console import Console  # optional

# Load .env (optional overrides)
load_dotenv()

GEOCODE_URL = os.getenv("GEOCODE_URL", "https://geocoding-api.open-meteo.com/v1/search")
WEATHER_URL = os.getenv("WEATHER_URL", "https://api.open-meteo.com/v1/forecast")

console = Console()

# Simple country name → ISO code mapping (common ones, case-insensitive)
# You can expand this list as needed
COUNTRY_MAP: Dict[str, str] = {
    "australia": "AU",
    "brazil": "BR",
    "canada": "CA",
    "china": "CN",
    "france": "FR",
    "germany": "DE",
    "india": "IN",
    "italy": "IT",
    "japan": "JP",
    "mexico": "MX",
    "netherlands": "NL",
    "russia": "RU",
    "spain": "ES",
    "sweden": "SE",
    "switzerland": "CH",
    "united kingdom": "GB",
    "uk": "GB",
    "united states": "US",
    "usa": "US",
    "us": "US",
    # Add more: "poland": "PL", "argentina": "AR", etc.
}

def get_country_code(country_input: str) -> Optional[str]:
    if not country_input:
        return None
    cleaned = country_input.strip().lower()
    # Exact match first
    if cleaned in COUNTRY_MAP:
        return COUNTRY_MAP[cleaned]
    # Partial match (contains)
    for name, code in COUNTRY_MAP.items():
        if cleaned in name or name in cleaned:
            return code
    return None  # No match → no filter


# Pydantic models
class GeoResult(BaseModel):
    name: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    country: Optional[str] = None
    country_code: Optional[str] = Field(None, alias="country_code")

class CurrentWeather(BaseModel):
    temperature: float = Field(..., alias="temperature")
    windspeed: float = Field(..., alias="windspeed")
    weathercode: int = Field(..., alias="weathercode")

    @property
    def description(self) -> str:
        codes = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Fog",
            48: "Depositing rime fog",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Dense drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Slight snow fall",
            73: "Moderate snow fall",
            75: "Heavy snow fall",
            80: "Slight rain showers",
            # Expand from https://open-meteo.com/en/docs as needed
        }
        return codes.get(self.weathercode, f"Unknown ({self.weathercode})")


def get_coordinates(city: str, country_name: str = "") -> Optional[GeoResult]:
    try:
        params = {
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json",
        }

        country_code = get_country_code(country_name)
        if country_code:
            params["countryCode"] = country_code
            logger.info(f"Filtering by country code: {country_code} ({country_name})")
        else:
            if country_name:
                logger.warning(f"No ISO code found for '{country_name}' → searching globally")

        response = requests.get(GEOCODE_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if "results" not in data or not data["results"]:
            return None

        result = data["results"][0]
        validated = GeoResult(**result)
        logger.info(f"Found: {validated.name} ({validated.country or 'Unknown'}) at {validated.latitude}, {validated.longitude}")
        return validated
    except (requests.RequestException, ValidationError) as e:
        logger.error(f"Geocode error: {e}")
        return None


def get_weather(lat: float, lon: float) -> Optional[CurrentWeather]:
    try:
        params = {
            "latitude": lat,
            "longitude": lon,
            "current_weather": "true",
            "timezone": "auto",
        }
        response = requests.get(WEATHER_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        current = data.get("current_weather")
        if not current:
            return None
        validated = CurrentWeather(**current)
        logger.info(f"Weather: {validated.temperature}°C, wind {validated.windspeed} km/h")
        return validated
    except (requests.RequestException, ValidationError) as e:
        logger.error(f"Weather error: {e}")
        return None


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Weather Checker (with Country Name)")
        self.setMinimumSize(600, 450)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title
        title = QLabel("Weather Checker")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(title)

        # City input
        city_layout = QHBoxLayout()
        self.city_input = QLineEdit()
        self.city_input.setPlaceholderText("e.g. Rome, Paris, Berlin")
        self.city_input.setClearButtonEnabled(True)
        city_layout.addWidget(QLabel("City:"))
        city_layout.addWidget(self.city_input)
        layout.addLayout(city_layout)

        # Country name input
        country_layout = QHBoxLayout()
        self.country_input = QLineEdit()
        self.country_input.setPlaceholderText("e.g. Italy, Germany, France (optional, full name)")
        self.country_input.setClearButtonEnabled(True)
        country_layout.addWidget(QLabel("Country:"))
        country_layout.addWidget(self.country_input)
        layout.addLayout(country_layout)

        # Button
        self.fetch_button = QPushButton("Get Weather")
        self.fetch_button.clicked.connect(self.fetch_weather)
        self.fetch_button.setStyleSheet("padding: 10px; font-size: 16px;")
        layout.addWidget(self.fetch_button)

        # Result
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setPlaceholderText("Weather info will appear here...")
        layout.addWidget(self.result_text)

        # Status
        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status)

        layout.addStretch()

    def fetch_weather(self):
        city = self.city_input.text().strip()
        country_name = self.country_input.text().strip()

        if not city:
            QMessageBox.warning(self, "Input Error", "Please enter a city name.")
            return

        self.status.setText("Fetching...")
        self.result_text.clear()

        coords = get_coordinates(city, country_name)
        if not coords:
            msg = f"Could not find '{city}'"
            if country_name:
                msg += f" in '{country_name}' (or check spelling)"
            else:
                msg += " (try adding country for better accuracy)"
            self.status.setText("Location not found.")
            QMessageBox.warning(self, "Error", msg)
            return

        weather = get_weather(coords.latitude, coords.longitude)
        if not weather:
            self.status.setText("Weather data unavailable.")
            QMessageBox.warning(self, "Error", "Failed to fetch weather.")
            return

        country_display = coords.country or coords.country_code or "Unknown"
        result = (
            f"<b>{coords.name}, {country_display}</b><br>"
            f"Temperature: <b>{weather.temperature} °C</b><br>"
            f"Wind speed: <b>{weather.windspeed} km/h</b><br>"
            f"Condition: <b>{weather.description}</b>"
        )
        self.result_text.setHtml(result)
        self.status.setText("Ready")


if __name__ == "__main__":
    logger.remove()
    logger.add(sys.stderr, level="INFO")

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())