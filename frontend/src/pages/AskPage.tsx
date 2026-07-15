import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { Camera, MessageCircle, Mic, Upload } from "lucide-react";
import { LoadingState } from "@/components/feedback/LoadingState";
import { PageHeader } from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";
import { supportedLanguages, type SupportedLanguage } from "@/constants/languages";
import {
  analyzeImage,
  analyzeDiagnosis,
  createSession,
  getWeatherContext,
  transcribeAudio,
  updateSessionStatus,
  uploadMedia,
} from "@/services/diagnosisService";
import { saveDiagnosisReport } from "@/services/reportStorage";
import type { UploadResponse } from "@/types/diagnosis";

const modeCopy = {
  text: {
    title: "Ask AI",
    description: "Describe the crop issue and get a structured diagnosis.",
    icon: MessageCircle,
  },
  image: {
    title: "Scan Crop",
    description: "Upload a crop image and add a short description.",
    icon: Camera,
  },
  voice: {
    title: "Voice Assistant",
    description: "Record a short voice note or type the transcript.",
    icon: Mic,
  },
} as const;

type Mode = keyof typeof modeCopy;

function initialLanguage(): SupportedLanguage {
  const saved = localStorage.getItem("krishi-copilot:language");
  return saved === "hi" || saved === "bn" || saved === "en" ? saved : "en";
}

export function AskPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const mode = (searchParams.get("mode") as Mode | null) ?? "text";
  const activeMode = mode in modeCopy ? mode : "text";
  const copy = modeCopy[activeMode];
  const Icon = copy.icon;

  const [language, setLanguage] = useState<SupportedLanguage>(initialLanguage);
  const [crop, setCrop] = useState("");
  const [locationName, setLocationName] = useState("");
  const [soilInfo, setSoilInfo] = useState("");
  const [weatherSummary, setWeatherSummary] = useState("");
  const [isFetchingWeather, setIsFetchingWeather] = useState(false);
  const initialPrompt = searchParams.get("prompt") ?? "";
  const [text, setText] = useState(initialPrompt);
  const [uploadedImage, setUploadedImage] = useState<UploadResponse | null>(null);
  const [uploadedAudio, setUploadedAudio] = useState<UploadResponse | null>(null);
  const [imageInsight, setImageInsight] = useState("");
  const [imageWarning, setImageWarning] = useState("");
  const [isAnalyzingImage, setIsAnalyzingImage] = useState(false);
  const [isCameraOpen, setIsCameraOpen] = useState(false);
  const [cameraError, setCameraError] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const uploadInputRef = useRef<HTMLInputElement | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const cameraStreamRef = useRef<MediaStream | null>(null);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  const inputType = useMemo(() => {
    if (activeMode === "image") return "image";
    if (activeMode === "voice") return "voice";
    return "text";
  }, [activeMode]);

  useEffect(() => {
    if (isCameraOpen && videoRef.current && cameraStreamRef.current) {
      videoRef.current.srcObject = cameraStreamRef.current;
    }
  }, [isCameraOpen]);

  useEffect(() => {
    return () => {
      closeCamera();
    };
  }, []);

  async function handleImageChange(file: File | null) {
    if (!file) return;
    setError(null);
    setImageWarning("");
    setIsAnalyzingImage(true);
    try {
      const uploaded = await uploadMedia(file, file.name);
      setUploadedImage(uploaded);
      try {
        const analysis = await analyzeImage({
          image: {
            uri: uploaded.uri,
            content_type: uploaded.content_type,
            size_bytes: uploaded.size_bytes,
          },
          language,
          crop_hint: crop || null,
        });
        const observations = [
          ...analysis.result.visible_symptoms,
          ...analysis.result.possible_issues.map((issue) => `Possible issue: ${issue}`),
        ].join(" ");
        setImageInsight(observations);
        if (!crop && analysis.result.crop) setCrop(analysis.result.crop);
      } catch (caught) {
        setImageInsight("");
        setImageWarning(
          caught instanceof Error
            ? `Image uploaded, but vision analysis is unavailable: ${caught.message}`
            : "Image uploaded, but vision analysis is unavailable.",
        );
      }
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Image upload failed.");
    } finally {
      setIsAnalyzingImage(false);
    }
  }

  async function fetchManualWeather() {
    const location = locationName.trim();
    if (!location) {
      setWeatherSummary("");
      return;
    }

    setIsFetchingWeather(true);
    try {
      const weather = await getWeatherContext({ location_name: location });
      setWeatherSummary(
        [weather.result.location_name, weather.result.summary].filter(Boolean).join(": "),
      );
    } catch (caught) {
      setWeatherSummary(caught instanceof Error ? `Weather unavailable: ${caught.message}` : "Weather unavailable.");
    } finally {
      setIsFetchingWeather(false);
    }
  }

  async function openCamera() {
    setError(null);
    setCameraError("");

    if (!navigator.mediaDevices?.getUserMedia) {
      setCameraError("Camera access is not supported in this browser.");
      return;
    }

    try {
      closeCamera();
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: "environment" } },
        audio: false,
      });
      cameraStreamRef.current = stream;
      setIsCameraOpen(true);
    } catch {
      setCameraError("Camera permission was not granted or no camera was found.");
    }
  }

  function closeCamera() {
    cameraStreamRef.current?.getTracks().forEach((track) => track.stop());
    cameraStreamRef.current = null;
    if (videoRef.current) videoRef.current.srcObject = null;
    setIsCameraOpen(false);
  }

  async function capturePhoto() {
    const video = videoRef.current;
    if (!video || video.readyState < 2) {
      setCameraError("Camera is still starting. Please try again.");
      return;
    }

    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth || 1280;
    canvas.height = video.videoHeight || 720;
    const context = canvas.getContext("2d");
    if (!context) {
      setCameraError("Could not capture a photo from this browser.");
      return;
    }

    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.92));
    if (!blob) {
      setCameraError("Could not create the captured image.");
      return;
    }

    closeCamera();
    await handleImageChange(new File([blob], "camera-capture.jpg", { type: "image/jpeg" }));
  }

  async function startRecording() {
    setError(null);
    if (!navigator.mediaDevices || typeof MediaRecorder === "undefined") {
      setError("Voice recording is not supported in this browser.");
      return;
    }

    let stream: MediaStream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch {
      setError("Microphone permission was not granted.");
      return;
    }
    const recorder = new MediaRecorder(stream);
    chunksRef.current = [];
    recorder.ondataavailable = (event) => {
      if (event.data.size > 0) chunksRef.current.push(event.data);
    };
    recorder.onstop = async () => {
      stream.getTracks().forEach((track) => track.stop());
      const blob = new Blob(chunksRef.current, { type: "audio/webm" });
      try {
        const uploaded = await uploadMedia(blob, "voice-note.webm");
        setUploadedAudio(uploaded);
        const transcription = await transcribeAudio({
          audio: {
            uri: uploaded.path,
            content_type: uploaded.content_type,
            size_bytes: uploaded.size_bytes,
          },
          expected_language: language,
        });
        if (transcription.result.transcript) setText(transcription.result.transcript);
      } catch (caught) {
        setError(caught instanceof Error ? caught.message : "Voice transcription failed.");
      }
    };
    recorderRef.current = recorder;
    recorder.start();
    setIsRecording(true);
  }

  function stopRecording() {
    recorderRef.current?.stop();
    setIsRecording(false);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      const combinedText =
        [
          text.trim(),
          imageInsight ? `Image observations: ${imageInsight}` : "",
          uploadedAudio && !text.trim() ? "Audio note uploaded for transcription context." : "",
        ]
          .filter(Boolean)
          .join("\n\n") || "Please diagnose the attached crop media.";

      if (!combinedText && !uploadedImage && !uploadedAudio) {
        setError("Please enter a crop issue, upload an image, or record a voice note.");
        setIsSubmitting(false);
        return;
      }

      const session = await createSession({
        language,
        crop: crop || null,
        input_type: inputType,
        query_text: combinedText || null,
        image_uri: uploadedImage?.path ?? null,
        audio_uri: uploadedAudio?.path ?? null,
        location_name: locationName || null,
      });

      const diagnosis = await analyzeDiagnosis({
        session_id: session.id,
        language,
        crop: crop || null,
        text: combinedText,
        image_uri: uploadedImage?.path ?? null,
        audio_uri: uploadedAudio?.path ?? null,
        location_name: locationName || null,
        soil_info: soilInfo || null,
        weather_summary: weatherSummary || null,
      });

      await updateSessionStatus(session.id, "completed");
      saveDiagnosisReport(session.id, diagnosis);
      navigate(`/diagnosis/${session.id}`);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "We could not complete the diagnosis.");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader title={copy.title} description={copy.description} />

      <div className="rounded-lg border bg-card p-4 shadow-sm">
        <Icon className="h-5 w-5 text-primary" aria-hidden="true" />
        <p className="mt-3 text-sm leading-6 text-muted-foreground">
          This flow calls the backend orchestrator and renders a structured report. Real GenAI models are
          used when configured; otherwise the backend stays in stable mock mode.
        </p>
      </div>

      <form className="space-y-4" onSubmit={handleSubmit}>
        <label className="block space-y-2">
          <span className="text-sm font-medium">Language</span>
          <select
            value={language}
            onChange={(event) => {
              const next = event.target.value as SupportedLanguage;
              setLanguage(next);
              localStorage.setItem("krishi-copilot:language", next);
            }}
            className="h-11 w-full rounded-md border bg-card px-3 text-sm outline-none focus:ring-2 focus:ring-ring"
          >
            {supportedLanguages.map((item) => (
              <option key={item.code} value={item.code}>
                {item.label}
              </option>
            ))}
          </select>
        </label>

        <label className="block space-y-2">
          <span className="text-sm font-medium">Crop</span>
          <input
            value={crop}
            onChange={(event) => setCrop(event.target.value)}
            placeholder="Rice, tomato, potato..."
            className="h-11 w-full rounded-md border bg-card px-3 text-sm outline-none focus:ring-2 focus:ring-ring"
          />
        </label>

        <div className="space-y-2">
          <span className="text-sm font-medium">Location</span>
          <div className="grid grid-cols-[1fr_auto] gap-2">
            <input
              value={locationName}
              onChange={(event) => setLocationName(event.target.value)}
              onBlur={fetchManualWeather}
              placeholder="Village, district, or demo farm"
              className="h-11 w-full rounded-md border bg-card px-3 text-sm outline-none focus:ring-2 focus:ring-ring"
            />
            <Button type="button" variant="secondary" onClick={fetchManualWeather} disabled={isFetchingWeather}>
              {isFetchingWeather ? "Fetching" : "Weather"}
            </Button>
          </div>
          {weatherSummary ? <p className="text-xs leading-5 text-muted-foreground">{weatherSummary}</p> : null}
        </div>

        <label className="block space-y-2">
          <span className="text-sm font-medium">Soil information optional</span>
          <textarea
            value={soilInfo}
            onChange={(event) => setSoilInfo(event.target.value)}
            rows={3}
            placeholder="Example: clay soil, recently fertilized, low drainage, dry top layer..."
            className="w-full resize-none rounded-md border bg-card px-3 py-3 text-sm leading-6 outline-none focus:ring-2 focus:ring-ring"
          />
        </label>

        {activeMode === "image" ? (
          <div className="space-y-2">
            <span className="text-sm font-medium">Crop image</span>
            <div className="grid grid-cols-2 gap-2">
              <Button type="button" variant="secondary" onClick={openCamera}>
                <Camera className="mr-2 h-4 w-4" aria-hidden="true" />
                Take photo
              </Button>
              <Button type="button" variant="outline" onClick={() => uploadInputRef.current?.click()}>
                <Upload className="mr-2 h-4 w-4" aria-hidden="true" />
                Upload
              </Button>
            </div>
            <input
              ref={uploadInputRef}
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={(event) => {
                handleImageChange(event.target.files?.[0] ?? null);
                event.currentTarget.value = "";
              }}
              className="sr-only"
            />
            {isCameraOpen ? (
              <div className="space-y-3 rounded-lg border bg-card p-3 shadow-sm">
                <video
                  ref={videoRef}
                  autoPlay
                  playsInline
                  muted
                  className="aspect-[4/3] w-full rounded-md bg-muted object-cover"
                />
                <div className="grid grid-cols-2 gap-2">
                  <Button type="button" onClick={capturePhoto}>
                    Capture
                  </Button>
                  <Button type="button" variant="outline" onClick={closeCamera}>
                    Cancel
                  </Button>
                </div>
              </div>
            ) : null}
            {cameraError ? <p className="text-xs leading-5 text-destructive">{cameraError}</p> : null}
            {isAnalyzingImage ? <span className="text-xs text-muted-foreground">Analyzing image...</span> : null}
            {uploadedImage ? <span className="text-xs text-primary">Image uploaded</span> : null}
            {imageInsight ? <p className="text-xs leading-5 text-muted-foreground">{imageInsight}</p> : null}
            {imageWarning ? <p className="text-xs leading-5 text-amber-700">{imageWarning}</p> : null}
          </div>
        ) : null}

        {activeMode === "voice" ? (
          <div className="rounded-lg border bg-card p-4 shadow-sm">
            <span className="text-sm font-medium">Voice note</span>
            <div className="mt-3 grid grid-cols-2 gap-2">
              <Button type="button" variant="secondary" onClick={startRecording} disabled={isRecording}>
                Record
              </Button>
              <Button type="button" variant="outline" onClick={stopRecording} disabled={!isRecording}>
                Stop
              </Button>
            </div>
            {uploadedAudio ? <p className="mt-2 text-xs text-primary">Audio uploaded</p> : null}
          </div>
        ) : null}

        <label className="block space-y-2">
          <span className="text-sm font-medium">Crop issue</span>
          <textarea
            value={text}
            onChange={(event) => setText(event.target.value)}
            rows={5}
            required={activeMode === "text"}
            placeholder="Example: Tomato leaves have yellow edges and small brown spots after recent rain."
            className="w-full resize-none rounded-md border bg-card px-3 py-3 text-sm leading-6 outline-none focus:ring-2 focus:ring-ring"
          />
        </label>

        {error ? (
          <div className="rounded-lg border border-destructive/30 bg-destructive/10 p-3 text-sm text-destructive">
            {error}
          </div>
        ) : null}

        {isSubmitting ? <LoadingState label="Creating session and generating diagnosis..." /> : null}

        <Button type="submit" className="w-full" disabled={isSubmitting}>
          Generate diagnosis
        </Button>
      </form>
    </div>
  );
}
