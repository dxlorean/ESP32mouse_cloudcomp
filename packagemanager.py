import os
import time
import sys
CHUNKSIZE = 50
import re
import binascii
def send_with_retry(command):
    attempt = 0
    while True:
        response = os.system(command)
        
        if response == 0:
            return
        
        attempt += 1
        print(f"⚠️ Packet dropped (Attempt {attempt}). Retrying...")
        time.sleep(1) 

def packet_list(text : str):
    global CHUNKSIZE
    text = text.replace(" ", "_")
    text = text.encode('utf-8').hex()
    

    chunks = [text[i:i+CHUNKSIZE] for i in range(0, len(text), CHUNKSIZE)]
    os.system(f"host -t A -W 1 WARMUP.zarmotunnel.xyz")
    time.sleep(0.5)
    for chunk in chunks:
        fmt = f"host -t A -W 1 BLOCK-{chunk}.zarmotunnel.xyz"
        send_with_retry(fmt)
        time.sleep(1.1)
    os.system("host -t A -W 1 SEND-empty.zarmotunnel.xyz")



if __name__ == "__main__":
    if len(sys.argv) > 1:
        input_text = " ".join(sys.argv[1:])
        if (os.path.exists(sys.argv[1])):
            print("file!")
            f = open(sys.argv[1])
            input_text = f.read()
        

        
        packet_list(input_text)
    else:
        print("Usage: python3 sender.py 'Your text here'")