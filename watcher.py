import time
import os
import sys
import logging
from dotenv import load_dotenv
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from overlay import process

# ------------------ PATH HANDLING ------------------
BASE_DIR = os.path.dirname(sys.executable if getattr(sys, 'frozen', False) else __file__)

load_dotenv(os.path.join(BASE_DIR, ".env"))

WATCH_FOLDER = os.getenv("WATCH_FOLDER")
OUTPUT_FOLDER = os.getenv("OUTPUT_FOLDER")
HEADER = os.path.join(BASE_DIR, os.getenv("HEADER"))
FOOTER = os.path.join(BASE_DIR, os.getenv("FOOTER"))

os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "logs"), exist_ok=True)

# ------------------ LOGGING ------------------
logging.basicConfig(
    filename=os.path.join(BASE_DIR, "logs/app.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ------------------ FILE COMPLETE CHECK ------------------
def wait_for_file(path, timeout=15):
    start = time.time()
    last_size = -1

    while time.time() - start < timeout:
        try:
            size = os.path.getsize(path)
            if size == last_size:
                return True
            last_size = size
            time.sleep(0.5)
        except:
            pass

    return False

# ------------------ HANDLER ------------------
class PDFHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.src_path.endswith(".pdf"):
            logging.info(f"New file detected: {event.src_path}")

            if wait_for_file(event.src_path):
                try:
                    process(
                        input_pdf=event.src_path,
                        output_folder=OUTPUT_FOLDER,
                        header=HEADER,
                        footer=FOOTER
                    )
                except Exception as e:
                    logging.error(f"Processing failed: {e}")

# ------------------ MAIN LOOP ------------------
def run():
    logging.info("PDF Auto Processor Started")

    observer = Observer()
    observer.schedule(PDFHandler(), WATCH_FOLDER, recursive=False)

    while True:
        try:
            observer.start()
            while True:
                time.sleep(1)
        except Exception as e:
            logging.error(f"Crash detected: {e}")
            time.sleep(5)

if __name__ == "__main__":
    run()