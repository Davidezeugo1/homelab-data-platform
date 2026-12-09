# Weather ETL Pipeline

## Overview

This project is an automated Weather ETL pipeline that collects weather data for a specified latitude and longitude using the Open-Meteo API.

The pipeline extracts the raw API response and stores it in a MinIO object storage bucket. It then retrieves the raw data, validates the weather information, and transforms it into a smaller, structured JSON record. The validated data is stored separately in a second MinIO bucket.

Apache Airflow orchestrates the extraction, validation, and storage tasks, while Python handles the data processing, validation, and application-level error handling.

The project also includes automated tests with pytest and continuous integration using GitHub Actions.

## Architecture

The pipeline currently implements two layers of a medallion-style architecture, separating raw source data from validated output.

- **Raw data (Bronze layer):** The original Open-Meteo API response is stored in the `raw-data` MinIO bucket. Preserving the original response provides a reference for debugging, auditing, reprocessing, and future analysis.
- **Validated data (Silver layer):** After extraction, the pipeline retrieves the raw response, validates the temperature and required data structure, and transforms the response into a smaller JSON record. This record is stored in the `validated-data` MinIO bucket.

This separation improves data quality, simplifies downstream consumption, and preserves the original source data for troubleshooting and future transformations.

Apache Airflow orchestrates the three pipeline tasks:

1. Extract weather data.
2. Validate and transform the raw response.
3. Store the validated record.

### Architecture Diagram

```mermaid
flowchart TD
    A[Open-Meteo API] --> B[Extract] 
    B --> C[MinIO Raw Data - Bronze]
    C --> D[Validate and Transform]
    D --> F[Store]
    F --> E[MinIO Validated Data - Silver]
    subgraph AF [Airflow DAG - ExternalPythonOperator]
        B
        D
        F
    end
    B -.->|XCom: raw_object_key| D
    D -.->|XCom: validated_weather| F
    B -.->|XCom: raw_object_key| F
    subgraph CI [GitHub Actions - CI]
        G[Code Push or Pull Request]
        H[Install Dependencies]
        I[Run pytest]
        J[Test Results]
        G --> H --> I --> J
    end
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Implements the ETL pipeline, including API requests, data validation, transformation, and storage operations. |
| Open-Meteo API | Provides weather data through HTTP API requests and JSON responses. |
| MinIO | Provides S3-compatible object storage for preserving raw API responses and storing validated weather records. |
| Apache Airflow 3.3.2 | Orchestrates the ETL workflow, manages task dependencies, execution status, and retries. |
| pytest | Runs automated tests to verify pipeline functionality, validation rules, and error-handling behavior. |
| GitHub Actions | Automates test execution through continuous integration when code is pushed or pull requests are opened. |

## Pipeline Workflow

The Weather ETL pipeline consists of three main stages, orchestrated by Apache Airflow.

### 1. Extract

The `extract_weather()` function sends an HTTP request to the Open-Meteo API to retrieve weather data for a specified latitude and longitude.

The original API response is serialized as JSON and uploaded to the MinIO `raw-data` bucket.

### 2. Validate and Transform

The `validate_weather()` function retrieves the raw JSON object from MinIO and validates the response structure and temperature value.

If validation succeeds, the pipeline creates a smaller structured JSON record containing the location, observation time, temperature, units, and validation status.

### 3. Load

The `store_weather()` function uploads the validated JSON record to the MinIO `validated-data` bucket.

The same object key is used for both raw and validated records to maintain traceability between the two versions.

### Orchestration

Apache Airflow manages the execution order and dependencies between the three tasks:

`extract_weather` → `validate_weather` → `store_weather`

The DAG also defines retry behavior and task execution monitoring.

## Project Structure

```text
weather-etl/
├── src/
│   ├── __init__.py
│   ├── extract.py
│   ├── pipeline.py
│   ├── storage.py
│   └── validation.py
├── tests/
│   ├── test_extract.py
│   ├── test_object_key.py
│   ├── test_pipeline.py
│   ├── test_storage.py
│   ├── test_validation.py
│   └── test_validation_v2.py
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
├── run_weather_V2.py
└── README.md
```

- **`src/`** — Contains the pipeline's application modules for extraction, validation, storage, and pipeline logic.
- **`tests/`** — Contains automated tests for the pipeline's components and expected behavior.
- **`run_weather_V2.py`** — Main entry point for the current Weather ETL implementation.
- **`run_weather.py`** — Earlier version of the pipeline.
- **`requirements.txt`** — Lists runtime dependencies.
- **`requirements-dev.txt`** — Lists development and testing dependencies.
- **`pytest.ini`** — Configures pytest test discovery.

## Prerequisites

Before running the Weather ETL pipeline, ensure the following requirements are met:

- **Python 3.13** — Required to execute the ETL application.
- **Git** — Required to clone the project repository.
- **Open-Meteo API access** — Used as the weather data source. No API key is required.
- **MinIO server** — A running S3-compatible object storage service.
- **MinIO buckets** — Two buckets must exist:
  - `raw-data`
  - `validated-data`
- **MinIO credentials and configuration** — Valid access credentials and the MinIO endpoint must be configured before running the pipeline.

### MinIO Environment Variables

The pipeline uses environment variables to retrieve MinIO connection settings and credentials.

Configure the following variables before running the pipeline:

| Variable | Description |
|---|---|
| `MINIO_ENDPOINT` | MinIO server endpoint. |
| `MINIO_ACCESS_KEY` | MinIO access key. |
| `MINIO_SECRET_KEY` | MinIO secret key. |

Do not hardcode credentials in the application or commit secrets to version control.

## Installation and Configuration

### 1. Clone the Repository

Clone the repository and navigate to the Weather ETL project directory:

```bash
git clone https://github.com/Davidezeugo1/homelab-data-platform.git

cd homelab-data-platform/projects/weather-etl
```

### 2. Create a Python Virtual Environment

Create an isolated Python environment for the project:

```bash
python -m venv .venv
```

Activate the environment using the instructions for your operating system.

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows Git Bash:**

```bash
source .venv/Scripts/activate
```

**Linux and macOS:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

Install the project's runtime dependencies:

```bash
python -m pip install -r requirements.txt
```

To install the development and testing dependencies as well:

```bash
python -m pip install -r requirements-dev.txt
```

### 4. Configure MinIO Environment Variables

The pipeline uses environment variables to configure its connection to MinIO. Configure the following variables before executing the pipeline:

| Variable | Description |
|---|---|
| `MINIO_ENDPOINT` | URL of the MinIO server, including its API port. |
| `MINIO_ACCESS_KEY` | MinIO access key. |
| `MINIO_SECRET_KEY` | MinIO secret key. |

**Windows PowerShell:**

```powershell
$env:MINIO_ENDPOINT="http://your-minio-server:9000"
$env:MINIO_ACCESS_KEY="your-access-key"
$env:MINIO_SECRET_KEY="your-secret-key"
```

**Windows Git Bash, Linux, and macOS:**

```bash
export MINIO_ENDPOINT="http://your-minio-server:9000"
export MINIO_ACCESS_KEY="your-access-key"
export MINIO_SECRET_KEY="your-secret-key"
```

Replace the example values with the connection details and credentials for your own MinIO instance.

These environment variables must be configured in the terminal session used to run the pipeline. Activating a Python virtual environment does not automatically configure or persist them.

**Security:** Never hardcode credentials in the application or commit real credentials to version control.

### 5. Prepare MinIO Storage

Ensure that a MinIO server is running and that the following buckets have been created:

- `raw-data` — Stores the original Open-Meteo API responses.
- `validated-data` — Stores the validated and transformed weather records.

The MinIO credentials must have the permissions required to read from `raw-data` and write to both buckets.

### 6. Open-Meteo API

The pipeline uses the Open-Meteo API as its weather data source. No API key is required for the project's standard API requests.

## Running the Pipeline

After completing the installation and configuration steps, execute the pipeline from the `projects/weather-etl/` directory:

```bash
python run_weather_V2.py
```

The script executes the three ETL stages sequentially:

1. **Extract:** Retrieves weather data from the Open-Meteo API and uploads the original JSON response to the MinIO `raw-data` bucket.
2. **Validate and Transform:** Retrieves the raw response from MinIO, validates the weather data, and creates a smaller structured JSON record.
3. **Load:** Uploads the validated JSON record to the MinIO `validated-data` bucket.

The pipeline uses Python logging to display execution progress and report errors.

If all three stages complete successfully, the script prints the generated weather object key:

```text
Weather ETL pipeline completed successfully: weather/{latitude}_{longitude}/{timestamp}.json
```

The same object key is used in both MinIO buckets to maintain traceability between the original and validated records.

If an extraction, validation, or storage operation fails, the pipeline raises an exception and stops execution.

## Testing

The project uses pytest to run automated tests and verify the functionality and reliability of the ETL pipeline.

### Run Tests Locally

Install the development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Execute the test suite from the Weather ETL project directory:

```bash
python -m pytest -v
```

The test suite covers:

- **Extraction:** API request behavior and error handling.
- **Object keys:** Validation of weather metadata and object key generation.
- **Validation:** Required data structure, temperature values, and invalid inputs.
- **Storage:** MinIO upload and retrieval behavior, including simulated failures.
- **Pipeline:** ETL workflow behavior and error handling.

### Continuous Integration

GitHub Actions automatically executes the pytest suite when code is pushed to the `main` branch or a pull request is opened against `main`.

This helps identify regressions and verify that changes pass the automated tests before being merged.

The automated test suite primarily uses mocks to simulate external services and verify application behavior without requiring live API requests or MinIO operations.

## Airflow Orchestration

Apache Airflow orchestrates the Weather ETL pipeline using a Directed Acyclic Graph (DAG).

The DAG, `weather_etl_pipeline_v2`, consists of three tasks that execute in sequence:

1. **Extract:** Retrieves weather data from the Open-Meteo API and stores the raw response in MinIO.
2. **Validate:** Retrieves the raw object using its object key, validates the weather data, and creates a structured record.
3. **Store:** Uploads the validated record to the MinIO `validated-data` bucket.

### Task Communication with XCom

Airflow XCom (cross-task communication) passes small amounts of data between tasks.

In this pipeline:

- The extraction task returns the raw MinIO object key.
- The validation task receives the object key through XCom and returns the validated weather record.
- The storage task receives the validated record and the original object key to store the final output.

The actual weather data remains in MinIO rather than being passed between tasks through XCom.

### DAG Configuration

The DAG includes the following execution settings:

- **Executor:** LocalExecutor.
- **Schedule:** Manual execution (`schedule=None`).
- **Catchup:** Disabled.
- **Maximum active runs:** 1.
- **Retries:** 1 retry with a 5-minute delay.
- **Task execution:** ExternalPythonOperator using a dedicated Python environment.

These settings provide controlled execution, task-level error handling, and isolation of the Weather ETL project's Python dependencies.

## Pipeline Execution Evidence

The following screenshots demonstrate the successful execution, storage, and automated testing of the Weather ETL pipeline.

### 1. Airflow Orchestration

The Airflow DAG successfully executes all three pipeline tasks: extraction, validation, and storage.

![Airflow successful DAG run](docs/images/01-airflow-successful-dag-run.png)

### 2. MinIO Data Storage

Raw weather API responses are preserved in the Bronze layer (`raw-data`).

![MinIO raw data bucket](docs/images/02-minio-raw-data.png)

Validated weather records are stored in the Silver layer (`validated-data`). The same object key is maintained across both buckets to preserve data lineage.

![MinIO validated data bucket](docs/images/03-minio-validated-data.png)

### 3. Automated Testing and Continuous Integration

GitHub Actions automatically runs the pytest suite when code is pushed to the main branch or a pull request targets main.

![GitHub Actions successful workflow](docs/images/04-github-actions-ci-success.png)

The test execution confirms that all 58 automated tests pass.

![GitHub Actions pytest results](docs/images/05-github-actions-ci-test-passed.png)


## Future Improvements

The following enhancements are planned to expand the pipeline's data processing and analytical capabilities:

- **Gold Data Layer:** Load individual validated weather observations into PostgreSQL to support analytical queries and reporting.
- **Analytical Dashboard:** Develop a dashboard connected to PostgreSQL to visualize historical weather observations, temperature trends, and daily average, minimum, and maximum temperatures.
- **Data Quality Enhancements:** Expand validation rules and introduce additional data quality checks.
- **Pipeline Monitoring:** Improve pipeline observability through execution metrics, logging, and failure notifications.

