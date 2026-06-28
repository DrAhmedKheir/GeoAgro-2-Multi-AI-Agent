import json
import pandas as pd
from pathlib import Path
import requests

from geoagro.config import settings
from geoagro.schemas import FarmerRequest, AgentResult


class IoTAgent:
    """
    IoT Agent.

    Supports:
    - CSV fallback: data/iot/sensor_readings.csv
    - REST API mode
    - MQTT production template in services/mqtt_client.py

    Expected variables:
    - soil_moisture_percent
    - soil_temperature_c
    - ec_ds_m
    - rh_percent
    - co2_ppm
    """

    def run(self, req: FarmerRequest) -> AgentResult:
        if settings.iot_mode == "api" and settings.iot_api_url:
            return self._from_api(req)

        return self._from_csv_or_fallback(req)

    def _from_api(self, req: FarmerRequest) -> AgentResult:
        try:
            headers = {}
            if settings.iot_api_key:
                headers["Authorization"] = f"Bearer {settings.iot_api_key}"
            r = requests.get(
                settings.iot_api_url,
                params={"field_id": req.field_id, "lat": req.lat, "lon": req.lon},
                headers=headers,
                timeout=15,
            )
            r.raise_for_status()
            data = r.json()
            return AgentResult(agent_name="IoT Agent", status="success", data=data, confidence=0.90)
        except Exception as e:
            return AgentResult(agent_name="IoT Agent", status="failed", data={}, confidence=0.0, notes=str(e))

    def _from_csv_or_fallback(self, req: FarmerRequest) -> AgentResult:
        csv_path = Path("data/iot/sensor_readings.csv")
        if csv_path.exists():
            df = pd.read_csv(csv_path)
            if req.field_id and "field_id" in df.columns:
                df = df[df["field_id"] == req.field_id]
            if len(df) > 0:
                row = df.iloc[-1].to_dict()
                return AgentResult(agent_name="IoT Agent", status="success", data=row, confidence=0.85)

        if req.system not in ["irrigated", "desert", "greenhouse"]:
            return AgentResult(agent_name="IoT Agent", status="not_available", data={}, confidence=0.0)

        fallback = {
            "soil_moisture_percent": 19.5,
            "soil_temperature_c": 24.1,
            "ec_ds_m": 3.2 if req.country in ["Egypt", "GCC"] else 1.1,
            "rh_percent": 62 if req.system == "greenhouse" else None,
            "co2_ppm": 420 if req.system == "greenhouse" else None,
            "source": "fallback"
        }
        return AgentResult(agent_name="IoT Agent", status="fallback", data=fallback, confidence=0.55)
