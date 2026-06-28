# IoT Integration

## Supported options
- MQTT broker.
- REST API.
- CSV/database fallback.

## Recommended variables
- Soil moisture.
- Soil temperature.
- EC/salinity.
- Air temperature.
- Relative humidity.
- CO2 for greenhouse.
- Irrigation flow meter if available.

## Production steps
1. Define sensor metadata.
2. Configure field_id and sensor_id.
3. Implement sensor quality control.
4. Store data in time-series database.
5. Feed latest readings to IoT Agent.
