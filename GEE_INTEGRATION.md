# Google Earth Engine Integration

## Objective
Replace the placeholder GEE Agent with real satellite analytics.

## Recommended outputs
- NDVI.
- EVI.
- LAI proxy.
- Crop stress index.
- Vegetation anomaly.
- Cloud-free observation date.
- Field-level time series.

## Implementation steps
1. Configure GEE service account.
2. Store farmer field boundary as GeoJSON.
3. Query Sentinel-2 SR Harmonized.
4. Apply cloud mask.
5. Calculate NDVI/EVI.
6. Aggregate over field polygon.
7. Return structured JSON to Remote Sensing Agent.
8. Store results in GeoAgro database.
