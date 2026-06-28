import datetime as dt
from geoagro.schemas import FarmerRequest, AdvisoryResponse, AgentResult
from geoagro.agents.weather_agent import WeatherAgent
from geoagro.agents.gee_agent import GEEAgent
from geoagro.agents.iot_agent import IoTAgent
from geoagro.agents.soil_agent import SoilAgent
from geoagro.agents.apsim_agent import APSIMAgent
from geoagro.agents.rag_agent import RAGKnowledgeAgent
from geoagro.agents.language_agent import MultilingualCommunicationAgent
from geoagro.agents.expert_validation_agent import ExpertValidationAgent


def detect_intent(question: str) -> str:
    q = question.lower()
    if any(x in q for x in ["irrigate", "irrigation", "water", "ري", "روي"]):
        return "irrigation"
    if any(x in q for x in ["yellow", "leaf", "leaves", "disease", "pest", "اصفر", "مرض"]):
        return "crop_diagnosis"
    if any(x in q for x in ["fertilizer", "nitrogen", "urea", "سماد"]):
        return "fertilizer"
    if any(x in q for x in ["sow", "plant", "زراعة"]):
        return "sowing_date"
    return "general_advisory"


class MasterGeoAgroOrchestrator:
    """
    Master GeoAgro Multi-AI Agent Orchestrator.

    This class coordinates all specialized agents.
    """

    def run(self, req: FarmerRequest) -> AdvisoryResponse:
        intent = detect_intent(req.question)

        weather = WeatherAgent().run(req)
        gee = GEEAgent().run(req)
        iot = IoTAgent().run(req)
        soil = SoilAgent().run(req)
        rag = RAGKnowledgeAgent().run(req)

        agent_results: list[AgentResult] = [weather, gee, iot, soil, rag]

        if intent == "irrigation":
            apsim = APSIMAgent().run(req, weather.data, soil.data, iot.data)
            agent_results.append(apsim)
            recommendation, confidence = self._synthesize_irrigation(req, weather, soil, iot, apsim)
        elif intent == "crop_diagnosis":
            recommendation = (
                "Expert review is required before sending final recommendation. "
                "Use image diagnosis, weather, soil, and nutrient status to separate disease from nutrient deficiency."
            )
            confidence = 0.62
        else:
            recommendation = (
                f"Use GeoAgro 2.0 advisory workflow for {req.crop}: combine weather forecast, remote sensing, soil, "
                f"IoT where available, APSIM simulation, and agronomic knowledge base."
            )
            confidence = 0.72

        requires_review, review_reasons = ExpertValidationAgent().evaluate(intent, confidence, agent_results)

        if requires_review:
            final_recommendation = recommendation + " Expert review is required before sending final recommendation."
        else:
            final_recommendation = recommendation

        local = MultilingualCommunicationAgent().translate(final_recommendation, req.language)

        scientific_basis = {
            "intent": intent,
            "agents": [a.model_dump() for a in agent_results],
            "architecture_note": "DSSAT and STICS are excluded; APSIM Next Generation is the only crop model agent in this prototype."
        }

        next_actions = [
            "Return advisory to GeoAgro mobile app.",
            "Store advisory and agent outputs in GeoAgro data lake.",
            "Show simulation and evidence in expert dashboard.",
        ]
        if requires_review:
            next_actions.append("Route case to human expert validation queue.")

        return AdvisoryResponse(
            country=req.country,
            system=req.system,
            crop=req.crop,
            advisory_type=intent,
            recommendation=final_recommendation,
            recommendation_local_language=local,
            scientific_basis=scientific_basis,
            confidence=round(confidence, 2),
            requires_expert_review=requires_review,
            expert_review_reason=review_reasons,
            next_actions=next_actions,
            generated_at=dt.datetime.utcnow().isoformat() + "Z"
        )

    def _synthesize_irrigation(
        self,
        req: FarmerRequest,
        weather: AgentResult,
        soil: AgentResult,
        iot: AgentResult,
        apsim: AgentResult
    ) -> tuple[str, float]:
        apsim_data = apsim.data or {}
        irrigation_mm = apsim_data.get("recommended_irrigation_mm", 0)

        if irrigation_mm > 0:
            rec = f"Irrigate tomorrow with {irrigation_mm} mm because soil moisture is low and no rainfall is expected."
        else:
            rec = "No irrigation is required in the next 48 hours."

        confidence_values = [weather.confidence, soil.confidence, apsim.confidence]
        if iot.confidence > 0:
            confidence_values.append(iot.confidence)
        confidence = sum(confidence_values) / len(confidence_values)

        return rec, confidence
