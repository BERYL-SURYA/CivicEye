import os
import json

from shapely.geometry import shape, Point


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

BOUNDARY_FOLDER = os.path.join(
    BASE_DIR,
    "data",
    "constituency_boundaries"
)


def find_constituency(latitude, longitude):

    point = Point(longitude, latitude)

    for filename in os.listdir(BOUNDARY_FOLDER):

        if not filename.endswith(".geojson"):
            continue

        file_path = os.path.join(BOUNDARY_FOLDER, filename)

        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        properties = data.get("properties", {})
        geometry_data = data.get("geometry")

        if not geometry_data:
            continue

        polygon = shape(geometry_data)

        if polygon.covers(point):

            return {
                "constituency_number": properties.get("acNo"),
                "constituency_name": properties.get("acName"),
                "quality": properties.get("quality")
            }

    return None