# Logic for downloading TikTok videos
import subprocess
import json
import re
import requests
from urllib.parse import urlparse
import time
import os

def get_tiktok_metadata(url: str) -> dict:
    """
    Extract TikTok video metadata using multiple methods
    """
    try:
        # Import the multi-library downloader
        from downloader_multi import get_tiktok_metadata_multi
        
        # Try the multi-library approach first
        result = get_tiktok_metadata_multi(url)
        if result:
            return result
        
        # Fallback to original yt-dlp method
        url = clean_tiktok_url(url)

        # Try multiple yt-dlp configurations for better compatibility
        configs = [
            # Standard configuration
            [
                "yt-dlp",
                "--skip-download",
                "--print-json",
                "--no-warnings",
                "--extractor-args", "tiktok:api_hostname=api16-normal-c-useast1a.tiktokv.com",
                url
            ],
            # Alternative configuration with different extractor args
            [
                "yt-dlp",
                "--skip-download",
                "--print-json",
                "--no-warnings",
                "--extractor-args", "tiktok:api_hostname=api19-normal-c-useast1a.tiktokv.com",
                url
            ],
            # Fallback with force generic extractor
            [
                "yt-dlp",
                "--skip-download",
                "--print-json",
                "--no-warnings",
                "--force-generic-extractor",
                url
            ]
        ]

        # Try with different DNS servers if default fails
        dns_servers = ["8.8.8.8", "1.1.1.1", "208.67.222.222"]

        for dns_server in dns_servers:
            print(f"Trying with DNS server: {dns_server}")

            for i, cmd in enumerate(configs):
                try:
                    print(f"Trying yt-dlp configuration {i + 1}/{len(configs)} with DNS {dns_server}")

                    # Set environment for DNS
                    env = os.environ.copy()
                    env['DNS_SERVER'] = dns_server

                    result = subprocess.run(
                        cmd,
                        capture_output=True,
                        text=True,
                        check=True,
                        timeout=45,
                        env=env
                    )

                    metadata = json.loads(result.stdout)

                    # Extract video URL from formats with better logic
                    video_url = extract_best_video_url(metadata)

                    if video_url and test_video_url(video_url):
                        print(f"Successfully extracted video URL with config {i + 1} and DNS {dns_server}")
                        return {
                            "title": metadata.get("title", "TikTok Video"),
                            "author": metadata.get("uploader", "Unknown"),
                            "thumbnail": metadata.get("thumbnail"),
                            "duration": metadata.get("duration"),
                            "video_url": video_url
                        }
                    else:
                        print(f"Config {i + 1} failed - no valid video URL")

                except subprocess.TimeoutExpired:
                    print(f"Config {i + 1} timed out")
                    continue
                except subprocess.CalledProcessError as e:
                    print(f"Config {i + 1} failed: {e.stderr}")
                    continue
                except json.JSONDecodeError:
                    print(f"Config {i + 1} returned invalid JSON")
                    continue

        # If all configs fail, try alternative method
        return try_alternative_extraction(url)

    except Exception as e:
        print(f"Unexpected error: {e}")
        raise RuntimeError("Failed to extract video information. Please check the URL.")

def clean_tiktok_url(url: str) -> str:
    """
    Clean and normalize TikTok URL
    """
    # Remove query parameters that might cause issues
    if '?' in url:
        url = url.split('?')[0]
    
    # Ensure proper format
    if not url.startswith('http'):
        url = 'https://' + url
    
    return url

def extract_best_video_url(metadata: dict) -> str | None:
    """
    Extract the best quality video URL from metadata
    """
    # Try to get direct URL first
    direct_url = metadata.get("url")
    if direct_url and is_valid_video_url(direct_url):
        return direct_url
    
    # Try formats
    if "formats" in metadata:
        formats = metadata["formats"]
        
        # Sort by quality (height) descending
        formats.sort(key=lambda x: x.get("height", 0), reverse=True)
        
        for format_info in formats:
            url = format_info.get("url")
            if url and is_valid_video_url(url):
                return url
    
    # Try to get from any available format
    for key, value in metadata.items():
        if isinstance(value, str) and is_valid_video_url(value):
            return value
    
    return None

def is_valid_video_url(url: str) -> bool:
    """
    Check if URL is a valid video URL
    """
    if not url:
        return False
    
    # Check if it's a video file
    video_extensions = ['.mp4', '.webm', '.avi', '.mov', '.mkv']
    if any(ext in url.lower() for ext in video_extensions):
        return True
    
    # Check if it's a CDN URL
    cdn_domains = ['cdn', 'video', 'media', 'content', 'aweme']
    if any(domain in url.lower() for domain in cdn_domains):
        return True
    
    return False

def try_alternative_extraction(url: str) -> dict:
    """
    Try alternative extraction method if yt-dlp fails
    """
    try:
        # Try with different yt-dlp options
        cmd = [
            "yt-dlp",
            "--skip-download",
            "--print-json",
            "--no-warnings",
            "--force-generic-extractor",
            "--extractor-args", "tiktok:api_hostname=api16-normal-c-useast1a.tiktokv.com",
            url
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True, 
            text=True, 
            check=True, 
            timeout=30
        )
        
        metadata = json.loads(result.stdout)
        video_url = extract_best_video_url(metadata)
        
        if not video_url:
            raise RuntimeError("Alternative extraction failed")
        
        return {
            "title": metadata.get("title", "TikTok Video"),
            "author": metadata.get("uploader", "Unknown"),
            "thumbnail": metadata.get("thumbnail"),
            "duration": metadata.get("duration"),
            "video_url": video_url
        }
        
    except Exception as e:
        print(f"Alternative extraction failed: {e}")
        raise RuntimeError("Failed to extract video information. Please check the URL.")

def validate_tiktok_url(url: str) -> bool:
    """
    Validate if the URL is a valid TikTok video URL
    """
    if not url:
        return False
    
    # More comprehensive TikTok URL pattern
    patterns = [
        r'https?://(?:www\.)?tiktok\.com/@[\w.-]+/video/\d+',
        r'https?://(?:www\.)?tiktok\.com/t/[\w]+',
        r'https?://vm\.tiktok\.com/[\w]+',
        r'https?://vt\.tiktok\.com/[\w]+'
    ]
    
    return any(re.match(pattern, url) for pattern in patterns)

def test_video_url(url: str) -> bool:
    """
    Test if a video URL is accessible with better headers
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://www.tiktok.com/",
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Sec-Fetch-Dest": "video",
            "Sec-Fetch-Mode": "no-cors",
            "Sec-Fetch-Site": "cross-site",
        }
        
        response = requests.head(url, headers=headers, timeout=10, allow_redirects=True)
        return response.status_code == 200
    except:
        return False
