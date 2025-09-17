# Image Deblurrer

A modern web application for image deblurring using the Richardson-Lucy deconvolution algorithm. Built with Next.js frontend and FastAPI backend.

## Features

- **Advanced Deblurring**: Richardson-Lucy algorithm with configurable parameters
- **Multiple Blur Types**: Support for Gaussian, motion, and auto-detection blur types
- **Real-time Preview**: Side-by-side comparison of original and enhanced images
- **Modern UI**: Clean, responsive interface built with shadcn/ui
- **RESTful API**: FastAPI backend with comprehensive error handling

## Tech Stack

### Frontend
- **Next.js 15** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **shadcn/ui** - UI components
- **React Dropzone** - File uploads
- **Lucide React** - Icons

### Backend
- **FastAPI** - Python web framework
- **OpenCV** - Image processing
- **scikit-image** - Richardson-Lucy algorithm
- **Pydantic** - Data validation
- **Uvicorn** - ASGI server

## Quick Start

### Prerequisites
- Node.js 18+ 
- Python 3.8+
- pip

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the server:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   The API will be available at `http://localhost:8000`
   - API docs: `http://localhost:8000/docs`
   - Health check: `http://localhost:8000/health`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm run dev
   ```

   The app will be available at `http://localhost:3000`

## Usage

1. **Upload an Image**: Drag and drop or click to select a blurry image
2. **Configure Parameters**: 
   - Choose blur type (Auto, Gaussian, or Motion)
   - Adjust iterations (10-100)
   - Set specific parameters based on blur type
3. **Process**: Click "Process Image" to enhance your photo
4. **Compare**: View side-by-side comparison of original and enhanced images

## API Endpoints

### POST /deblur/upload
Upload and process an image with Richardson-Lucy deblurring.

**Parameters:**
- `file`: Image file (multipart/form-data)
- `blur_type`: "auto", "gaussian", or "motion"
- `iterations`: Number of iterations (10-100)
- `motion_length`: Motion blur length in pixels (5-50)
- `motion_angle`: Motion blur angle in degrees (0-180)
- `gaussian_sigma`: Gaussian blur sigma (0.5-3.0)

### GET /deblur/download/{file_id}
Download a processed image by its file ID.

### GET /deblur/status/{file_id}
Check the processing status of an image.

## Project Structure

```
ImageDeblurrer/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI entrypoint
│   │   ├── routers/
│   │   │   └── deblur.py          # API endpoints
│   │   ├── services/
│   │   │   ├── richardson_lucy.py # Deblurring algorithm
│   │   │   └── image_processor.py # Image I/O operations
│   │   ├── models/
│   │   │   └── schemas.py         # Pydantic models
│   │   ├── uploads/               # Temporary file storage
│   │   └── utils/
│   │       └── monitoring.py      # Logging utilities
│   ├── requirements.txt
│   └── README.md
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx         # Root layout
│   │   │   ├── page.tsx           # Main page
│   │   │   └── globals.css        # Global styles
│   │   ├── components/
│   │   │   ├── ui/                # shadcn/ui components
│   │   │   ├── image-upload.tsx
│   │   │   ├── parameter-controls.tsx
│   │   │   └── image-comparision.tsx
│   │   └── lib/
│   │       └── utils.ts           # Utility functions
│   ├── package.json
│   └── README.md
└── README.md
```

## Algorithm Details

The Richardson-Lucy algorithm is an iterative deconvolution method that estimates the original image from a blurred observation. It works by:

1. **Point Spread Function (PSF) Generation**: Creates a PSF based on the blur type
2. **Iterative Restoration**: Applies the Richardson-Lucy update rule
3. **Convergence**: Continues until the specified number of iterations

### Supported Blur Types

- **Auto**: Automatically detects and estimates blur characteristics
- **Gaussian**: Corrects Gaussian blur with configurable sigma parameter
- **Motion**: Corrects motion blur with configurable length and angle

## Development

### Adding New Features

1. **Backend**: Add new endpoints in `routers/deblur.py`
2. **Frontend**: Add new components in `src/components/`
3. **API Integration**: Update the main page to use new endpoints

### Testing

- **Backend**: Use the interactive API docs at `/docs`
- **Frontend**: The app includes real-time error handling and validation

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
1. Check the API documentation at `/docs`
2. Review the logs for error details
3. Open an issue on the repository
