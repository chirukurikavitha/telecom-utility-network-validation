from pathlib import Path
import geopandas as gpd
from shapely.geometry import Point, LineString

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 1. Junctions / Nodes (Manholes, Poles, Valves) - EPSG:32644 (UTM Zone 44N - meters)
nodes_data = [
    {"node_id": "MH-01", "node_type": "Manhole", "domain": "Telecom", "status": "Active", "geometry": Point(235000.0, 1925000.0)},
    {"node_id": "MH-02", "node_type": "Manhole", "domain": "Telecom", "status": "Active", "geometry": Point(235100.0, 1925000.0)},
    {"node_id": "PL-03", "node_type": "Pole", "domain": "Telecom", "status": "Active", "geometry": Point(235200.0, 1925000.0)},
    {"node_id": "VL-04", "node_type": "Valve", "domain": "Utility_Water", "status": "Active", "geometry": Point(235000.0, 1925100.0)},
    {"node_id": "VL-05", "node_type": "Valve", "domain": "Utility_Water", "status": "Active", "geometry": Point(235150.0, 1925100.0)},
    {"node_id": "MH-06", "node_type": "Manhole", "domain": "Telecom", "status": "Planned", "geometry": Point(235300.0, 1925050.0)},
]

nodes_gdf = gpd.GeoDataFrame(nodes_data, crs="EPSG:32644")
nodes_path = DATA_DIR / "network_nodes.geojson"
nodes_gdf.to_file(nodes_path, driver="GeoJSON")

# 2. Linear Assets (Fiber Cables & Water Pipelines) - intentional QA errors for testing
lines_data = [
    {
        "asset_id": "FBR-01",
        "asset_type": "Fiber_Cable",
        "domain": "Telecom",
        "status": "Active",
        "owner": "TelcoA",
        "geometry": LineString([(235000.0, 1925000.0), (235100.0, 1925000.0)]),
    },
    {
        "asset_id": "FBR-02",
        "asset_type": "Fiber_Cable",
        "domain": "Telecom",
        "status": "Active",
        "owner": "TelcoA",
        "geometry": LineString([(235100.0, 1925000.0), (235200.0, 1925000.0)]),
    },
    # Error 1: Invalid status value
    {
        "asset_id": "FBR-03",
        "asset_type": "Fiber_Cable",
        "domain": "Telecom",
        "status": "UnknownStatus",
        "owner": "TelcoB",
        "geometry": LineString([(235200.0, 1925000.0), (235300.0, 1925050.0)]),
    },
    # Error 2: Missing owner (None)
    {
        "asset_id": "PIP-01",
        "asset_type": "Water_Pipe",
        "domain": "Utility_Water",
        "status": "Active",
        "owner": None,
        "geometry": LineString([(235000.0, 1925100.0), (235150.0, 1925100.0)]),
    },
    # Error 3: Disconnected / Gap at end
    {
        "asset_id": "FBR-04",
        "asset_type": "Fiber_Cable",
        "domain": "Telecom",
        "status": "Planned",
        "owner": "TelcoA",
        "geometry": LineString([(235100.0, 1925000.0), (235125.0, 1925080.0)]),
    },
    # Error 4: Zero-length line
    {
        "asset_id": "PIP-02",
        "asset_type": "Water_Pipe",
        "domain": "Utility_Water",
        "status": "Active",
        "owner": "Municipal",
        "geometry": LineString([(235150.0, 1925100.0), (235150.0, 1925100.0)]),
    },
]

lines_gdf = gpd.GeoDataFrame(lines_data, crs="EPSG:32644")
lines_path = DATA_DIR / "network_lines.geojson"
lines_gdf.to_file(lines_path, driver="GeoJSON")

print(f"Created {nodes_path} ({len(nodes_gdf)} nodes)")
print(f"Created {lines_path} ({len(lines_gdf)} lines)")
