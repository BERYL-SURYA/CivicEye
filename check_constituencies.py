import json

from shapely.geometry import shape
from app.services.constituency_service import find_constituency


# Load Coimbatore North boundary
file_path = "data/constituency_boundaries/118.geojson"

with open(file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

# Get a point guaranteed to be inside the polygon
polygon = shape(data["geometry"])
test_point = polygon.representative_point()

latitude = test_point.y
longitude = test_point.x

print("TEST GPS LOCATION")
print("Latitude:", latitude)
print("Longitude:", longitude)

# Detect constituency
result = find_constituency(latitude, longitude)

print("\nDETECTION RESULT")
print(result)