#!/usr/bin/env python
"""
Stop all AI-SOC services gracefully
Works on Windows, Linux, and Mac
"""

import os
import sys
import signal
import subprocess

def stop_services():
    """Stop all SOC services"""
    print("\n" + "="*50)
    print("🛑 Stopping AI-SOC Services")
    print("="*50 + "\n")
    
    if sys.platform == "win32":
        # Windows
        commands = [
            ('SOC Engine', 'taskkill /F /IM python.exe /FI "WINDOWTITLE eq *SOC Engine*"'),
            ('Log Streamer', 'taskkill /F /IM python.exe /FI "WINDOWTITLE eq *Log Streamer*"'),
            ('FastAPI', 'taskkill /F /IM python.exe /FI "WINDOWTITLE eq *API*"'),
            ('Dashboard', 'taskkill /F /IM python.exe /FI "WINDOWTITLE eq *Dashboard*"'),
        ]
        
        for name, cmd in commands:
            print(f"Stopping {name}...")
            os.system(cmd)
            print(f"  ✓ {name} stopped\n")
    else:
        # Linux/Mac
        print("Stopping all Python processes related to AI-SOC...")
        os.system("pkill -f 'python.*soc_engine'")
        os.system("pkill -f 'python.*log_streamer'")
        os.system("pkill -f 'python.*api'")
        os.system("pkill -f 'streamlit run'")
        print("✓ All services stopped\n")
    
    print("="*50)
    print("✅ All AI-SOC services stopped")
    print("="*50 + "\n")

if __name__ == "__main__":
    try:
        stop_services()
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)
