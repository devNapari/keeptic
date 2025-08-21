from flask import Flask, render_template, request, jsonify, send_file, abort
from downloader import get_tiktok_metadata, validate_tiktok_url, test_video_url
from downloader_multi import download_video_multi
from io import BytesIO
import requests
import os
import re
import time

app = Flask(__name__, static_folder="../static", template_folder="../templates")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/preview", methods=["POST"])
def preview_video():
    try:
        data = request.get_json()
        url = data.get("url")
        
        if not url:
            return jsonify({"error": "URL is required"}), 400
            
        # Validate TikTok URL
        if not validate_tiktok_url(url):
            return jsonify({"error": "Invalid TikTok URL format"}), 400
        
        # Get video metadata
        info = get_tiktok_metadata(url)
        
        if not info.get("video_url"):
            return jsonify({"error": "Could not extract video URL"}), 400
        
        # Test if video URL is accessible
        video_url = info.get("video_url")
        if not video_url or not test_video_url(video_url):
            return jsonify({"error": "Video URL is not accessible"}), 400
            
        return jsonify({
            "success": True,
            "title": info.get("title", "TikTok Video"),
            "author": info.get("author", "Unknown"),
            "thumbnail": info.get("thumbnail"),
            "duration": info.get("duration"),
            "video_url": info.get("video_url"),
        })
    except Exception as e:
        print(f"Error in preview: {e}")
        return jsonify({"error": "Failed to preview video. Please check the URL and try again."}), 500

@app.route("/api/download")
def download_video():
    url = request.args.get("url")
    if not url:
        abort(400, "Missing 'url' parameter.")
    
    try:
        # Validate TikTok URL
        if not validate_tiktok_url(url):
            abort(400, "Invalid TikTok URL format.")
        
        # Get video metadata
        info = get_tiktok_metadata(url)
        video_url = info.get("video_url")
        
        if not video_url:
            abort(404, "Video URL not found.")

        # Test video URL accessibility
        if not test_video_url(video_url):
            print(f"Video URL not accessible: {video_url}")
            # Try to get a fresh URL
            try:
                info = get_tiktok_metadata(url)
                video_url = info.get("video_url")
                if not video_url or not test_video_url(video_url):
                    abort(400, "Video URL is not accessible.")
            except:
                abort(400, "Video URL is not accessible.")

        # Try multi-download approach first
        print("Trying multi-library download approach...")
        video_content = download_video_multi(video_url)
        
        if not video_content:
            # Fallback to original download method
            video_content = download_video_with_retry(video_url)
            
        if not video_content:
            # Try alternative download method
            video_content = download_video_alternative(video_url)
            
        if not video_content:
            abort(400, "Failed to download video content.")

        # Generate filename
        title = info.get("title", "tiktok-video")
        # Clean filename
        filename = re.sub(r'[^\w\s-]', '', title).strip()
        filename = re.sub(r'[-\s]+', '-', filename)
        if not filename:
            filename = "tiktok-video"
        filename = f"{filename}.mp4"

        return send_file(
            BytesIO(video_content),
            mimetype="video/mp4",
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        print(f"Error in download: {e}")
        return jsonify({"error": "Failed to download video. Please try again."}), 500

def download_video_with_retry(video_url: str, max_retries: int = 3) -> bytes | None:
    """
    Download video content with retry mechanism and better headers
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.tiktok.com/",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "video",
        "Sec-Fetch-Mode": "no-cors",
        "Sec-Fetch-Site": "cross-site",
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
    }
    
    for attempt in range(max_retries):
        try:
            print(f"Downloading video (attempt {attempt + 1}/{max_retries})")
            
            # First try HEAD request to check if URL is accessible
            head_response = requests.head(video_url, headers=headers, timeout=10, allow_redirects=True)
            if head_response.status_code != 200:
                print(f"HEAD request failed with status {head_response.status_code}")
                continue
            
            # Now download the video
            response = requests.get(
                video_url, 
                headers=headers, 
                stream=True, 
                timeout=60,
                allow_redirects=True
            )
            
            if response.status_code == 200:
                # Read content in chunks to handle large files
                content = b""
                total_size = 0
                
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        content += chunk
                        total_size += len(chunk)
                        
                        # Check if we're getting a reasonable amount of data
                        if total_size > 1000000:  # 1MB minimum
                            print(f"Successfully downloaded {total_size} bytes")
                            return content
                
                if len(content) > 0:
                    print(f"Successfully downloaded {len(content)} bytes")
                    return content
                else:
                    print("Downloaded content is empty")
            else:
                print(f"HTTP {response.status_code}: {response.text[:200]}")
                
        except requests.exceptions.Timeout:
            print(f"Timeout on attempt {attempt + 1}")
        except requests.exceptions.RequestException as e:
            print(f"Request error on attempt {attempt + 1}: {e}")
        except Exception as e:
            print(f"Unexpected error on attempt {attempt + 1}: {e}")
        
        # Wait before retry (exponential backoff)
        if attempt < max_retries - 1:
            wait_time = 2 ** attempt
            print(f"Waiting {wait_time} seconds before retry...")
            time.sleep(wait_time)
    
    return None

def download_video_alternative(video_url: str) -> bytes | None:
    """
    Alternative download method using different headers and approach
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://www.tiktok.com/",
            "Accept": "video/webm,video/ogg,video/*;q=0.9,application/ogg;q=0.7,audio/*;q=0.6,*/*;q=0.5",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Range": "bytes=0-",
        }
        
        response = requests.get(
            video_url, 
            headers=headers, 
            stream=True, 
            timeout=60,
            allow_redirects=True
        )
        
        if response.status_code in [200, 206]:  # 206 is partial content
            content = b""
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    content += chunk
            
            if len(content) > 100000:  # At least 100KB
                print(f"Alternative method downloaded {len(content)} bytes")
                return content
        
        return None
        
    except Exception as e:
        print(f"Alternative download failed: {e}")
        return None

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

