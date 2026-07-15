# Deployment

## Local Development

Run the frontend and backend separately during development. The frontend expects the backend API at `VITE_API_BASE_URL`.

## Docker

Docker is intentionally deferred. A future milestone can add Dockerfiles and compose services for frontend, backend, database, and cache.

## Azure

Future Azure deployment should define:

- App hosting target.
- Managed database.
- Blob storage for uploads.
- Secure secret storage.
- Model endpoint configuration.
- Observability and logging.

## Production Considerations

- Use HTTPS.
- Restrict CORS.
- Store secrets outside source control.
- Validate uploads.
- Add rate limits.
- Configure structured logs and monitoring.
