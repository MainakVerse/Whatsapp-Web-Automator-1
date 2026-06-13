"""
Swayamkriya Bridge — Local Webhook Server
Receives commands and queues them for the Chrome Extension to pick up.
Run: python server.py
"""

from flask import Flask, request, jsonify
from datetime import datetime
import uuid

app = Flask(__name__)

# In-memory command queue (use SQLite for persistence if needed)
command_queue = []
command_history = []

# ─── Receive command from you (manual trigger or Claude.ai copy-paste) ────────
@app.route("/command", methods=["POST"])
def receive_command():
    data = request.json
    if not data or "instruction" not in data:
        return jsonify({"error": "Missing instruction"}), 400

    cmd = {
        "id": str(uuid.uuid4()),
        "instruction": data["instruction"],
        "target": data.get("target", "whatsapp"),   # whatsapp / browser / etc.
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }
    command_queue.append(cmd)
    print(f"[+] Command queued: {cmd['instruction']}")
    return jsonify({"queued": True, "command_id": cmd["id"]}), 200


# ─── Chrome Extension polls this to get pending commands ─────────────────────
@app.route("/poll", methods=["GET"])
def poll():
    pending = [c for c in command_queue if c["status"] == "pending"]
    if pending:
        cmd = pending[0]
        cmd["status"] = "dispatched"
        return jsonify(cmd), 200
    return jsonify({"status": "empty"}), 200


# ─── Chrome Extension reports back after execution ───────────────────────────
@app.route("/result", methods=["POST"])
def result():
    data = request.json
    cmd_id = data.get("command_id")
    for cmd in command_queue:
        if cmd["id"] == cmd_id:
            cmd["status"] = data.get("status", "done")
            cmd["result"] = data.get("result", "")
            cmd["completed_at"] = datetime.now().isoformat()
            command_history.append(cmd)
            command_queue.remove(cmd)
            print(f"[✓] Done: {cmd['instruction']} → {cmd['result']}")
            return jsonify({"acknowledged": True}), 200
    return jsonify({"error": "Command not found"}), 404


# ─── Check history ────────────────────────────────────────────────────────────
@app.route("/history", methods=["GET"])
def history():
    return jsonify(command_history), 200


if __name__ == "__main__":
    print("Swayamkriya Bridge running on http://localhost:5000")
    app.run(port=5000, debug=False)
