from geoagro.schemas import FarmerRequest, AgentResult


class SoilAgent:
    """
    Soil Agent.

    Production:
    - Connect to SoilGrids/ISRIC.
    - Add national soil maps and local soil lab data.
    - Add soil hydraulic properties needed by APSIM.
    """

    def run(self, req: FarmerRequest) -> AgentResult:
        if req.country == "Egypt":
            data = {
                "texture": "clay loam",
                "awc_mm_m": 165,
                "salinity_risk": "medium",
                "ph": 7.8,
                "organic_carbon_percent": 0.75,
                "bulk_density_g_cm3": 1.32
            }
        elif req.country == "GCC":
            data = {
                "texture": "sand",
                "awc_mm_m": 55,
                "salinity_risk": "high",
                "ph": 8.1,
                "organic_carbon_percent": 0.25,
                "bulk_density_g_cm3": 1.55
            }
        elif req.country == "Morocco":
            data = {
                "texture": "sandy loam",
                "awc_mm_m": 105,
                "salinity_risk": "low",
                "ph": 7.6,
                "organic_carbon_percent": 0.65,
                "bulk_density_g_cm3": 1.40
            }
        else:
            data = {
                "texture": "loam",
                "awc_mm_m": 130,
                "salinity_risk": "low",
                "ph": 7.2,
                "organic_carbon_percent": 0.9,
                "bulk_density_g_cm3": 1.35
            }

        return AgentResult(agent_name="Soil Agent", status="success", data=data, confidence=0.78)
