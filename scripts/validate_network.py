import json
from pathlib import Path
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SCRIPTS_DIR = BASE_DIR / "scripts"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_config(config_path: Path) -> dict:
    with config_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate_network(lines_gdf: gpd.GeoDataFrame, nodes_gdf: gpd.GeoDataFrame, config: dict) -> pd.DataFrame:
    errors = []
    required_fields = config["required_fields"]
    allowed_domains = set(config["allowed_domains"])
    allowed_statuses = set(config["allowed_statuses"])
    tolerance = float(config["snap_tolerance_meters"])

    node_geoms = list(nodes_gdf.geometry)

    for idx, row in lines_gdf.iterrows():
        asset_id = row.get("asset_id", f"ROW_{idx}")
        geom = row.geometry

        # 1. Required / Null attribute checks
        for field in required_fields:
            val = row.get(field)
            if pd.isna(val) or str(val).strip() == "":
                errors.append({
                    "asset_id": asset_id,
                    "rule": "REQUIRED_FIELD_MISSING",
                    "severity": "HIGH",
                    "details": f"Missing required field '{field}'",
                })

        if pd.isna(row.get("owner")) or str(row.get("owner")).strip() == "":
            errors.append({
                "asset_id": asset_id,
                "rule": "OWNER_MISSING",
                "severity": "MEDIUM",
                "details": "Owner attribute is null/empty",
            })

        # 2. Domain & Status checks
        domain_val = row.get("domain")
        if pd.notna(domain_val) and domain_val not in allowed_domains:
            errors.append({
                "asset_id": asset_id,
                "rule": "INVALID_DOMAIN",
                "severity": "HIGH",
                "details": f"Invalid domain '{domain_val}'",
            })

        status_val = row.get("status")
        if pd.notna(status_val) and status_val not in allowed_statuses:
            errors.append({
                "asset_id": asset_id,
                "rule": "INVALID_STATUS",
                "severity": "HIGH",
                "details": f"Invalid status '{status_val}'",
            })

        # 3. Geometry checks
        if geom is None or geom.is_empty:
            errors.append({
                "asset_id": asset_id,
                "rule": "EMPTY_GEOMETRY",
                "severity": "HIGH",
                "details": "Geometry is null or empty",
            })
            continue

        if not geom.is_valid:
            errors.append({
                "asset_id": asset_id,
                "rule": "INVALID_GEOMETRY",
                "severity": "HIGH",
                "details": "Geometry failed OGC validity check",
            })

        if geom.length == 0:
            errors.append({
                "asset_id": asset_id,
                "rule": "ZERO_LENGTH_LINE",
                "severity": "HIGH",
                "details": "Line length is 0 meters",
            })
            continue

        # 4. Endpoint-to-Node connectivity / snapping check
        coords = list(geom.coords)
        start_pt = Point(coords[0])
        end_pt = Point(coords[-1])

        start_dist = min(start_pt.distance(n) for n in node_geoms)
        end_dist = min(end_pt.distance(n) for n in node_geoms)

        if start_dist > tolerance:
            errors.append({
                "asset_id": asset_id,
                "rule": "START_NODE_DISCONNECTED",
                "severity": "MEDIUM",
                "details": f"Start point is {start_dist:.2f}m from nearest node (tolerance={tolerance}m)",
            })

        if end_dist > tolerance:
            errors.append({
                "asset_id": asset_id,
                "rule": "END_NODE_DISCONNECTED",
                "severity": "MEDIUM",
                "details": f"End point is {end_dist:.2f}m from nearest node (tolerance={tolerance}m)",
            })

    return pd.DataFrame(errors)


def main() -> None:
    config = load_config(SCRIPTS_DIR / "config.json")
    lines_gdf = gpd.read_file(DATA_DIR / "network_lines.geojson")
    nodes_gdf = gpd.read_file(DATA_DIR / "network_nodes.geojson")

    # Ensure metric CRS for accurate distance calculation
    if lines_gdf.crs != "EPSG:32644":
        lines_gdf = lines_gdf.to_crs("EPSG:32644")
    if nodes_gdf.crs != "EPSG:32644":
        nodes_gdf = nodes_gdf.to_crs("EPSG:32644")

    report_df = validate_network(lines_gdf, nodes_gdf, config)
    report_path = OUTPUT_DIR / "validation_report.csv"
    report_df.to_csv(report_path, index=False)

    print(f"Total lines checked: {len(lines_gdf)}")
    print(f"Total errors found:  {len(report_df)}")
    if not report_df.empty:
        print("\nErrors by rule:")
        print(report_df["rule"].value_counts().to_string())
    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    main()
