import os

os.environ["ENABLE_MOCK_AI"] = "true"
os.environ["WEATHER_PROVIDER"] = "stub"

try:
    from backend.app.config.settings import get_settings
except ModuleNotFoundError:
    from app.config.settings import get_settings

get_settings.cache_clear()
