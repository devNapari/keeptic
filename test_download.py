#!/usr/bin/env python3
"""
Test script for KeepTik downloader functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.downloader import get_tiktok_metadata, validate_tiktok_url, test_video_url
import requests

def test_tiktok_url(url: str):
    """Test a TikTok URL and show detailed information"""
    print(f"🔍 Testing URL: {url}")
    print("=" * 50)
    
    # Validate URL
    if not validate_tiktok_url(url):
        print("❌ Invalid TikTok URL format")
        return False
    
    print("✅ URL format is valid")
    
    try:
        # Get metadata
        print("📡 Extracting video metadata...")
        info = get_tiktok_metadata(url)
        
        print(f"📹 Title: {info.get('title', 'Unknown')}")
        print(f"👤 Author: {info.get('author', 'Unknown')}")
        print(f"⏱️ Duration: {info.get('duration', 'Unknown')} seconds")
        
        video_url = info.get('video_url')
        if video_url:
            print(f"🔗 Video URL: {video_url}")
            
            # Test video URL accessibility
            print("🌐 Testing video URL accessibility...")
            if test_video_url(video_url):
                print("✅ Video URL is accessible")
                
                # Try to download a small portion
                print("⬇️ Testing download...")
                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Referer": "https://www.tiktok.com/",
                }
                
                response = requests.get(video_url, headers=headers, stream=True, timeout=10)
                if response.status_code == 200:
                    # Read first 1MB to test
                    content = b""
                    for chunk in response.iter_content(chunk_size=8192):
                        content += chunk
                        if len(content) >= 1024*1024:  # 1MB
                            break
                    
                    print(f"✅ Download test successful - {len(content)} bytes received")
                    return True
                else:
                    print(f"❌ Download test failed - HTTP {response.status_code}")
                    return False
            else:
                print("❌ Video URL is not accessible")
                return False
        else:
            print("❌ No video URL found")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 KeepTik Downloader Test Script")
    print("=" * 50)
    
    # Test URLs (you can add your own)
    test_urls = [
        "https://www.tiktok.com/@_havfy/video/7531688802000047416",
        # Add more test URLs here
    ]
    
    for url in test_urls:
        success = test_tiktok_url(url)
        print(f"\n{'✅ PASSED' if success else '❌ FAILED'}")
        print("=" * 50)
        print()

if __name__ == "__main__":
    main() 