from pathlib import Path

VAR = Path(__file__).resolve().parents[1] / "var"

wsgi_app = "mti_sites_kitbashkvm_com.wsgi"
bind = "127.0.0.1:18003"
# One process suits this 1 CPU / 1 GB server and SQLite, and lets the in-memory login limit work.
workers = 1
worker_class = "gthread"
threads = 6
timeout = 60
# deploy.sh sends HUP to this pid to load new code without dropping requests.
pidfile = str(VAR / "gunicorn.pid")
