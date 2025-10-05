# Exoplanet Archivist API

The Exoplanet Archivist API is a RESTful API designed to provide intelligent querying capabilities for exoplanet data. It leverages natural language processing and vector similarity search to enhance the user experience when exploring exoplanet information.

## Features

- Natural language queries for exoplanet data
- Vector similarity search capabilities
- Health monitoring endpoints
- Comprehensive API documentation

## Installation

To set up the Exoplanet Archivist API locally, follow these steps:

1. **Clone the repository:**
   ```
   git clone https://github.com/yourusername/exoplanet-archivist-api.git
   cd exoplanet-archivist-api
   ```

2. **Set up a virtual environment (optional but recommended):**
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   Copy the `.env.example` to `.env` and fill in the required values:
   ```
   cp .env.example .env
   ```

5. **Run the application:**
   You can run the API using Docker or directly with Python.

   **Using Docker:**
   ```
   docker-compose up -d
   ```

   **Using Python:**
   ```
   python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
   ```

## Usage

Once the API is running, you can access the interactive documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Example Queries

You can make various queries to the API, such as:
- "Show me Earth-like planets within 50 light years"
- "What are the closest habitable planets?"

## Contributing

Contributions are welcome! Please follow the guidelines in the `CONTRIBUTING.md` file for submitting changes.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.