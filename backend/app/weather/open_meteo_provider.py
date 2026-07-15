import httpx

from .provider import WeatherContext, WeatherRequest


class OpenMeteoWeatherProvider:
    provider_name = "open_meteo"

    def __init__(
        self,
        api_endpoint: str = "https://api.open-meteo.com",
        geocoding_endpoint: str = "https://geocoding-api.open-meteo.com",
        timeout_seconds: float = 20.0,
        verify_ssl: bool = True,
    ) -> None:
        self.api_endpoint = api_endpoint.rstrip("/")
        self.geocoding_endpoint = geocoding_endpoint.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.verify_ssl = verify_ssl

    async def get_context(self, request: WeatherRequest) -> WeatherContext:
        latitude, longitude, resolved_name = await self._resolve_location(request)

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,precipitation,rain,weather_code",
            "daily": "precipitation_sum,et0_fao_evapotranspiration,temperature_2m_max,temperature_2m_min",
            "hourly": "soil_moisture_0_to_1cm,soil_moisture_1_to_3cm",
            "forecast_days": 1,
            "timezone": "auto",
        }
        async with httpx.AsyncClient(timeout=self.timeout_seconds, verify=self.verify_ssl) as client:
            response = await client.get(f"{self.api_endpoint}/v1/forecast", params=params)
            response.raise_for_status()
            payload = response.json()

        current = payload.get("current", {})
        daily = payload.get("daily", {})
        rainfall = current.get("precipitation")
        if rainfall is None and daily.get("precipitation_sum"):
            rainfall = daily["precipitation_sum"][0]

        summary = self._summary(
            temperature=current.get("temperature_2m"),
            humidity=current.get("relative_humidity_2m"),
            rainfall=rainfall,
            evapotranspiration=self._first(daily.get("et0_fao_evapotranspiration")),
        )
        return WeatherContext(
            location_name=resolved_name,
            summary=summary,
            temperature_c=current.get("temperature_2m"),
            humidity_percent=current.get("relative_humidity_2m"),
            rainfall_mm=rainfall,
        )

    async def _resolve_location(self, request: WeatherRequest) -> tuple[float, float, str | None]:
        if request.latitude is not None and request.longitude is not None:
            return request.latitude, request.longitude, request.location_name

        if not request.location_name:
            raise ValueError("Either latitude/longitude or location_name is required for Open-Meteo weather.")

        async with httpx.AsyncClient(timeout=self.timeout_seconds, verify=self.verify_ssl) as client:
            response = await client.get(
                f"{self.geocoding_endpoint}/v1/search",
                params={"name": request.location_name, "count": 1, "language": "en", "format": "json"},
            )
            response.raise_for_status()
            payload = response.json()

        results = payload.get("results") or []
        if not results:
            raise ValueError(f"Could not geocode location: {request.location_name}")

        result = results[0]
        name_parts = [
            result.get("name"),
            result.get("admin1"),
            result.get("country"),
        ]
        return (
            float(result["latitude"]),
            float(result["longitude"]),
            ", ".join(part for part in name_parts if part),
        )

    @staticmethod
    def _first(values: list[float] | None) -> float | None:
        return values[0] if values else None

    @staticmethod
    def _summary(
        temperature: float | None,
        humidity: float | None,
        rainfall: float | None,
        evapotranspiration: float | None,
    ) -> str:
        parts = []
        if temperature is not None:
            parts.append(f"Temperature {temperature:.1f} C")
        if humidity is not None:
            parts.append(f"humidity {humidity:.0f}%")
        if rainfall is not None:
            parts.append(f"rainfall {rainfall:.1f} mm")
        if evapotranspiration is not None:
            parts.append(f"ET0 {evapotranspiration:.1f} mm")
        return "; ".join(parts) if parts else "Weather data available from Open-Meteo."
