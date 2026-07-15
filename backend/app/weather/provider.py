from typing import Protocol

from pydantic import BaseModel


class WeatherRequest(BaseModel):
    latitude: float | None = None
    longitude: float | None = None
    location_name: str | None = None


class WeatherContext(BaseModel):
    location_name: str | None = None
    summary: str | None = None
    temperature_c: float | None = None
    humidity_percent: float | None = None
    rainfall_mm: float | None = None


class WeatherProvider(Protocol):
    async def get_context(self, request: WeatherRequest) -> WeatherContext:
        """Return normalized weather context for a farm location."""
