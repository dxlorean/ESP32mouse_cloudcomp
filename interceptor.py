import threading
import os
import http.server
import socketserver
import requests
import json

from dnslib.server import DNSServer, BaseResolver
from dnslib import RR, QTYPE, A


# --- CONFIGURATION ---
MY_IP = "46.101.252.194"  # <--- UPDATE THIS
GEMINI_KEY = "AIzaSyAm78Irg-tlrrvXBImSR4h65KpGqB69Z8Q" # <--- PASTE KEY HERE

# Folder setup
WEB_DIR = "/var/www/html"
CMD_FILE = "command.txt"
BUFFER = ""

def ask_gemini(prompt):

    """Sends the prompt to Google Gemini and returns the clean code."""
    print(f"🤖 Asking Gemini: {prompt}...")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={GEMINI_KEY}"
    headers = {'Content-Type': 'application/json'}
    data = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        result = response.json()
        # Extract text from JSON
        answer = result['candidates'][0]['content']['parts'][0]['text']
        # Clean up Markdown (```python ... ```) if present
        clean_answer = answer.replace("```python", "").replace("```", "").strip()
        return clean_answer
    except Exception as e:
        print(f"AI Error: {e}")
        return "Error calling AI."

class Interceptor(BaseResolver):
    def resolve(self, request, handler):
        qname = str(request.q.qname)
        try:

            data = qname.split('.')[0]
            prompt = data.replace("_", " ")
            print(f"SIGNAL RECEIVED: {prompt}")
            prompt_upper = prompt.upper()

            if prompt_upper.__contains__('__BLOCK:'):
                # save the block to the buffer
                prompt_upper = prompt_upper.replace("__BLOCK:","")
                BUFFER += prompt_upper.lower()
            elif prompt_upper.__contains__('__SEND:'):
            
                ai_response = ask_gemini(BUFFER)
              
                with open(os.path.join(WEB_DIR, CMD_FILE), "w") as f:
                    f.write(ai_response)
                print(">>>> Answer saved to file.")
                BUFFER = ""

        except Exception as e:
            print(f"Error: {e}")

        # Reply to DNS to close connection
        reply = request.reply()
        reply.add_answer(RR(qname, QTYPE.A, rdata=A(MY_IP)))
        return reply


def start_web_server():
    os.chdir(WEB_DIR)
    handler = http.server.SimpleHTTPRequestHandler
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", 80), handler) as httpd:
        httpd.serve_forever()

if __name__ == '__main__':
    # Initialize file
    if not os.path.exists(WEB_DIR): os.makedirs(WEB_DIR)

    web_thread = threading.Thread(target=start_web_server)
    web_thread.daemon = True
    web_thread.start()

    print("👻 AI INTERCEPTOR RUNNING...")
    resolver = Interceptor()
    server = DNSServer(resolver, port=53, address="0.0.0.0")
    server.start()