#!/usr/bin/env python3
"""
AI Employee Web Dashboard Server
Provides real-time dashboard data via REST API
"""

import os
import json
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
import re

BASE_DIR = "D:/AI_Employee"

class DashboardHandler(SimpleHTTPRequestHandler):
    
    def do_GET(self):
        parsed = urlparse(self.path)
        
        if parsed.path == '/api/dashboard':
            self.send_json_response(self.get_dashboard_data())
        elif parsed.path == '/api/services':
            self.send_json_response(self.get_service_status())
        elif parsed.path == '/':
            self.path = '/dashboard/index.html'
            return SimpleHTTPRequestHandler.do_GET(self)
        else:
            return SimpleHTTPRequestHandler.do_GET(self)
    
    def send_json_response(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())
    
    def get_dashboard_data(self):
        return {
            'services': self.get_service_status(),
            'metrics': self.get_metrics(),
            'folders': self.get_folder_status(),
            'recent': self.get_recent_activity(),
            'pending': self.get_pending_items(),
            'logs': self.get_logs(),
            'alerts': self.get_alerts()
        }

    def get_alerts(self):
        """Surface watcher alert flags (written after N consecutive failures)"""
        alerts = []
        logs_dir = os.path.join(BASE_DIR, 'logs')
        if not os.path.isdir(logs_dir):
            return alerts
        for filename in os.listdir(logs_dir):
            if filename.endswith('_alert.flag'):
                path = os.path.join(logs_dir, filename)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        detail = f.read().strip()
                except OSError:
                    detail = ''
                alerts.append({
                    'source': filename.replace('_alert.flag', ''),
                    'detail': detail
                })
        return alerts
    
    def get_service_status(self):
        """Check which Python processes are running"""
        try:
            gmail_running = self.is_process_running('gmail_watcher.py')
            whatsapp_running = self.is_process_running('whatsapp_watcher.py')

            return [
                {'name': 'Gmail Watcher', 'icon': 'envelope', 'status': 'running' if gmail_running else 'stopped'},
                {'name': 'WhatsApp Watcher', 'icon': 'whatsapp', 'status': 'running' if whatsapp_running else 'stopped'},
                {'name': 'LinkedIn Poster', 'icon': 'linkedin', 'status': 'available'},
                {'name': 'Odoo Integration', 'icon': 'database', 'status': 'available'}
            ]
        except:
            return [
                {'name': 'Gmail Watcher', 'icon': 'envelope', 'status': 'unknown'},
                {'name': 'WhatsApp Watcher', 'icon': 'whatsapp', 'status': 'unknown'},
                {'name': 'LinkedIn Poster', 'icon': 'linkedin', 'status': 'available'},
                {'name': 'Odoo Integration', 'icon': 'database', 'status': 'available'}
            ]

    def is_process_running(self, script_name):
        """Check if a watcher script is actually running right now.

        Previously this checked whether the log file had ever written a
        line, which stayed 'running' forever even after the watcher
        crashed. This checks the live process list instead.
        """
        try:
            import psutil
            for proc in psutil.process_iter(['cmdline']):
                cmdline = proc.info.get('cmdline') or []
                if any(script_name in str(arg) for arg in cmdline):
                    return True
            return False
        except ImportError:
            return False
        except Exception:
            return False
    
    def get_metrics(self):
        """Get key metrics from folders"""
        return {
            'needs_action': self.count_files('Needs_Action'),
            'done': self.count_files('Done'),
            'pending_approval': self.count_files('Pending_Approval'),
            'invoices': self.count_files('Done', pattern='INVOICE')
        }
    
    def get_folder_status(self):
        """Get file counts for each folder"""
        folders = [
            'Needs_Action',
            'Pending_Approval', 
            'Approved',
            'Rejected',
            'Done',
            'Briefings'
        ]
        
        return [
            {'name': folder, 'count': self.count_files(folder)}
            for folder in folders
        ]
    
    def count_files(self, folder, pattern=None):
        """Count files in a folder"""
        path = os.path.join(BASE_DIR, folder)
        if not os.path.exists(path):
            return 0
        
        try:
            files = os.listdir(path)
            if pattern:
                files = [f for f in files if pattern in f]
            return len([f for f in files if f.endswith('.md')])
        except:
            return 0
    
    def get_recent_activity(self):
        """Get recent files from Needs_Action"""
        path = os.path.join(BASE_DIR, 'Needs_Action')
        if not os.path.exists(path):
            return []
        
        try:
            files = sorted(
                [f for f in os.listdir(path) if f.endswith('.md')],
                key=lambda x: os.path.getmtime(os.path.join(path, x)),
                reverse=True
            )[:5]
            
            return [
                {
                    'name': f.replace('.md', '').replace('_', ' '),
                    'type': 'email' if 'EMAIL' in f else 'whatsapp',
                    'time': self.get_file_time(path, f)
                }
                for f in files
            ]
        except:
            return []
    
    def get_file_time(self, path, filename):
        """Get formatted file modification time"""
        try:
            mtime = os.path.getmtime(os.path.join(path, filename))
            return datetime.fromtimestamp(mtime).strftime('%H:%M')
        except:
            return ''
    
    def get_pending_items(self):
        """Get items that need attention"""
        pending = []
        
        needs_action_count = self.count_files('Needs_Action')
        if needs_action_count > 0:
            priority = 'high' if needs_action_count > 100 else 'medium' if needs_action_count > 10 else 'low'
            pending.append({
                'name': 'Needs_Action',
                'count': needs_action_count,
                'priority': priority
            })
        
        pending_approval_count = self.count_files('Pending_Approval')
        if pending_approval_count > 0:
            pending.append({
                'name': 'Pending_Approval',
                'count': pending_approval_count,
                'priority': 'high'
            })
        
        return pending
    
    def get_logs(self):
        """Get recent log entries"""
        return {
            'gmail': self.parse_log_file('gmail_log.txt'),
            'whatsapp': self.parse_log_file('whatsapp_log.txt')
        }
    
    def parse_log_file(self, filename):
        """Parse log file and return recent entries"""
        path = os.path.join(BASE_DIR, 'logs', filename)
        if not os.path.exists(path):
            return []
        
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()[-15:]  # Last 15 entries
                
            entries = []
            for line in lines:
                if not line.strip():
                    continue
                
                # Parse log level
                level = 'info'
                if 'ERROR' in line.upper():
                    level = 'error'
                elif 'WARNING' in line.upper():
                    level = 'warning'
                elif 'SUCCESS' in line.upper() or 'Successfully' in line:
                    level = 'success'
                
                # Extract time if present
                time_match = re.search(r'(\d{2}:\d{2}:\d{2})', line)
                time_str = time_match.group(1) if time_match else ''
                
                entries.append({
                    'time': time_str,
                    'message': line.strip()[:100],  # Truncate long lines
                    'level': level
                })
            
            return entries
        except:
            return []


def run_server(port=8080):
    server = HTTPServer(('localhost', port), DashboardHandler)
    print(f"\n{'='*50}")
    print(f"🚀 AI Employee Dashboard Server")
    print(f"{'='*50}")
    print(f"📊 Dashboard URL: http://localhost:{port}")
    print(f"📁 Base Directory: {BASE_DIR}")
    print(f"{'='*50}")
    print(f"Press Ctrl+C to stop the server\n")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Server stopped.")
        server.shutdown()


if __name__ == '__main__':
    run_server()
