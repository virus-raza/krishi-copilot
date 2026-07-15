# Data And Model Integration

## Weather Provider

The default free weather provider is Open-Meteo.

- `WEATHER_PROVIDER=open_meteo`
- `WEATHER_API_KEY=` remains empty.
- `WEATHER_API_ENDPOINT=https://api.open-meteo.com`
- `WEATHER_GEOCODING_ENDPOINT=https://geocoding-api.open-meteo.com`

Open-Meteo is suitable for MVP weather context because it does not require an API key for the public forecast API and includes agriculture-relevant variables such as precipitation, humidity, evapotranspiration, and soil moisture.

For production, keep `WEATHER_VERIFY_SSL=true` and install the organization root certificate if the corporate network intercepts TLS. The local development `.env` may temporarily use `WEATHER_VERIFY_SSL=false`.

## Privacy-Safe Data Rules

Use only synthetic, anonymized, licensed, or public agricultural datasets. The app must not store personally identifiable farmer information inside training data, evaluation sets, vector indexes, logs, or prompt traces.

Allowed demo data categories:

- Synthetic crop disease images.
- Anonymized pest infestation records.
- Soil health summaries with no farmer identifiers.
- Public or generated weather observations.
- Crop management practice guides.
- Fertilizer recommendation tables from licensed/public extension sources.
- Agricultural extension guidelines with source metadata.
- Historical yield data aggregated to a privacy-safe geography and time period.

Required metadata for every dataset:

- Source and license.
- Collection date or version.
- Geography and crop coverage.
- Known limitations or bias risks.
- Whether farmer, field, GPS, or image metadata was removed.

## Optional Local Vision Models

`models.yaml` reserves optional local model slots for:

- `cropnet`: crop disease classification and symptom triage.
- `rsgnet`: remote sensing crop analysis and stress segmentation.

These are not enabled by default because the repository does not include validated pretrained weights, labels, licenses, or preprocessing contracts.

To enable either model later, provide:

- Model weights, preferably ONNX for portable local inference.
- Label file matching the checkpoint.
- Input preprocessing spec: image size, normalization, color order, crop/resize policy.
- Output schema: classes, confidence, segmentation masks if applicable.
- License confirmation allowing app/demo use.
- Evaluation notes for the target crops and geography.

Environment hooks:

```env
LOCAL_VISION_RUNTIME=onnx
CROPNET_WEIGHTS_PATH=
CROPNET_LABELS_PATH=
RSGNET_WEIGHTS_PATH=
RSGNET_LABELS_PATH=
```

Until validated weights are available, the production-safe path is to use the configured GenAI vision model for crop image observations and keep local CropNet/RSGNet disabled.

## Image Search And Visual Retrieval

Image upload and vision analysis are now wired, but true image search is not implemented yet.

Current behavior:

- The frontend uploads an image.
- The backend can call the configured GenAI vision model to extract text observations.
- The diagnosis prompt can include those observations.

What is not yet present:

- No ResNet, EfficientNet, CLIP, CropNet, or RSGNet image embedding model is loaded.
- No reference image corpus has been indexed.
- No FAISS/image vector index exists for nearest-neighbor image search.
- No endpoint exists yet for “find visually similar crop disease images.”

To support image search, add this pipeline:

1. Curate a privacy-safe reference image dataset with labels, source, license, crop, disease, geography, and symptom metadata.
2. Run a vision encoder over every reference image.
3. Store vectors plus metadata in FAISS or another vector index.
4. At query time, embed the uploaded image with the same encoder.
5. Search nearest neighbors and pass matched examples/citations into diagnosis RAG.

Recommended MVP path:

- Use CLIP or a domain-finetuned crop disease encoder for image embeddings.
- Keep GenAI vision for natural-language symptom observations.
- Use local CropNet/RSGNet only after weights, labels, preprocessing, and license are validated.

Configuration hooks:

```env
IMAGE_SEARCH_PROVIDER=disabled
IMAGE_EMBEDDING_MODEL=clip-vit-base-patch32
IMAGE_VECTOR_INDEX_PATH=backend/storage/image_index/local_image_index.json
```
