#!/usr/bin/env python3
"""
app.py - Lab with office-style login & normal dashboard (no command execution UI).
The vulnerable /run endpoint still exists for lab scenarios but is NOT linked from
the dashboard UI anymore. Dashboard shows user profile and a fake upload widget.
"""

import os
import sys
import time
import threading
import subprocess
from functools import wraps
from flask import (
    Flask, request, jsonify, render_template,
    redirect, url_for, session, flash
)

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_FOLDER = os.path.join(HERE, "templates")
STATIC_FOLDER = os.path.join(HERE, "static")

app = Flask(
    __name__,
    template_folder=TEMPLATE_FOLDER,
    static_folder=STATIC_FOLDER,
    static_url_path="/static"
)

app.secret_key = os.environ.get("FLASK_SECRET", "lab_secret_change_me")

# Simple hard-coded credentials for lab (username: admin, password: Password123)
VALID_USERS = {"admin": "Password123"}

# In-memory last-login store (for display)
USER_META = {}
USER_META_LOCK = threading.Lock()

def login_required(f):
    @wraps(f)
    def wrapped(*args, **kwargs):
        if session.get("user") is None:
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return wrapped

@app.route("/", methods=["GET"])
def index():
    if session.get("user"):
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/login", methods=["POST"])
def login():
    if request.is_json:
        data = request.get_json(silent=True) or {}
        username = data.get("username", "").strip()
        password = data.get("password", "").strip()
    else:
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

    if not username or not password:
        if request.is_json:
            return jsonify({"error": "username/password required"}), 400
        flash("Username and password are required", "error")
        return redirect(url_for("index"))

    expected = VALID_USERS.get(username)
    if expected and expected == password:
        session["user"] = username
        with USER_META_LOCK:
            USER_META[username] = {
                "display_name": username.capitalize(),
                "email": f"{username}@acme.corp",
                "last_login": time.time()
            }
        if request.is_json:
            return jsonify({"ok": True, "redirect": url_for("dashboard")})
        return redirect(url_for("dashboard"))
    else:
        if request.is_json:
            return jsonify({"ok": False, "error": "invalid credentials"}), 401
        flash("Invalid username or password", "error")
        return redirect(url_for("index"))

@app.route("/logout", methods=["GET"])
def logout():
    session.pop("user", None)
    return redirect(url_for("index"))

@app.route("/dashboard", methods=["GET"])
@login_required
def dashboard():
    user = session.get("user")
    with USER_META_LOCK:
        meta = USER_META.get(user, {})
    # Format last login for display (may be None)
    last_login = meta.get("last_login")
    if last_login:
        meta["last_login_str"] = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last_login))
    else:
        meta["last_login_str"] = "N/A"
    return render_template("dashboard.html", user=user, meta=meta)

@app.route("/upload", methods=["POST"])
@login_required
def upload():
    """
    Fake upload endpoint: accepts a file but does NOT save it.
    Returns simulated scan result and filename.
    """
    f = request.files.get("file")
    fname = getattr(f, "filename", None)
    # Simulate scanning delay
    time.sleep(1)
    # Create fake response
    resp = {
        "ok": True,
        "message": "File received and scanned (simulation). No file stored.",
        "filename": fname or "unknown"
    }
    return jsonify(resp), 200

# Note: Vulnerable /run endpoint still present for lab scenarios but intentionally
# not linked from the UI. Keep it if you want to test auth->RCE chains separately.
@app.route("/run", methods=["POST"])
@login_required
def run_cmd():
    if request.is_json:
        data = request.get_json(silent=True) or {}
        cmd = data.get("cmd")
    else:
        cmd = request.form.get("cmd")

    if not cmd:
        if request.is_json:
            return jsonify({"error": "no cmd provided"}), 400
        return redirect(url_for("dashboard"))

    try:
        result = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, timeout=10)
        output = result.decode("utf-8", errors="ignore")
    except subprocess.CalledProcessError as e:
        output = e.output.decode("utf-8", errors="ignore")
    except Exception as e:
        output = str(e)

    return jsonify({"output": output}), 200

@app.route("/flag", methods=["GET"])
@login_required
def get_flag():
    try:
        with open(os.path.join(HERE, "flag.txt"), "r") as f:
            flag = f.read().strip()
    except Exception:
        flag = "FLAG NOT FOUND"
    return jsonify({"flag": flag}), 200

def print_routes():
    print("Flask URL map:", file=sys.stderr)
    for rule in app.url_map.iter_rules():
        print(str(rule), file=sys.stderr)

if __name__ == "__main__":
    print_routes()
    app.run(host="0.0.0.0", port=5000)
