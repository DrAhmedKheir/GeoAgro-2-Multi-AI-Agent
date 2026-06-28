from geoagro.schemas import FarmerRequest, AgentResult
from geoagro.services.apsim_runner import APSIMRunner


class APSIMAgent:
    """
    APSIM Next Generation Agent.

    Only crop modeling agent in this prototype.
    DSSAT and STICS are intentionally excluded.
    """

    def run(self, req: FarmerRequest, weather: dict, soil: dict, iot: dict) -> AgentResult:
        payload = {
            "country": req.country,
            "system": req.system,
            "crop": req.crop,
            "lat": req.lat,
            "lon": req.lon,
            "field_id": req.field_id,
            "crop_stage": req.crop_stage,
            "sowing_date": req.sowing_date,
            "weather": weather,
            "soil": soil,
            "iot": iot,
            "management": {
                "question": req.question
            }
        }

        try:
            result = APSIMRunner().run(payload)
            confidence = 0.82 if result.get("mode") != "fallback" else 0.65
            return AgentResult(agent_name="APSIM Next Generation Agent", status="success", data=result, confidence=confidence)
        except Exception as e:
            return AgentResult(agent_name="APSIM Next Generation Agent", status="failed", data={}, confidence=0.0, notes=str(e))
