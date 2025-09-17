# Image Deblurrer Backend

A FastAPI backend service for image deblurring using the Richardson-Lucy deconvolution algorithm. This service provides REST API endpoints for uploading blurry images, processing them with configurable parameters, and downloading the enhanced results.

## Features

- **Richardson-Lucy Algorithm**: Advanced deconvolution for image deblurring
- **Multiple Blur Types**: Support for Gaussian, motion, and auto-detection blur types
- **Configurable Parameters**: Adjustable iterations, PSF parameters, and blur characteristics
- **REST API**: Clean RESTful endpoints for easy integration
- **CORS Support**: Ready for frontend integration
- **Error Handling**: Comprehensive error handling and validation
- **Performance Monitoring**: Built-in logging and performance tracking
- **File Management**: Automatic cleanup and temporary file handling

## API Endpoints

### POST /deblur/upload
Upload and process an image with Richardson-Lucy deblurring.

**Parameters:**
- `file`: Image file (multipart/form-data)
- `blur_type`: Type of blur ("auto", "gaussian", "motion")
- `iterations`: Number of Richardson-Lucy iterations (10-100)
- `motion_length`: Length of motion blur in pixels (5-50)
- `motion_angle`: Angle of motion blur in degrees (0-180)
- `gaussian_sigma`: Sigma parameter for Gaussian blur (0.5-3.0)

**Response:**
```json
{
  "file_id": "unique-file-identifier",
  "message": "Image processed successfully",
  "processing_time": 2.45,
  "parameters_used": {
    "blur_type": "gaussian",
    "iterations": 30,
    "gaussian_sigma": 1.0
  }
}
```

### GET /deblur/download/{file_id}
Download a processed image by its file ID.

**Response:** Image file (JPEG/PNG/etc.)

### GET /deblur/status/{file_id}
Check the processing status of an image.

**Response:**
```json
{
  "file_id": "unique-file-identifier",
  "status": "completed",
  "available": true,
  "download_url": "/deblur/download/unique-file-identifier",
  "image_info": {
    "width": 1920,
    "height": 1080,
    "format": "JPEG",
    "size_bytes": 245760
  }
}
```

### DELETE /deblur/cleanup/{file_id}
Remove a processed image from storage.

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd ImageDeblurrer/backend
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Development Server

Run the development server with auto-reload:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Server

Run the production server:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Using Docker (Optional)

```bash
# Build the image
docker build -t image-deblurrer-backend .

# Run the container
docker run -p 8000:8000 image-deblurrer-backend
```

## API Documentation

Once the server is running, you can access:

- **Interactive API docs**: http://localhost:8000/docs
- **ReDoc documentation**: http://localhost:8000/redoc
- **OpenAPI schema**: http://localhost:8000/openapi.json

## Configuration

### Environment Variables

- `LOG_LEVEL`: Logging level (default: INFO)
- `UPLOADS_DIR`: Directory for temporary files (default: uploads)
- `MAX_FILE_SIZE`: Maximum file size in bytes (default: 10MB)

### CORS Settings

The API is configured to accept requests from:
- http://localhost:3000
- http://127.0.0.1:3000

To modify CORS settings, edit the `main.py` file.

## Supported Image Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- BMP (.bmp)
- GIF (.gif)
- WebP (.webp)
- TIFF (.tiff)

## Algorithm Details

### Richardson-Lucy Deconvolution

The Richardson-Lucy algorithm is an iterative deconvolution method that estimates the original image from a blurred observation. It works by:

1. **Point Spread Function (PSF) Generation**: Creates a PSF based on the blur type
2. **Iterative Restoration**: Applies the Richardson-Lucy update rule
3. **Convergence**: Continues until the specified number of iterations

### Blur Types

1. **Auto**: Automatically detects and estimates the blur characteristics
2. **Gaussian**: Corrects Gaussian blur with configurable sigma parameter
3. **Motion**: Corrects motion blur with configurable length and angle

## Performance Considerations

- **Memory Usage**: Large images require significant memory
- **Processing Time**: More iterations = better quality but longer processing
- **File Cleanup**: Processed files are stored temporarily and should be cleaned up
- **Concurrent Requests**: The service can handle multiple concurrent requests

## Error Handling

The API provides detailed error responses for common issues:

- **400 Bad Request**: Invalid parameters or file format
- **404 Not Found**: File not found
- **500 Internal Server Error**: Processing errors

## Logging

Logs are written to:
- Console output
- `logs/image_deblurrer.log` file

Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

## Development

### Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI application entrypoint
│   ├── routers/
│   │   └── deblur.py          # API endpoints
│   ├── services/
│   │   ├── richardson_lucy.py # Deblurring algorithm
│   │   └── image_processor.py # Image I/O operations
│   ├── models/
│   │   └── schemas.py         # Pydantic models
│   ├── uploads/               # Temporary file storage
│   └── utils/
│       └── monitoring.py      # Logging and monitoring
├── requirements.txt
└── README.md
```

### Adding New Features

1. **New Endpoints**: Add to `routers/deblur.py`
2. **New Algorithms**: Add to `services/` directory
3. **New Models**: Add to `models/schemas.py`
4. **New Utilities**: Add to `utils/` directory

## Testing

Run the test suite:

```bash
pytest tests/
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the API documentation at `/docs`
2. Review the logs for error details
3. Open an issue on the repository
