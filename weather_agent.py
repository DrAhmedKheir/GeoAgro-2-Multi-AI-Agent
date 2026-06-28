import requests
from geoagro.schemas import FarmerRequest, AgentResult


class WeatherAgent:
    """
    Weather Agent using Open-Meteo API by default.

    Production option:
    - Replace/extend this class with ICARDA-approved weather service, ECMWF, GFS, OpenWeather,
      or NASA POWER, while keeping the same output structure.
    """

    def run(self, req: FarmerRequest) -> AgentResult:
        try:
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": req.lat,
                "longitude": req.lon,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,et0_fao_evapotranspiration",
                "forecast_days": 7,
                "timezone": "auto"
            }
            r = requests.get(url, params=params, timeout=15)
            r.raise_for_status()
            data = r.json()["daily"]

            rain48 = sum(data.get("precipitation_sum", [0, 0])[:2])
            et0_next = data.get("et0_fao_evapotranspiration", [5])[0]
            tmax = data.get("temperature_2m_max", [30])[0]

            result = {
                "provider": "open-meteo",
                "forecast_days": 7,
                "dates": data.get("time", []),
                "tmax_c": tmax,
                "tmin_c": data.get("temperature_2m_min", [None])[0],
                "rain_mm_next_48h": round(float(rain48), 2),
                "et0_mm_day": round(float(et0_next), 2),
                "heat_stress_risk": "high" if tmax >= 35 else "moderate" if tmax >= 30 else "low",
                "raw_daily": data
            }
            return AgentResult(agent_name="Weather Agent", status="success", data=result, confidence=0.90)
        except Exception as e:
            fallback = {
                "provider": "fallback",
                "forecast_days": 7,
                "tmax_c": 33.0,
                "rain_mm_next_48h": 0.0,
                "et0_mm_day": 5.5,
                "heat_stress_risk": "moderate"
            }
            return AgentResult(
                agent_name="Weather Agent",
                status="fallback",
                data=fallback,
                confidence=0.55,
                notes=f"Weather API failed: {e}"
            )
