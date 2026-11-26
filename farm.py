import asyncio
import json
import websockets
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
import urllib.request
import time
import os

# Render will fill these text boxes automatically from your dashboard
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = os.getenv("SERVER_ID")
CHANNEL_ID = os.getenv("VOICE_ID")
PROXY_URL = os.getenv("PROXY_URL")
CODESPACE_URL = os.getenv("RENDER_URL")

class KeepAliveHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Farming Online!")
    def log_message(self, format, *args):
        return 

def run_web_server():
    server = HTTPServer(('0.0.0.0', 8080), KeepAliveHandler)
    server.serve_forever()

def self_ping_loop():
    print("[*] Internal Self-Ping Loop activated...")
    time.sleep(10)
    while True:
        try:
            if CODESPACE_URL:
                urllib.request.urlopen(CODESPACE_URL, timeout=10)
                print("[+] Self-ping successful: Active container status maintained.")
        except Exception as e:
            print(f"[-] Self-ping warning ({e}). Retrying next interval...")
        time.sleep(300)

async def farm_streaming_badge():
    gateway_url = "wss://gateway.discord.gg/?v=9&encoding=json"
    while True: 
        try:
            print("[*] Tunneling through proxy to Discord Gateway...")
            async with websockets.connect(gateway_url, proxy=PROXY_URL, max_size=None) as ws:
                hello = await ws.recv()
                heartbeat_interval = json.loads(hello)["d"]["heartbeat_interval"] / 1000

                identify_payload = {
                    "op": 2,
                    "d": {
                        "token": TOKEN,
                        "properties": {"$os": "windows", "$browser": "Discord Client", "$device": "discord-client"},
                        "presence": {"status": "online", "since": 0, "activities": [], "afk": False}
                    }
                }
                await ws.send(json.dumps(identify_payload))
                
                async def heartbeat():
                    try:
                        while True:
                            await asyncio.sleep(heartbeat_interval)
                            await ws.send(json.dumps({"op": 1, "d": None}))
                    except Exception:
                        pass 
                        
                asyncio.create_task(heartbeat())
                await asyncio.sleep(3)

                voice_state_payload = {
                    "op": 4, "d": {"guild_id": GUILD_ID, "channel_id": CHANNEL_ID, "self_mute": True, "self_deaf": True, "self_video": False}
                }
                await ws.send(json.dumps(voice_state_payload))
                await asyncio.sleep(2)

                stream_payload = {
                    "op": 18, "d": {"type": "guild", "guild_id": GUILD_ID, "channel_id": CHANNEL_ID, "preferred_region": "us-central"}
                }
                await ws.send(json.dumps(stream_payload))
                print("[!] Proxy farm successful. Telemetry bypass active.")

                async for message in ws:
                    pass
        except (websockets.exceptions.ConnectionClosed, Exception) as e:
            print(f"[-] Connection broken ({e}). Reconnecting in 5 seconds...")
            await asyncio.sleep(5)

if __name__ == "__main__":
    threading.Thread(target=run_web_server, daemon=True).start()
    threading.Thread(target=self_ping_loop, daemon=True).start()
    try:
        asyncio.run(farm_streaming_badge())
    except KeyboardInterrupt:
        print("\n[-] Farming stopped.")
