# AgroMonitoring

Satellite-based agricultural monitoring platform for a small study area near
Poznan, Poland.

> Project status: the initial Python CLI and test environment are ready.
> Sentinel-2 processing is planned for the proof of concept.

AgroMonitoring is an educational, end-to-end geospatial data engineering project.
It discovers Sentinel-2 Level-2A observations, processes multispectral raster
data, calculates vegetation indices, aggregates results by agricultural field,
and publishes the results through an interactive web application.

The project is intentionally developed in small, verifiable iterations. The
first milestone is a local proof of concept; the final milestone is a public
Docker Compose deployment on a resource-constrained VPS.

## Quick start

With Python 3.12 and [uv](https://docs.astral.sh/uv/getting-started/installation/),
run these commands from the repository root.

```shell
uv sync --locked
uv run --locked agromonitoring --help
uv run --locked pytest
```

With Docker running, build the image and display the CLI help. The second
command runs the same test suite as GitHub Actions.

```shell
docker compose run --rm --build processing
docker compose run --rm processing pytest
```

## Project goals

- Learn practical remote sensing and geospatial data engineering.
- Build reproducible raster and vector processing modules in Python.
- Automate incremental and historical processing with Apache Airflow.
- Store cloud-native raster products and field-level time series.
- Publish an English-language interactive agricultural monitoring dashboard.
- Deploy the complete demonstration system on a single VPS.

AgroMonitoring is a monitoring and demonstration system. Low NDVI or an NDVI change
is treated as a potential anomaly, not as proof of crop disease or yield loss.

## Study area

The study area will be located in an agricultural zone near Poznan,
Wielkopolskie Voivodeship, Poland.

Development will use progressively larger areas:

| Stage | Area | Purpose |
| --- | ---: | --- |
| Proof of concept | 3 x 3 km (9 km2) | Fast processing and algorithm validation |
| Public MVP | Up to 5 x 5 km (25 km2) | Historical monitoring and web demonstration |
| Optional scale test | 10 x 10 km (100 km2) | Validate scalability without changing the code |

The exact area will be stored as a versioned GeoJSON file. Source coordinates
will use WGS 84 (`EPSG:4326`); raster processing and area calculations are
expected to use WGS 84 / UTM zone 33N (`EPSG:32633`). These choices will be
confirmed after the final AOI is selected.

## MVP scope

The first vertical slice will process one clear Sentinel-2 L2A observation:

1. Search for scenes through the Copernicus Data Space Ecosystem STAC API.
2. Select the required spectral and quality assets.
3. Read or download data for the configured AOI.
4. Apply reflectance scaling and offsets from product metadata.
5. Align the quality mask and spectral bands on a common 10 m grid.
6. Mask clouds, cloud shadows, snow, invalid pixels, and NoData.
7. Calculate NDVI and create a true-color RGB product.
8. Write Cloud Optimized GeoTIFFs (COGs).
9. Calculate zonal statistics for several test field polygons.
10. Validate the output automatically and visually in QGIS.

The initial assets are:

| Purpose | Sentinel-2 L2A assets | Native resolution |
| --- | --- | ---: |
| Blue | B02 | 10 m |
| Green | B03 | 10 m |
| Red | B04 | 10 m |
| Near infrared | B08 | 10 m |
| Scene classification | SCL | 20 m |

The categorical SCL layer must be resampled with nearest-neighbour resampling.
Continuous reflectance bands and categorical masks must never share an implicit
resampling policy.

## Data sources

- [Copernicus Data Space Ecosystem STAC](https://documentation.dataspace.copernicus.eu/APIs/STAC.html)
  for Sentinel-2 L2A discovery and metadata.
- [Copernicus Data Space Ecosystem S3](https://documentation.dataspace.copernicus.eu/APIs/S3.html)
  for access to individual product assets. A free CDSE account and S3
  credentials are required.
- [ARiMR Geoportal](https://www.gov.pl/web/arimr/geoportal-arimr---serwis-z-danymi-przestrzennymi)
  as the preferred source to investigate for official LPIS/GSA data.
- Open field-boundary data or manually prepared test polygons as a fallback if
  official field boundaries cannot be licensed for this educational project.
- OpenStreetMap for supplementary context layers.
- Open-Meteo in a later milestone.

Official ARiMR access is not assumed to be available. The proof of concept will
therefore use a small, clearly identified test dataset until access and reuse
conditions are confirmed. Cadastral parcels must not be presented as crop-field
boundaries without an explicit qualification.

## Target architecture

```mermaid
flowchart LR
    CDSE[CDSE STAC and S3] --> INGEST[Discovery and ingestion]
    INGEST --> BRONZE[Bronze metadata and source assets]
    BRONZE --> PROCESS[Raster and vector processing]
    PROCESS --> SILVER[Silver COG and GeoParquet]
    SILVER --> ANALYTICS[Field statistics and anomaly analysis]
    ANALYTICS --> GOLD[Gold PostGIS time series and anomaly polygons]
    SILVER --> TILES[TiTiler]
    GOLD --> API[FastAPI and pg_tileserv]
    TILES --> WEB[Vue and OpenLayers]
    API --> WEB
```

Storage follows a medallion model:

- **Bronze:** STAC metadata, source references, and temporary or retained raw
  assets when justified.
- **Silver:** aligned and clipped COGs, normalized field geometries, GeoParquet,
  and intermediate quality information.
- **Gold:** field-level observations, time series, change metrics, anomaly
  polygons, and API-ready records.

Raster products will be stored in S3-compatible object storage. Field
geometries, observations, and time series will be stored in PostgreSQL/PostGIS.

## Target technology stack

- Python, NumPy, Rasterio/GDAL, GeoPandas, Shapely, and ExactExtract
- PySTAC Client for catalogue access
- Cloud Optimized GeoTIFF and GeoParquet
- Apache Airflow for orchestration after the standalone processing code works
- MinIO for S3-compatible application storage
- PostgreSQL/PostGIS for field-level analytics
- FastAPI, TiTiler, and pg_tileserv for publication
- Vue 3, OpenLayers, and Chart.js for the web application
- Docker Compose for development and production deployment
- Pytest and GitHub Actions for automated verification
- GitHub Container Registry (GHCR) for production images

Kafka, Spark, Kubernetes, Celery workers, and distributed processing are out of
scope unless measurements demonstrate a real need.

## Deployment constraints

The public demonstration must run on one Ubuntu x86 VPS with:

- 4 GB RAM;
- 40 GB local storage;
- Docker Compose;
- public HTTPS access.

This constraint shapes the implementation:

- only one memory-intensive raster job may run at a time;
- full Sentinel-2 SAFE archives will not be retained;
- processing will clip to the AOI as early as the source allows;
- temporary assets and logs will have explicit retention rules;
- Docker images will be built in GitHub Actions, not on the VPS;
- PostgreSQL, MinIO, and Airflow will not be exposed directly to the internet;
- important database and configuration backups must be stored outside the VPS.

## Development principles

- Keep geospatial business logic independent of Airflow.
- Provide a command-line entry point before adding orchestration.
- Make the AOI, dates, thresholds, paths, and processing version configurable.
- Use deterministic output paths and explicit idempotency keys.
- Pass file/object references between Airflow tasks, not raster arrays.
- Read rasters by window and avoid unnecessary in-memory copies.
- Record scene ID, acquisition time, processing baseline, algorithm version,
  AOI version, quality metrics, and source references with every result.
- Keep code, documentation, and code comments in English.
- Never commit credentials or operational geospatial data to Git.

## Repository and delivery workflow

GitHub will be the source of truth for code, configuration templates,
documentation, issues, milestones, and releases. Large rasters, database files,
runtime volumes, credentials, and backups will not be committed.

Development will use small feature branches and reviewable pull requests. CI
will be introduced incrementally: formatting and unit tests first, followed by
integration tests, image builds, GHCR publication, and finally controlled VPS
deployment.

## Current decisions

| Decision | Current choice |
| --- | --- |
| Initial AOI | 3 x 3 km agricultural area near Poznan |
| Public MVP AOI | Up to 5 x 5 km |
| Initial products | NDVI and RGB |
| Initial field boundaries | Test polygons until official access is resolved |
| Processing model | Standalone Python first, Airflow second |
| Deployment model | Single-node Docker Compose |
| Production host | Ubuntu x86 VPS, 4 GB RAM, 40 GB storage |
| Source control | GitHub monorepo |
| Container registry | GHCR |

## Current status

- [x] Initial requirements reviewed
- [x] CDSE STAC availability verified for the Poznan area
- [x] Field-boundary access risk identified
- [x] VPS constraints incorporated into the design
- [x] Initial implementation plan documented
- [x] Python CLI, smoke test, and Docker development setup added
- [ ] Exact AOI selected and committed
- [ ] Repository foundation created
- [ ] First STAC discovery command implemented

## License

The software license and dataset-specific attribution file will be selected
before publishing the first release. Every external dataset will retain its own
license, attribution, and reuse conditions.
