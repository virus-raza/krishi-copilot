from .provider import WeatherContext, WeatherRequest


class StubWeatherProvider:
    provider_name = "stub_weather"

    async def get_context(self, request: WeatherRequest) -> WeatherContext:
        location = request.location_name or "Unknown location"
        return WeatherContext(
            location_name=location,
            summary="Weather provider not connected yet.",
            temperature_c=None,
            humidity_percent=None,
            rainfall_mm=None,
        )
