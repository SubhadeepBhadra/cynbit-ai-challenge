"""
Quickstart server runner for Cynbit MentorCore Web Application.
"""

import sys
import os

# Add local directory to python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from mentorcore.web_app import run_web_server

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run_web_server(port=port)
