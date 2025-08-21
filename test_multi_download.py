#!/usr/bin/env python3
"""
Test Multi-Library TikTok Downloader
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.downloader_multi import (
    get_tiktok_metadata_multi,
    download_video_multi,
    validate_tiktok_url,
    test_video_url
)

def test_tiktok_download(url: str):
    """Test the multi-library download approach"""
    print("🧪 Testing Multi-Library TikTok Downloader")
    print("=" * 60)
    
    # Validate URL
    if not validate_tiktok_url(url):
        print(f"❌ Invalid TikTok URL: {url}")
        return False
    
    print(f"✅ Valid TikTok URL: {url}")
    
    # Get metadata using multiple methods
    print("\n📋 Extracting video metadata...")
    metadata = get_tiktok_metadata_multi(url)
    
    if not metadata:
        print("❌ Failed to extract metadata")
        return False
    
    print(f"✅ Metadata extracted using: {metadata['method']}")
    print(f"   Title: {metadata['title']}")
    print(f"   Author: {metadata['author']}")
    print(f"   Duration: {metadata['duration']} seconds")
    
    # Test video URL accessibility
    video_url = metadata['video_url']
    print(f"\n🔗 Testing video URL: {video_url[:100]}...")
    
    if test_video_url(video_url):
        print("✅ Video URL is accessible")
    else:
        print("❌ Video URL is not accessible")
        return False
    
    # Download video using multiple methods
    print("\n⬇️ Downloading video...")
    video_content = download_video_multi(video_url)
    
    if video_content:
        print(f"✅ Video downloaded successfully!")
        print(f"   Size: {len(video_content)} bytes")
        print(f"   Size: {len(video_content) / 1024 / 1024:.2f} MB")
        
        # Save video for testing
        filename = f"test_video_{metadata['title'][:20].replace(' ', '_')}.mp4"
        with open(filename, 'wb') as f:
            f.write(video_content)
        print(f"   Saved as: {filename}")
        
        return True
    else:
        print("❌ Failed to download video")
        return False

def main():
    """Main test function"""
    print("🎬 Multi-Library TikTok Downloader Test")
    print("=" * 60)
    
    # Test URLs (add your own TikTok URLs here)
    test_urls = [
        "https://www.tiktok.com/@tiktok/video/1234567890123456789",  # Example URL
        # Add more test URLs here
    ]
    
    if len(sys.argv) > 1:
        # Use URL from command line argument
        test_url = sys.argv[1]
        success = test_tiktok_download(test_url)
        print(f"\n{'✅ PASSED' if success else '❌ FAILED'}")
    else:
        # Test with example URLs
        for url in test_urls:
            if url != "https://www.tiktok.com/@tiktok/video/1234567890123456789":
                success = test_tiktok_download(url)
                print(f"\n{'✅ PASSED' if success else '❌ FAILED'}")
                print("=" * 60)
                print()
        
        print("💡 To test with your own URL:")
        print("   python test_multi_download.py 'YOUR_TIKTOK_URL'")

if __name__ == "__main__":
    main() 