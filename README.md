# Vibe Cost Radar

## Local development

Run the app with Docker Compose:

```bash
docker compose up --build
```

Then open:

- Backend health: http://localhost:8000/health/
- Frontend: http://localhost:5173/

## Verification

Check the backend health endpoint:

```bash
curl http://localhost:8000/health/
```

You should get:

```json
{"status":"ok"}
```
