"""
Google Earth Engine production script template.

Install:
    pip install earthengine-api geemap

Authenticate:
    earthengine authenticate

Service account production:
    ee.ServiceAccountCredentials(service_account, private_key_path)

This script should be adapted by the GeoAgro GEE developer.
"""

GEE_SENTINEL2_NDVI_TEMPLATE = r"""
import ee

def get_field_ndvi_summary(field_geojson, start_date, end_date):
    ee.Initialize()

    geom = ee.Geometry(field_geojson["geometry"])

    s2 = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(geom)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 30))
    )

    def mask_s2_clouds(image):
        scl = image.select("SCL")
        mask = scl.neq(3).And(scl.neq(8)).And(scl.neq(9)).And(scl.neq(10))
        return image.updateMask(mask)

    def add_indices(image):
        ndvi = image.normalizedDifference(["B8", "B4"]).rename("NDVI")
        evi = image.expression(
            "2.5 * ((NIR - RED) / (NIR + 6 * RED - 7.5 * BLUE + 1))",
            {
                "NIR": image.select("B8"),
                "RED": image.select("B4"),
                "BLUE": image.select("B2")
            }
        ).rename("EVI")
        return image.addBands([ndvi, evi])

    collection = s2.map(mask_s2_clouds).map(add_indices)
    latest = collection.sort("system:time_start", False).first()

    stats = latest.select(["NDVI", "EVI"]).reduceRegion(
        reducer=ee.Reducer.mean().combine(ee.Reducer.stdDev(), "", True),
        geometry=geom,
        scale=10,
        maxPixels=1e9
    )

    return stats.getInfo()
"""
