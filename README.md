# GeoAgro 2.0 Multi-AI Agent Prototype — APSIM-focused Version

## Purpose
This is an end-to-end, documented prototype for developing **GeoAgro 2.0** as a modular Multi-AI Agent platform.

The prototype focuses on:

- Weather Agent with real API-ready implementation.
- Google Earth Engine / Remote Sensing Agent.
- IoT Agent connected to MQTT/API/database-ready structure.
- APSIM Next Generation Agent only for crop modeling.
- RAG Knowledge Agent for agronomy manuals.
- Multilingual NLP/Communication Agent.
- Human Expert Validation Loop.
- FastAPI backend for GeoAgro mobile app, expert dashboard, and policy dashboard.
- Deployment on an ICARDA-approved cloud/server environment.

DSSAT and STICS are intentionally removed from this version.

---

## Architecture

```text
Farmer / Expert / Dashboard Request
        ↓
Master GeoAgro AI Orchestrator
        ↓
Weather Agent + GEE Agent + IoT Agent + Soil Agent + APSIM Agent + RAG Knowledge Agent
        ↓
Recommendation Engine
        ↓
Multilingual Communication Agent
        ↓
Expert Validation Loop if needed
        ↓
GeoAgro Mobile App / Expert Dashboard / Policy Dashboard
```

---

## Recommended Next Steps

### 1. Replace mock weather function with real weather API
The Weather Agent currently supports real Open-Meteo API by default and can be extended to ICARDA/ECMWF/NASA POWER.

Production steps:
- Decide official weather source.
- Standardize forecast variables: Tmax, Tmin, rainfall, ET0, RH, wind, radiation.
- Cache forecasts by field and date.
- Add quality-control checks.

### 2. Replace mock GEE function with Google Earth Engine scripts
The GEE Agent contains a production-ready script template.

Production steps:
- Configure GEE service account.
- Define field boundaries using GeoJSON.
- Extract Sentinel-2 NDVI/EVI/LAI proxies.
- Export crop stress, vegetation anomaly, and time-series summaries.
- Store outputs in GeoAgro database.

### 3. Connect IoT agent to actual sensor database/MQTT/API
The IoT Agent supports three connection styles:
- MQTT broker.
- REST API endpoint.
- Local CSV/database fallback.

Production steps:
- Define sensor metadata: field_id, sensor_id, depth, variable, calibration.
- Connect soil moisture, EC, soil temperature, RH, CO2, greenhouse sensors.
- Add sensor quality-control and missing-data handling.

### 4. Connect APSIM Next Generation using command-line or APSIM server workflow
The APSIM Agent supports:
- Command-line execution.
- Server/API execution.
- Safe fallback logic if APSIM is not installed.

Production steps:
- Install APSIM Next Generation on ICARDA server.
- Prepare crop templates for wheat, barley, maize, etc.
- Generate APSIM simulation files dynamically from weather, soil, crop and management.
- Parse APSIM outputs and return structured JSON.

### 5. Convert agronomy manuals into RAG knowledge base
The RAG Agent can index text/Markdown manuals.

Production steps:
- Collect ICARDA agronomy manuals and GeoAgro packages of practices.
- Convert PDFs/Word files to text.
- Chunk by crop, country, practice and growth stage.
- Build vector database.
- Retrieve context for farmer-specific recommendations.

### 6. Add human expert validation loop
The Expert Validation Agent flags:
- Low-confidence recommendations.
- Disease/pest/chemical advice.
- Conflicting evidence between agents.
- High-risk advisories.

Production steps:
- Send flagged cases to expert dashboard.
- Allow experts to approve, edit, or reject recommendations.
- Store expert corrections for continuous learning.

### 7. Deploy the orchestrator on ICARDA-approved cloud/server environment
Recommended deployment:
- ICARDA Azure / institutional server / secure cloud.
- Docker container.
- FastAPI service.
- PostgreSQL/PostGIS for spatial and farmer data.
- Object storage for imagery/manuals/APSIM outputs.
- Authentication, logging, monitoring and backups.

---

## Installation

```bash
python -m venv .venv
source .venv/bin/activate      # Linux/Mac
# .venv\Scripts\activate       # Windows

pip install -r requirements.txt
cp .env.example .env
```

---

## Run local API

```bash
uvicorn geoagro.api:app --reload --port 8080
```

Open:

```text
http://127.0.0.1:8080/docs
```

---

## Example request

```bash
curl -X POST http://127.0.0.1:8080/advisory \
-H "Content-Type: application/json" \
-d '{
  "country": "Egypt",
  "system": "irrigated",
  "language": "Arabic",
  "crop": "wheat",
  "question": "When should I irrigate my wheat field?",
  "lat": 30.10,
  "lon": 31.20,
  "field_id": "EGY_FIELD_001",
  "crop_stage": "flowering"
}'
```

---

## Project structure

```text
geoagro/
  api.py
  config.py
  schemas.py
  orchestrator.py
  agents/
    weather_agent.py
    gee_agent.py
    iot_agent.py
    soil_agent.py
    apsim_agent.py
    rag_agent.py
    language_agent.py
    expert_validation_agent.py
  services/
    apsim_runner.py
    gee_script_template.py
    mqtt_client.py
    cache.py
  rag/
    build_knowledge_base.py
  utils/
    logging_utils.py
docs/
  IMPLEMENTATION_GUIDE.md
  API_SPECIFICATION.md
  DEPLOYMENT_GUIDE.md
  APSIM_INTEGRATION.md
  GEE_INTEGRATION.md
  IOT_INTEGRATION.md
examples/
  example_request.json
deployment/
  Dockerfile
  docker-compose.yml
```
