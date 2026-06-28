from geoagro.schemas import FarmerRequest, AgentResult


class GEEAgent:
    """
    Remote Sensing / Google Earth Engine Agent.

    This class returns a fallback output unless GEE is configured.
    See geoagro/services/gee_script_template.py for the production GEE script template.

    Production workflow:
    1. Authenticate using GEE service account.
    2. Read field boundary from GeoAgro database as GeoJSON.
    3. Query Sentinel-2 SR Harmonized.
    4. Mask clouds.
    5. Calculate NDVI/EVI.
    6. Return field-level summary and anomaly.
    """

    def run(self, req: FarmerRequest) -> AgentResult:
        # This is a safe placeholder because GEE requires credentials and project setup.
        data = {
            "provider": "gee-template",
            "ndvi": 0.62,
            "evi": 0.41,
            "lai_proxy": 2.7,
            "crop_stress_index": "medium",
            "cloud_free_observation_days_ago": 4,
            "note": "Replace with GEE script in geoagro/services/gee_script_template.py"
        }
        return AgentResult(agent_name="Remote Sensing / GEE Agent", status="template", data=data, confidence=0.75)
