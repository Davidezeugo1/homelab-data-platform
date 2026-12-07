# Homelab Data Platform

## Overview

This repository documents my self-hosted learning environment
for developing practical data engineering skills.

The project focuses on infrastructure, data ingestion,
storage, transformation, orchestration, monitoring,
data quality, and analytics.

### Technology Stack

- Infrastructure: Proxmox VE and Proxmox Backup Server
- Programming: Python and SQL
- Streaming: Apache Kafka
- Processing: Apache Spark
- Orchestration: Apache Airflow
- Object Storage: MinIO (S3-compatible)
- Databases: PostgreSQL and MariaDB
- Network: Bind3 and Nginx
- Monitoring: Uptime Kuma and Proxmox datacenter manager
- Version Control: Git and GitHub
- Planned Analytics: Apache Superset

### Repository Structure

- `docs/` — Architecture, setup, operations, and troubleshooting
- `diagrams/` — Sanitized architecture and data-flow diagrams
- `infrastructure/` — Safe, reusable configuration examples
- `scripts/` — Health checks and operational utilities
- `projects/weather-etl/` — First end-to-end ETL project


### Project Status

1.[Weather ETL Pipeline](projects/weather-etl/README.md) — Implemented and orchestrated with Apache Airflow. Includes API extraction, data validation, MinIO storage, automated tests, and GitHub Actions CI.
2. **NYC Taxi Data Lake** — Planned.
3. **Crypto Streaming Pipeline** — Planned.
4. **Pipeline Observability Dashboard** — Planned.

### Security

This public repository intentionally excludes credentials,
private keys, tokens, and sensitive infrastructure details.
Configuration examples will be sanitized before publication.

### Status

Infrastructure foundation fully established.
Weather ETL (first project) planned next
analytics dashboard planned after first pipeline.
