# Telecom & Utility Network QA/QC Validation Tool

Automated spatial and attribute validation pipeline built in Python (`GeoPandas`, `Shapely`, `Pandas`) with config-driven rules (`config.json`) for Telecom fiber cables and Utility (water/power) pipelines.

## What It Validates
- **Attribute & Domain Integrity:** Required fields, owner presence, allowed `domain` and `status` values.
- **Geometry Quality:** Empty/null geometries, OGC validity checks, zero-length lines.
- **Network Connectivity:** Start/end node snapping check using metric CRS (`EPSG:32644`) and configurable tolerance.
- **Reporting:** Exports an audit-ready CSV (`outputs/validation_report.csv`) with rule-level summaries.

## Project Structure
- `scripts/create_sample_data.py` — Generates synthetic `network_nodes.geojson` and `network_lines.geojson` with intentional QA defects.
- `scripts/config.json` — Configurable domains, statuses, required fields, and snap tolerance.
- `scripts/validate_network.py` — Runs validation rules and writes the error report.
- `outputs/validation_report.csv` — Generated QA output.

## How to Run
```bash
cd /d C:\GIS_Automation\telecom_utility_validation
python scripts\create_sample_data.py
python scripts\validate_network.py
