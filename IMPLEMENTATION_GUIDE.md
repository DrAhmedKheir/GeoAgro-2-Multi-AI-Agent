# GeoAgro 2.0 Implementation Guide

## Goal
Develop a production-ready Multi-AI Agent backend that can be used by GeoAgro mobile app, expert dashboard, and policy dashboard.

## Implementation phases

### Phase 1 — Transition and Assessment
- Review existing GeoAgro versions.
- Document all modules, APIs, databases and dashboards.
- Identify reusable modules and country-specific modules.

### Phase 2 — Foundation
- Deploy development backend on ICARDA-approved server/cloud.
- Prepare database and storage.
- Set up API security.
- Set up RAG knowledge repository.

### Phase 3 — Scientific Agent Integration
- Weather Agent.
- GEE Agent.
- IoT Agent.
- Soil Agent.
- APSIM Agent.
- RAG Knowledge Agent.
- Language Agent.
- Expert Validation Agent.

### Phase 4 — App and Dashboard Integration
- Mobile app calls `/advisory`.
- Expert dashboard receives flagged cases.
- Policy dashboard receives aggregated analytics.

### Phase 5 — Validation
- Compare recommendations with experts.
- Compare APSIM outputs with field data.
- Use farmer feedback to refine rules and models.

## Key design principle
The GeoAgro app should call only the Master Orchestrator. The orchestrator decides which scientific agents to call.
