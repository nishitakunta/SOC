#!/usr/bin/env python
"""
AI-SOC Control Panel
Manage the SOC system: reset, stats, clear logs, etc.
"""

import os
import sys
import sqlite3
import shutil
from datetime import datetime

def reset_database():
    """Reset database back to 0 incidents"""
    try:
        db_path = "database/security.db"
        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Clear incidents
            cursor.execute("DELETE FROM incidents")
            
            # Clear blocked IPs
            cursor.execute("DELETE FROM blocked_ips")
            
            conn.commit()
            conn.close()
            
            print("✅ Database reset successfully")
            print("   - Cleared all incidents")
            print("   - Cleared all blocked IPs")
            return True
    except Exception as e:
        print(f"❌ Error resetting database: {str(e)}")
        return False

def clear_logs():
    """Clear all log files"""
    try:
        log_files = [
            "logs/nginx_access.log",
            "logs/soc_engine.log",
            "logs/log_streamer.log"
        ]
        
        for log_file in log_files:
            if os.path.exists(log_file):
                open(log_file, 'w').close()
                print(f"✅ Cleared {log_file}")
        
        return True
    except Exception as e:
        print(f"❌ Error clearing logs: {str(e)}")
        return False

def clear_datasets():
    """Clear all generated CSV files"""
    try:
        csv_files = [
            "datasets/parsed_logs.csv",
            "datasets/security_alerts.csv",
            "datasets/risk_scores.csv",
            "datasets/anomalies.csv",
            "datasets/final_risk_scores.csv"
        ]
        
        for csv_file in csv_files:
            if os.path.exists(csv_file):
                # Create empty file
                pd = __import__('pandas')
                pd.DataFrame().to_csv(csv_file, index=False)
                print(f"✅ Cleared {csv_file}")
        
        return True
    except Exception as e:
        print(f"❌ Error clearing datasets: {str(e)}")
        return False

def full_reset():
    """Full reset: database + logs + datasets"""
    print("\n" + "="*50)
    print("🔄 FULL SYSTEM RESET")
    print("="*50)
    
    print("\n1️⃣  Resetting database...")
    reset_database()
    
    print("\n2️⃣  Clearing logs...")
    clear_logs()
    
    print("\n3️⃣  Clearing datasets...")
    clear_datasets()
    
    print("\n✅ Full reset complete!")
    print("   Ready to start fresh with: presentation/start_soc.bat")
    print("="*50 + "\n")

def show_stats():
    """Display current system statistics"""
    try:
        db_path = "database/security.db"
        if not os.path.exists(db_path):
            print("❌ Database not found")
            return
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("\n" + "="*50)
        print("📊 AI-SOC SYSTEM STATISTICS")
        print("="*50)
        
        # Incidents stats
        cursor.execute("SELECT COUNT(*) FROM incidents")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM incidents WHERE priority='Critical'")
        critical = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM incidents WHERE priority='High'")
        high = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM incidents WHERE priority='Medium'")
        medium = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM incidents WHERE priority='Low'")
        low = cursor.fetchone()[0]
        
        # Blocked IPs
        cursor.execute("SELECT COUNT(*) FROM blocked_ips")
        blocked = cursor.fetchone()[0]
        
        print(f"\n📋 Total Incidents: {total}")
        print(f"   🔴 Critical: {critical}")
        print(f"   🟠 High: {high}")
        print(f"   🟡 Medium: {medium}")
        print(f"   🟢 Low: {low}")
        print(f"\n🚫 Blocked IPs: {blocked}")
        
        # Log file size
        if os.path.exists("logs/nginx_access.log"):
            size = os.path.getsize("logs/nginx_access.log") / 1024  # KB
            print(f"\n📄 Log File Size: {size:.2f} KB")
        
        conn.close()
        print("\n" + "="*50 + "\n")
        
    except Exception as e:
        print(f"❌ Error getting stats: {str(e)}")

def show_menu():
    """Display control panel menu"""
    print("\n" + "="*50)
    print("🎮 AI-SOC CONTROL PANEL")
    print("="*50)
    print("\nOptions:")
    print("  1️⃣  Reset Database (clear incidents & blocked IPs)")
    print("  2️⃣  Clear Log Files")
    print("  3️⃣  Clear Datasets (CSV files)")
    print("  4️⃣  Full Reset (all of the above)")
    print("  5️⃣  Show Statistics")
    print("  6️⃣  Exit")
    print("\n" + "="*50)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "reset":
            reset_database()
        elif command == "clear-logs":
            clear_logs()
        elif command == "clear-datasets":
            clear_datasets()
        elif command == "full-reset":
            full_reset()
        elif command == "stats":
            show_stats()
        else:
            print(f"Unknown command: {command}")
            print("\nUsage:")
            print("  python backend/control_panel.py reset")
            print("  python backend/control_panel.py clear-logs")
            print("  python backend/control_panel.py clear-datasets")
            print("  python backend/control_panel.py full-reset")
            print("  python backend/control_panel.py stats")
    else:
        # Interactive mode
        while True:
            show_menu()
            choice = input("Select option (1-6): ").strip()
            
            if choice == "1":
                reset_database()
            elif choice == "2":
                clear_logs()
            elif choice == "3":
                clear_datasets()
            elif choice == "4":
                full_reset()
            elif choice == "5":
                show_stats()
            elif choice == "6":
                print("\n👋 Goodbye!\n")
                break
            else:
                print("❌ Invalid option")
            
            input("\nPress Enter to continue...")
