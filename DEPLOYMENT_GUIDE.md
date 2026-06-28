# Deployment Guide

## Recommended ICARDA deployment
Use ICARDA-approved cloud/server environment such as Azure or institutional server.

## Minimum deployment components
- Docker.
- FastAPI.
- PostgreSQL/PostGIS.
- Object storage.
- Reverse proxy.
- Authentication.
- Monitoring and logging.

## Run with Docker

```bash
docker build -t geoagro-agent .
docker run -p 8080:8080 --env-file .env geoagro-agent
```

## Production notes
- Use HTTPS.
- Add API token or OAuth.
- Add database persistence.
- Add user roles for farmer/expert/admin.
- Store expert validation history.
- Back up RAG database and APSIM outputs.
