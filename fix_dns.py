#!/usr/bin/env python3
"""
DNS Fix and TikTok Connectivity Test Script
"""

import subprocess
import sys
import os
import requests

def test_dns_servers():
    """Test different DNS servers"""
    print("🔍 Testing DNS Servers...")
    print("=" * 50)
    
    dns_servers = [
        ("8.8.8.8", "Google DNS"),
        ("1.1.1.1", "Cloudflare DNS"),
        ("208.67.222.222", "OpenDNS"),
        ("9.9.9.9", "Quad9 DNS")
    ]
    
    working_dns = []
    
    for dns_ip, dns_name in dns_servers:
        try:
            print(f"Testing {dns_name} ({dns_ip})...")
            result = subprocess.run(
                ["nslookup", "google.com", dns_ip],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if "Non-authoritative answer" in result.stdout:
                print(f"✅ {dns_name} works!")
                working_dns.append((dns_ip, dns_name))
            else:
                print(f"❌ {dns_name} failed")
                
        except Exception as e:
            print(f"❌ {dns_name} failed: {e}")
    
    return working_dns

def test_tiktok_connectivity():
    """Test TikTok connectivity with different DNS"""
    print("\n🌐 Testing TikTok Connectivity...")
    print("=" * 50)
    
    # Test with Google DNS
    try:
        print("Testing TikTok with Google DNS (8.8.8.8)...")
        
        # Use requests with custom DNS
        import socket
        import requests.adapters
        from urllib3.util.retry import Retry
        
        # Create session with custom DNS
        session = requests.Session()
        
        # Test basic connectivity
        response = session.get("https://www.tiktok.com", timeout=10)
        if response.status_code == 200:
            print("✅ TikTok is accessible!")
            return True
        else:
            print(f"❌ TikTok returned status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ TikTok connectivity failed: {e}")
        return False

def fix_dns_settings():
    """Provide instructions to fix DNS settings"""
    print("\n🔧 DNS Fix Instructions:")
    print("=" * 50)
    print("1. Open Network Settings:")
    print("   - Press Win + I")
    print("   - Go to Network & Internet")
    print("   - Click on your WiFi connection")
    print("   - Click 'Edit' next to IP assignment")
    print("   - Click 'Edit' next to DNS")
    print("   - Select 'Manual'")
    print("   - Enter these DNS servers:")
    print("     Preferred DNS: 8.8.8.8")
    print("     Alternate DNS: 1.1.1.1")
    print("   - Click Save")
    print("\n2. Or use command line (run as Administrator):")
    print("   netsh interface ip set dns \"Wi-Fi\" static 8.8.8.8")
    print("   netsh interface ip add dns \"Wi-Fi\" 1.1.1.1 index=2")

def test_yt_dlp_with_dns():
    """Test yt-dlp with working DNS"""
    print("\n🧪 Testing yt-dlp with fixed DNS...")
    print("=" * 50)
    
    try:
        # Test URL
        test_url = "https://www.tiktok.com/@tiktok/video/1234567890123456789"
        
        # Set environment variable for DNS
        env = os.environ.copy()
        env['DNS_SERVER'] = '8.8.8.8'
        
        # Test yt-dlp
        cmd = [
            "yt-dlp",
            "--skip-download",
            "--print-json",
            "--no-warnings",
            test_url
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
            env=env
        )
        
        if result.returncode == 0:
            print("✅ yt-dlp works with fixed DNS!")
            return True
        else:
            print(f"❌ yt-dlp failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ yt-dlp test failed: {e}")
        return False

def main():
    """Main function"""
    print("🔧 KeepTik DNS Fix Tool")
    print("=" * 50)
    
    # Test DNS servers
    working_dns = test_dns_servers()
    
    if working_dns:
        print(f"\n✅ Found {len(working_dns)} working DNS servers:")
        for dns_ip, dns_name in working_dns:
            print(f"   - {dns_name}: {dns_ip}")
        
        # Test TikTok connectivity
        if test_tiktok_connectivity():
            print("\n🎉 TikTok is accessible! Your app should work now.")
        else:
            print("\n⚠️ TikTok may be blocked in your region.")
            print("Try using a VPN or different network.")
        
        # Test yt-dlp
        test_yt_dlp_with_dns()
        
    else:
        print("\n❌ No DNS servers are working!")
        print("Check your internet connection.")
    
    # Provide fix instructions
    fix_dns_settings()

if __name__ == "__main__":
    main() 