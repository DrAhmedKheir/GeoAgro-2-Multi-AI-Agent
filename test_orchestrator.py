from geoagro.schemas import FarmerRequest
from geoagro.orchestrator import MasterGeoAgroOrchestrator


def test_irrigation_advisory():
    req = FarmerRequest(
        country="Egypt",
        system="irrigated",
        language="English",
        crop="wheat",
        question="When should I irrigate?",
        lat=30.1,
        lon=31.2,
        field_id="EGY_FIELD_001"
    )
    res = MasterGeoAgroOrchestrator().run(req)
    assert res.advisory_type == "irrigation"
    assert res.crop == "wheat"
