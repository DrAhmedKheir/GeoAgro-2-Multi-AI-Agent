# APSIM Next Generation Integration

## Objective
Use APSIM Next Generation as the only crop modeling engine in this prototype.

## Integration options

### Option 1 — APSIM CLI
1. Install APSIM Next Generation on the server.
2. Set `APSIM_MODE=cli`.
3. Set `APSIM_EXE_PATH=/path/to/Models.exe` or APSIM executable.
4. Prepare APSIM templates for each crop/system.
5. Dynamically inject weather, soil, crop and management parameters.
6. Run APSIM from Python.
7. Parse Report.csv.
8. Return JSON to the APSIM Agent.

### Option 2 — APSIM Server
1. Build a separate APSIM microservice.
2. Set `APSIM_MODE=server`.
3. Set `APSIM_SERVER_URL=https://.../apsim`.
4. The GeoAgro orchestrator sends JSON payload to APSIM server.

## Required APSIM inputs
- Weather: Tmax, Tmin, rainfall, radiation, ET0 or variables needed by APSIM.
- Soil: texture, bulk density, LL, DUL, SAT, organic carbon, pH, salinity if available.
- Crop: crop name, cultivar, sowing date, crop stage.
- Management: irrigation, fertilizer, planting density, residue.
- Location: lat/lon.

## Required outputs
- Recommended irrigation.
- Water stress index.
- Nitrogen stress index.
- Yield risk.
- Predicted yield.
- Scenario comparison.
