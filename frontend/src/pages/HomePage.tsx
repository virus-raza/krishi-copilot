import {
  BarChart3,
  Camera,
  ChevronRight,
  CloudSun,
  Leaf,
  MessageCircle,
  Mic,
  ShieldCheck,
} from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ActionCard } from "@/components/dashboard/ActionCard";
import { MetricTile } from "@/components/dashboard/MetricTile";
import { TipCard } from "@/components/dashboard/TipCard";
import { WeatherCard } from "@/components/dashboard/WeatherCard";
import { EmptyState } from "@/components/feedback/EmptyState";
import { SectionHeader } from "@/components/layout/SectionHeader";
import { QuickPromptChip } from "@/components/ui/quick-prompt-chip";
import { Button } from "@/components/ui/button";
import { getWeatherContext } from "@/services/diagnosisService";

const suggestedPrompts = [
  "Why are leaves turning yellow?",
  "How much water today?",
  "Show organic pest control",
  "Prevent fungal disease",
];

export function HomePage() {
  const navigate = useNavigate();
  const [manualLocation, setManualLocation] = useState("");
  const [weatherLocation, setWeatherLocation] = useState("Local farm");
  const [weatherCondition, setWeatherCondition] = useState("Loading local weather");
  const [weatherTemperature, setWeatherTemperature] = useState("--");
  const [weatherDetail, setWeatherDetail] = useState("Fetching current weather for your area.");

  async function loadWeather(payload: { latitude?: number; longitude?: number; location_name?: string }) {
    setWeatherCondition("Fetching weather");
    try {
      const weather = await getWeatherContext(payload);
      setWeatherLocation(weather.result.location_name || payload.location_name || "Local farm");
      setWeatherCondition(weather.status === "live" ? "Live weather context" : "Weather context");
      setWeatherTemperature(
        weather.result.temperature_c === null ? "--" : `${Math.round(weather.result.temperature_c)}°`,
      );
      setWeatherDetail(weather.result.summary || "Weather context is available.");
    } catch (caught) {
      setWeatherCondition("Weather unavailable");
      setWeatherTemperature("--");
      setWeatherDetail(caught instanceof Error ? caught.message : "Could not fetch weather right now.");
    }
  }

  useEffect(() => {
    if (!navigator.geolocation) {
      setWeatherCondition("Location needed");
      setWeatherDetail("Enter a location below to fetch weather conditions.");
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        loadWeather({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
        });
      },
      () => {
        setWeatherCondition("Location needed");
        setWeatherDetail("Allow location access or enter a location below.");
      },
      { enableHighAccuracy: false, timeout: 8000, maximumAge: 15 * 60 * 1000 },
    );
  }, []);

  function handleManualWeather(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const location = manualLocation.trim();
    if (location) loadWeather({ location_name: location });
  }

  return (
    <div className="space-y-5">
      <header className="space-y-4">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-sm font-medium text-muted-foreground">Good morning</p>
            <h1 className="mt-1 text-3xl font-semibold tracking-normal">Krishi Copilot</h1>
          </div>
          <button
            type="button"
            aria-label="Open crop health overview"
            className="flex h-11 w-11 items-center justify-center rounded-md bg-primary text-primary-foreground shadow-sm"
          >
            <Leaf className="h-5 w-5" aria-hidden="true" />
          </button>
        </div>

        <WeatherCard
          icon={CloudSun}
          location={weatherLocation}
          condition={weatherCondition}
          temperature={weatherTemperature}
          detail={weatherDetail}
        />
        <form className="grid grid-cols-[1fr_auto] gap-2" onSubmit={handleManualWeather}>
          <input
            value={manualLocation}
            onChange={(event) => setManualLocation(event.target.value)}
            placeholder="Enter location for weather"
            className="h-10 rounded-md border bg-card px-3 text-sm outline-none focus:ring-2 focus:ring-ring"
          />
          <Button type="submit" variant="secondary">
            Fetch
          </Button>
        </form>
      </header>

      <section className="grid grid-cols-3 gap-3">
        <MetricTile icon={ShieldCheck} label="Confidence" value="Ready" />
        <MetricTile icon={BarChart3} label="Sessions" value="0" />
        <MetricTile icon={Leaf} label="Crops" value="Setup" />
      </section>

      <section className="space-y-3">
        <SectionHeader title="Start a diagnosis" actionLabel="Guided flow" />
        <div className="grid gap-3">
          <ActionCard
            icon={Camera}
            title="Scan Crop"
            description="Capture or upload a crop image."
            tone="primary"
            onClick={() => navigate("/ask?mode=image")}
          />
          <div className="grid grid-cols-2 gap-3">
            <ActionCard
              icon={Mic}
              title="Voice"
              description="Speak naturally."
              onClick={() => navigate("/ask?mode=voice")}
            />
            <ActionCard
              icon={MessageCircle}
              title="Ask AI"
              description="Type a question."
              onClick={() => navigate("/ask?mode=text")}
            />
          </div>
        </div>
      </section>

      <TipCard
        title="Crop health tip"
        body="Check the lower leaves first. Early yellowing, spots, or curling often gives the clearest clue."
      />

      <section className="space-y-3">
        <SectionHeader title="Suggested questions" />
        <div className="flex gap-2 overflow-x-auto pb-1">
          {suggestedPrompts.map((prompt) => (
            <QuickPromptChip
              key={prompt}
              onClick={() => navigate(`/ask?mode=text&prompt=${encodeURIComponent(prompt)}`)}
            >
              {prompt}
            </QuickPromptChip>
          ))}
        </div>
      </section>

      <section className="space-y-3">
        <SectionHeader title="Recent diagnosis" actionLabel="View history" icon={ChevronRight} />
        <EmptyState
          title="No diagnosis yet"
          description="Your first crop scan or question will appear here."
        />
      </section>
    </div>
  );
}
