# Weather Checker (PySide6)

A simple desktop application built with PySide6 that retrieves real-time weather data based on a city and an optional country input.

---

## Features

- Search weather by city
- Optional country filter for improved accuracy
- Displays:
  - Temperature (°C)
  - Wind speed (km/h)
  - Weather condition
- Uses Open-Meteo API
- Input validation with Pydantic
- Logging with Loguru

---

## Interface

- Minimal desktop UI
- Fields for city and country input
- Button to fetch weather data
- Results displayed in formatted text

---

## Requirements

Install dependencies:

```bash
#pip install PySide6 requests python-dotenv pydantic loguru rich