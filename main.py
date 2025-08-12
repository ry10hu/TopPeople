import time
import subprocess
import threading
from queue import Queue
from config import *
from discord import SyncWebhook, File
import os

webhook = SyncWebhook.from_url(webhook_url)
lock = threading.Lock()
task_queue = Queue()

try:
    with open('x.txt', 'r') as f:
        x = int(f.read())
except (FileNotFoundError, ValueError):
    x = 0

def get_stream_url():
    return subprocess.check_output(["yt-dlp", "-g", "-f", "best", "--cookies", "/home/ry10hu/TopPeople/cookies.txt", stream_url_str]).decode().strip()

def worker():
    while True:
        i = task_queue.get()
        if i is None:
            break
        try:
            stream_url = get_stream_url()
            img_path = f"{images_dir}/{str(i).zfill(7)}.jpg"
            timestamp = time.time()
            subprocess.run([
                "ffmpeg", "-y", "-ss", str(timestamp),
                "-i", stream_url,
                "-frames:v", "1",
                "-update", "1", img_path
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            webhook.send(file=File(img_path))
        except Exception as e:
            print(f"Error processing {i}: {e}")
        finally:
            task_queue.task_done()

worker_thread = threading.Thread(target=worker, daemon=True)
worker_thread.start()

def scheduler(interval):
    global x
    while True:
        with lock:
            x += 1
            current_x = x
            with open('x.txt', 'w') as f:
                f.write(str(current_x))
        print(f"Scheduled task {current_x}")  # debug log
        task_queue.put(current_x)
        time.sleep(interval)

scheduler(3.5)
