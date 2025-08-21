#!/usr/bin/env python3
"""
Advanced TikTok Downloader with Multiple Libraries
"""

import subprocess
import json
import re
import requests
import time
import os
from urllib.parse import urlparse
from typing import Dict, Optional, Tuple

def get_tiktok_metadata_ytdlp(url: str) -> Optional[Dict]:
    """Extract TikTok metadata using yt-dlp (original method)"""
    try:
        url = clean_tiktok_url(url)
        
        cmd = [
            "yt-dlp",
            "--skip-download",
            "--print-json",
            "--no-warnings",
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
        
        if video_url:
            return {
                "title": metadata.get("title", "TikTok Video"),
                "author": metadata.get("uploader", "Unknown"),
                "thumbnail": metadata.get("thumbnail"),
                "duration": metadata.get("duration"),
                "video_url": video_url,
                "method": "yt-dlp"
            }
    except Exception as e:
        print(f"yt-dlp failed: {e}")
    
    return None

def get_tiktok_metadata_requests(url: str) -> Optional[Dict]:
    """Extract TikTok metadata using requests and direct API calls"""
    try:
        url = clean_tiktok_url(url)
        
        # Extract video ID from URL
        video_id = extract_video_id(url)
        if not video_id:
            return None
        
        # TikTok API endpoint
        api_url = f"https://api16-normal-c-useast1a.tiktokv.com/aweme/v1/feed/?aweme_id={video_id}"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1"
        }
        
        response = requests.get(api_url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            if "aweme_list" in data and len(data["aweme_list"]) > 0:
                video_data = data["aweme_list"][0]
                
                # Extract video URL
                video_url = None
                if "video" in video_data and "play_addr" in video_data["video"]:
                    play_addr = video_data["video"]["play_addr"]
                    if "url_list" in play_addr and len(play_addr["url_list"]) > 0:
                        video_url = play_addr["url_list"][0]
                
                if video_url:
                    return {
                        "title": video_data.get("desc", "TikTok Video"),
                        "author": video_data.get("author", {}).get("nickname", "Unknown"),
                        "thumbnail": video_data.get("video", {}).get("cover", {}).get("url_list", [None])[0],
                        "duration": video_data.get("video", {}).get("duration"),
                        "video_url": video_url,
                        "method": "requests-api"
                    }
    except Exception as e:
        print(f"requests API failed: {e}")
    
    return None

def get_tiktok_metadata_selenium(url: str) -> Optional[Dict]:
    """Extract TikTok metadata using Selenium (browser automation)"""
    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.chrome.options import Options
        
        url = clean_tiktok_url(url)
        
        # Setup Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        driver = webdriver.Chrome(options=chrome_options)
        
        try:
            driver.get(url)
            
            # Wait for video element to load
            wait = WebDriverWait(driver, 10)
            video_element = wait.until(EC.presence_of_element_located((By.TAG_NAME, "video")))
            
            # Get video source
            video_url = video_element.get_attribute("src")
            
            if video_url:
                # Get page title
                title = driver.title.replace(" | TikTok", "")
                
                # Try to get author
                try:
                    author_element = driver.find_element(By.CSS_SELECTOR, "[data-e2e='browse-username']")
                    author = author_element.text
                except:
                    author = "Unknown"
                
                return {
                    "title": title,
                    "author": author,
                    "thumbnail": None,
                    "duration": None,
                    "video_url": video_url,
                    "method": "selenium"
                }
        finally:
            driver.quit()
            
    except Exception as e:
        print(f"Selenium failed: {e}")
    
    return None

def get_tiktok_metadata_playwright(url: str) -> Optional[Dict]:
    """Extract TikTok metadata using Playwright (modern browser automation)"""
    try:
        from playwright.sync_api import sync_playwright
        
        url = clean_tiktok_url(url)
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # Set user agent
            page.set_extra_http_headers({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            
            # Navigate to TikTok
            page.goto(url, wait_until="networkidle")
            
            # Wait for video to load
            page.wait_for_selector("video", timeout=10000)
            
            # Get video source
            video_element = page.query_selector("video")
            video_url = video_element.get_attribute("src") if video_element else None
            
            if video_url:
                # Get page title
                title = page.title().replace(" | TikTok", "")
                
                # Try to get author
                try:
                    author_element = page.query_selector("[data-e2e='browse-username']")
                    author = author_element.text_content() if author_element else "Unknown"
                except:
                    author = "Unknown"
                
                browser.close()
                
                return {
                    "title": title,
                    "author": author,
                    "thumbnail": None,
                    "duration": None,
                    "video_url": video_url,
                    "method": "playwright"
                }
            
            browser.close()
            
    except Exception as e:
        print(f"Playwright failed: {e}")
    
    return None

def get_tiktok_metadata_httpx(url: str) -> Optional[Dict]:
    """Extract TikTok metadata using httpx (async HTTP client)"""
    try:
        import httpx
        
        url = clean_tiktok_url(url)
        
        # Extract video ID
        video_id = extract_video_id(url)
        if not video_id:
            return None
        
        # TikTok mobile API
        api_url = f"https://api16-normal-c-useast1a.tiktokv.com/aweme/v1/feed/?aweme_id={video_id}"
        
        headers = {
            "User-Agent": "com.zhiliaoapp.musically/2022600030 (Linux; U; Android 7.1.2; es_ES; SM-G988N; Build/NRD90M;tt-ok/3.12.13.1)",
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive"
        }
        
        with httpx.Client(timeout=15.0) as client:
            response = client.get(api_url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                
                if "aweme_list" in data and len(data["aweme_list"]) > 0:
                    video_data = data["aweme_list"][0]
                    
                    # Extract video URL
                    video_url = None
                    if "video" in video_data and "play_addr" in video_data["video"]:
                        play_addr = video_data["video"]["play_addr"]
                        if "url_list" in play_addr and len(play_addr["url_list"]) > 0:
                            video_url = play_addr["url_list"][0]
                    
                    if video_url:
                        return {
                            "title": video_data.get("desc", "TikTok Video"),
                            "author": video_data.get("author", {}).get("nickname", "Unknown"),
                            "thumbnail": video_data.get("video", {}).get("cover", {}).get("url_list", [None])[0],
                            "duration": video_data.get("video", {}).get("duration"),
                            "video_url": video_url,
                            "method": "httpx"
                        }
                        
    except Exception as e:
        print(f"httpx failed: {e}")
    
    return None

def get_tiktok_metadata_advanced(url: str) -> Optional[Dict]:
    """Try multiple methods to extract TikTok metadata"""
    methods = [
        ("yt-dlp", get_tiktok_metadata_ytdlp),
        ("requests-api", get_tiktok_metadata_requests),
        ("httpx", get_tiktok_metadata_httpx),
        ("selenium", get_tiktok_metadata_selenium),
        ("playwright", get_tiktok_metadata_playwright)
    ]
    
    for method_name, method_func in methods:
        try:
            print(f"Trying {method_name}...")
            result = method_func(url)
            if result:
                print(f"✅ {method_name} succeeded!")
                return result
            else:
                print(f"❌ {method_name} failed")
        except Exception as e:
            print(f"❌ {method_name} error: {e}")
            continue
    
    print("❌ All methods failed")
    return None

def download_video_requests(video_url: str) -> Optional[bytes]:
    """Download video using requests with improved headers"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept": "video/webm,video/ogg,video/*;q=0.9,application/ogg;q=0.7,audio/*;q=0.6,*/*;q=0.5",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Range": "bytes=0-"
        }
        
        response = requests.get(video_url, headers=headers, stream=True, timeout=30)
        response.raise_for_status()
        
        content = b""
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                content += chunk
        
        return content
        
    except Exception as e:
        print(f"requests download failed: {e}")
        return None

def download_video_httpx(video_url: str) -> Optional[bytes]:
    """Download video using httpx"""
    try:
        import httpx
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "video/webm,video/ogg,video/*;q=0.9,*/*;q=0.5",
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive"
        }
        
        with httpx.Client(timeout=30.0) as client:
            response = client.get(video_url, headers=headers)
            response.raise_for_status()
            return response.content
            
    except Exception as e:
        print(f"httpx download failed: {e}")
        return None

def download_video_urllib(video_url: str) -> Optional[bytes]:
    """Download video using urllib"""
    try:
        import urllib.request
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "video/webm,video/ogg,video/*;q=0.9,*/*;q=0.5"
        }
        
        req = urllib.request.Request(video_url, headers=headers)
        
        with urllib.request.urlopen(req, timeout=30) as response:
            return response.read()
            
    except Exception as e:
        print(f"urllib download failed: {e}")
        return None

def download_video_advanced(video_url: str) -> Optional[bytes]:
    """Try multiple download methods"""
    methods = [
        ("requests", download_video_requests),
        ("httpx", download_video_httpx),
        ("urllib", download_video_urllib)
    ]
    
    for method_name, method_func in methods:
        try:
            print(f"Trying download with {method_name}...")
            result = method_func(video_url)
            if result:
                print(f"✅ {method_name} download succeeded!")
                return result
            else:
                print(f"❌ {method_name} download failed")
        except Exception as e:
            print(f"❌ {method_name} download error: {e}")
            continue
    
    print("❌ All download methods failed")
    return None

def clean_tiktok_url(url: str) -> str:
    """Clean TikTok URL by removing query parameters"""
    if "?" in url:
        url = url.split("?")[0]
    return url.strip()

def extract_video_id(url: str) -> Optional[str]:
    """Extract video ID from TikTok URL"""
    patterns = [
        r"/video/(\d+)",
        r"/@[\w.-]+/video/(\d+)",
        r"video/(\d+)"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    
    return None

def extract_best_video_url(metadata: Dict) -> Optional[str]:
    """Extract the best video URL from metadata"""
    try:
        if "formats" in metadata:
            # Sort formats by quality (height)
            formats = sorted(metadata["formats"], key=lambda x: x.get("height", 0), reverse=True)
            
            for format_info in formats:
                if "url" in format_info:
                    return format_info["url"]
        
        # Fallback to direct URL
        if "url" in metadata:
            return metadata["url"]
        
        return None
    except Exception as e:
        print(f"Error extracting video URL: {e}")
        return None

def validate_tiktok_url(url: str) -> bool:
    """Validate TikTok URL format"""
    patterns = [
        r"https?://(?:www\.)?tiktok\.com/@[\w.-]+/video/\d+",
        r"https?://(?:www\.)?tiktok\.com/video/\d+",
        r"https?://vm\.tiktok\.com/[\w]+",
        r"https?://vt\.tiktok\.com/[\w]+"
    ]
    
    return any(re.match(pattern, url) for pattern in patterns)

def test_video_url(url: str) -> bool:
    """Test if video URL is accessible"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "video/webm,video/ogg,video/*;q=0.9,*/*;q=0.5"
        }
        
        response = requests.head(url, headers=headers, timeout=10)
        return response.status_code == 200
    except:
        return False 