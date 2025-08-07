# OCR Prototype

A Docker-based OCR (Optical Character Recognition) prototype application that provides both a FastAPI backend and Streamlit frontend for document text extraction.

## Features

- **Multi-engine OCR Support**: Supports PaddleOCR and EasyOCR engines
- **File Format Support**: Handles PNG, JPG, JPEG, and PDF files
- **Web Interface**: User-friendly Streamlit frontend
- **RESTful API**: FastAPI backend with comprehensive endpoints
- **Real-time Processing**: Asynchronous OCR processing with status tracking
- **Text Comparison**: Built-in text difference comparison tool
- **Search Functionality**: Search through processed OCR results

## Prerequisites

- Docker
- Docker Compose

## Quick Start

### 1. Clone the Repository

```bash
git clone git@github.com:rocky-d/ocr-prototype.git
cd ocr-prototype
```

### 2. Build and Start the Application

```bash
# Build the Docker image and start the services
docker-compose up --build
```

### 3. Access the Application

Once the containers are running, you can access the application through:

- **Frontend (Streamlit UI)**: http://localhost:8501
- **Backend API Documentation**: http://localhost:8000/docs
- **Backend API**: http://localhost:8000

## Usage

### Web Interface

1. Open http://localhost:8501 in your browser
2. Navigate to the "OCR" page
3. Upload a document (PNG, JPG, JPEG, or PDF)
4. Select an OCR engine (PaddleOCR or EasyOCR)
5. Click "Confirm" to start processing
6. Use the "Check" page to monitor processing status and view results
7. Use the "Search" page to search through processed documents

### API Endpoints

- `POST /ocr` - Submit a document for OCR processing
- `GET /check/{ocr_id}` - Check the status and results of an OCR task
- `GET /search` - Search through processed OCR results

## Docker Commands

### Build the Image

```bash
docker-compose build
```

### Start Services

```bash
docker-compose up
```

### Start Services in Background

```bash
docker-compose up -d
```

### Stop Services

```bash
docker-compose down
```

### View Logs

```bash
docker-compose logs -f
```

### Rebuild and Restart

```bash
docker-compose down
docker-compose up --build
```

## Project Structure

```
ocr-prototype/
├── backend/
│   ├── backend.py      # FastAPI backend application
│   └── engines.py      # OCR engine implementations
├── frontend/
│   └── frontend.py     # Streamlit frontend application
├── docker-compose.yml  # Docker Compose configuration
├── Dockerfile         # Docker image definition
└── requirements.txt   # Python dependencies
```

## Configuration

The application uses the following default ports:
- **Backend API**: 8000
- **Frontend UI**: 8501

You can modify these ports in the `docker-compose.yml` file if needed.

## Health Check

The application includes a health check that verifies the backend API is accessible at `http://localhost:8000/docs`.

## Troubleshooting

### Port Already in Use

If ports 8000 or 8501 are already in use, modify the port mappings in `docker-compose.yml`:

```yaml
ports:
  - "8001:8000"  # Map host port 8001 to container port 8000
  - "8502:8501"  # Map host port 8502 to container port 8501
```

### Container Issues

If you encounter issues with the containers:

1. Check container logs: `docker-compose logs`
2. Restart the services: `docker-compose restart`
3. Rebuild the image: `docker-compose up --build`

### Memory Issues

The application uses PyTorch and may require significant memory. Ensure your Docker environment has sufficient resources allocated.

## Development

For development purposes, you can run the application locally without Docker:

1. Install Python dependencies: `pip install -r requirements.txt`
2. Start the backend: `python -m uvicorn backend.backend:app --host 0.0.0.0 --port 8000`
3. Start the frontend: `streamlit run frontend/frontend.py --server.port 8501`

## License

This project is licensed under the MIT License.

**Author**: Rocky Haotian Du  
**GitHub**: [rocky-d](https://github.com/rocky-d)

Copyright (c) 2024 Rocky Haotian Du

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
