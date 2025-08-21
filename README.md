# KeepTik Downloader

A modern, deployment-ready TikTok video downloader built with Flask, featuring automatic preview functionality and a beautiful user interface.

## Features

- **Auto Preview**: Automatically previews videos when you paste a TikTok URL
- **Fast Download**: Download videos in high quality with one click
- **No Watermark**: Downloads clean videos without TikTok watermarks
- **Modern UI**: Beautiful interface with pink and purple gradients
- **Responsive Design**: Works perfectly on desktop and mobile devices

## Screenshots

The app features a clean, modern interface with:
- Gradient title "KeepTik Downloader"
- URL input field with automatic preview
- Feature cards highlighting key capabilities
- Video preview with download functionality

## Installation

### Prerequisites

- Python 3.8 or higher
- yt-dlp (for video extraction)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd tiktokDownloader
```

2. Create a virtual environment:
```bash
python -m venv .venv
```

3. Activate the virtual environment:
```bash
# On Windows
.venv\Scripts\activate

# On macOS/Linux
source .venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Install yt-dlp (if not already installed):
```bash
pip install yt-dlp
```

## Usage

### Development

Run the Flask development server:
```bash
python app/main.py
```

The app will be available at `http://localhost:5000`

### Production

For production deployment, use Gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app.main:app
```

## How to Use

1. Open the KeepTik Downloader in your browser
2. Paste a TikTok video URL into the input field
3. The video will automatically preview after a short delay
4. Click the "Download Video" button to download the video
5. The video will be saved to your downloads folder

## API Endpoints

- `GET /` - Main application page
- `POST /api/preview` - Preview video metadata
- `GET /api/download` - Download video file

## Project Structure

```
tiktokDownloader/
├── app/
│   ├── main.py          # Flask application
│   └── downloader.py    # Video extraction logic
├── static/
│   └── style.css        # Modern CSS styles
├── templates/
│   └── index.html       # Main HTML template
├── requirements.txt      # Python dependencies
└── README.md           # This file
```

## Technologies Used

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript
- **Video Extraction**: yt-dlp
- **Styling**: Custom CSS with gradients and animations

## Features in Detail

### Auto Preview
- Automatically detects when a valid TikTok URL is pasted
- Shows loading spinner during preview generation
- Displays video player with controls

### Fast Download
- One-click download functionality
- Progress indication during download
- Automatic filename generation based on video title

### No Watermark
- Downloads original quality videos
- Removes TikTok watermarks automatically
- Preserves video quality

## Deployment

### Heroku
1. Create a `Procfile`:
```
web: gunicorn app.main:app
```

2. Deploy to Heroku:
```bash
heroku create your-app-name
git push heroku main
```

### Docker
1. Create a `Dockerfile`:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app.main:app"]
```

2. Build and run:
```bash
docker build -t keeptik .
docker run -p 5000:5000 keeptik
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.

## Disclaimer

This tool is for educational purposes only. Please respect TikTok's terms of service and only download videos you have permission to download. 
