import json
import subprocess
import uuid
from pathlib import Path
from typing import Any

import requests

from geoagro.config import settings


class APSIMRunner:
    """
    APSIM Next Generation runner.

    Modes:
    - fallback: no APSIM installed, returns approximate water-stress and irrigation result.
    - cli: creates run folder and executes APSIM Next Generation command-line.
    - server: sends payload to an APSIM server endpoint.

    The CLI implementation is a template because APSIM file structure depends on the final
    ICARDA crop model templates.
    """

    def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        if settings.apsim_mode == "cli":
            return self._run_cli(payload)
        if settings.apsim_mode == "server":
            return self._run_server(payload)
        return self._fallback(payload)

    def _fallback(self, payload: dict[str, Any]) -> dict[str, Any]:
        weather = payload.get("weather", {})
        soil = payload.get("soil", {})
        iot = payload.get("iot", {})

        et0 = float(weather.get("et0_mm_day", 5.0))
        rain48 = float(weather.get("rain_mm_next_48h", 0.0))
        soil_moisture = float(iot.get("soil_moisture_percent", 21.0) or 21.0)
        salinity_risk = soil.get("salinity_risk", "low")

        deficit_factor = max(0, 22.0 - soil_moisture)
        irrigation_mm = round(max(0, et0 * 5.5 - rain48 + deficit_factor * 1.3), 1)
        irrigation_mm = min(irrigation_mm, 45.0)

        if salinity_risk == "high":
            irrigation_mm = min(50.0, irrigation_mm + 5.0)

        return {
            "mode": "fallback",
            "recommended_irrigation_mm": irrigation_mm,
            "water_stress_index": min(1.0, irrigation_mm / 45.0),
            "n_stress_index": 0.25,
            "yield_risk_if_no_action": "medium" if irrigation_mm > 18 else "low",
            "notes": "Fallback approximation. Replace with APSIM Next Generation CLI/server output."
        }

    def _run_server(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not settings.apsim_server_url:
            raise RuntimeError("APSIM_SERVER_URL is not configured.")
        r = requests.post(settings.apsim_server_url.rstrip("/") + "/run", json=payload, timeout=120)
        r.raise_for_status()
        return r.json()

    def _run_cli(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not settings.apsim_exe_path:
            raise RuntimeError("APSIM_EXE_PATH is not configured.")

        workdir = Path(settings.apsim_workdir) / str(uuid.uuid4())
        workdir.mkdir(parents=True, exist_ok=True)

        payload_path = workdir / "input_payload.json"
        payload_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        # TODO:
        # 1. Load APSIM template: wheat_irrigated.apsimx
        # 2. Inject weather, soil, management and crop parameters
        # 3. Save as simulation.apsimx
        # 4. Execute APSIM
        # 5. Parse Report.csv

        apsimx_path = workdir / "simulation.apsimx"
        apsimx_path.write_text("{}", encoding="utf-8")

        cmd = [settings.apsim_exe_path, str(apsimx_path)]
        completed = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

        return {
            "mode": "cli-template",
            "returncode": completed.returncode,
            "stdout": completed.stdout[-2000:],
            "stderr": completed.stderr[-2000:],
            "workdir": str(workdir),
            "notes": "APSIM CLI template executed. Add template generation and output parser."
        }
