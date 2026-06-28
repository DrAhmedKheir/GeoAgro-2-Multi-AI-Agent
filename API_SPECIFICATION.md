# API Specification

## Main endpoint

### POST /advisory

Input:

```json
{
  "country": "Egypt",
  "system": "irrigated",
  "language": "Arabic",
  "crop": "wheat",
  "question": "When should I irrigate?",
  "lat": 30.1,
  "lon": 31.2,
  "field_id": "EGY_FIELD_001",
  "crop_stage": "flowering"
}
```

Output:

```json
{
  "country": "Egypt",
  "system": "irrigated",
  "crop": "wheat",
  "advisory_type": "irrigation",
  "recommendation": "Irrigate tomorrow with 32 mm...",
  "recommendation_local_language": "...",
  "scientific_basis": {},
  "confidence": 0.76,
  "requires_expert_review": false,
  "expert_review_reason": [],
  "next_actions": []
}
```

## Expert endpoint

### POST /expert/approve

Used by expert dashboard to approve/edit/reject an advisory.

Production should add:
- advisory_id
- expert_id
- decision
- edited_recommendation
- comments
- timestamp
