# Exoplanet Archivist API

## Overview

The Exoplanet Archivist API is a RESTful API designed to provide intelligent querying capabilities for exoplanet data. It leverages natural language processing and vector similarity search to enhance user interaction with NASA's exoplanet database.

## Features

- Natural language queries for exoplanet data
- Basic text search functionality
- Health check endpoints to monitor API status
- System statistics for performance monitoring
- CORS support for web applications

## Getting Started

### Prerequisites

- Python 3.12 or higher
- Required services:
  - ChromaDB (Vector Database) on port 8000
  - Redis (Cache) on port 6379
  - PostgreSQL (Metadata) on port 5432

### Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd exoplanet-archivist-api
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

### Running the API

To run the API locally without Docker, use the following command:

```
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Accessing the API

Once the API is running, you can access the following endpoints:

- **Root Endpoint**: `GET /`
- **Health Check**: `GET /health`
- **Natural Language Query**: `POST /api/query`
- **Basic Search**: `GET /api/search`

### API Documentation

For detailed API documentation, refer to `API_DOCUMENTATION.md`.

## Examples

Refer to the `examples/api_usage_example.py` file for example usage of the API endpoints.

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository.
2. Create a new branch for your feature or bug fix.
3. Make your changes and commit them.
4. Push your branch and create a pull request.

## License

This project is licensed under the MIT License. See the LICENSE file for details.