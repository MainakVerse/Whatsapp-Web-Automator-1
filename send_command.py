"""
Swayamkriya CLI — Send commands to the local bridge server.
This is what YOU run after deciding on a command (from Claude.ai chat or your own head).

Usage:
  python send_command.py "Send a message to Maa that I am working on Swayamkriya"
  python send_command.py "Send a message to Alice saying I'll be 30 minutes late"
"""

import sys
import requests
import json

SERVER = "http://localhost:5000"

def send(instruction: str, target: str = "whatsapp"):
    try:
        res = requests.post(f"{SERVER}/command", json={
            "instruction": instruction,
            "target": target
        })
        data = res.json()
        if data.get("queued"):
            print(f"✅ Command queued successfully")
            print(f"   ID     : {data['command_id']}")
            print(f"   Task   : {instruction}")
            print(f"   Target : {target}")
        else:
            print(f"❌ Failed: {data}")
    except requests.ConnectionError:
        print("❌ Server not running. Start server.py first.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python send_command.py \"your instruction here\"")
        sys.exit(1)
    instruction = " ".join(sys.argv[1:])
    send(instruction)
