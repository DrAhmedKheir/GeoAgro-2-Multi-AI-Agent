from geoagro.config import settings
from geoagro.schemas import AgentResult


class ExpertValidationAgent:
    """
    Human-in-the-loop validation.

    Rules:
    - Low confidence -> expert review.
    - Pest/disease or chemical recommendation -> expert review.
    - Conflicting evidence -> expert review.
    - Missing critical data -> expert review.
    """

    def evaluate(self, advisory_type: str, confidence: float, agent_results: list[AgentResult]) -> tuple[bool, list[str]]:
        reasons: list[str] = []

        if confidence < settings.expert_review_confidence_threshold:
            reasons.append(f"Confidence below threshold: {confidence:.2f}")

        if advisory_type in ["crop_diagnosis", "pest_control", "disease_control", "chemical_control"]:
            reasons.append("High-risk advisory type requires expert validation.")

        failed_agents = [a.agent_name for a in agent_results if a.status == "failed"]
        if failed_agents:
            reasons.append("Failed agents: " + ", ".join(failed_agents))

        fallback_agents = [a.agent_name for a in agent_results if a.status == "fallback"]
        if len(fallback_agents) >= 2:
            reasons.append("Multiple agents used fallback data: " + ", ".join(fallback_agents))

        return len(reasons) > 0, reasons
