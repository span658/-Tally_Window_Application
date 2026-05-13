import time
import subprocess
import sys
import os
from datetime import datetime


REFRESH_INTERVAL_SECONDS = 30

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
XML_GENERATOR_FILE = os.path.join(BASE_DIR, "xml_generator.py")


def clean_text(text):
    if text is None:
        return ""

    return text.encode("ascii", errors="ignore").decode("ascii")


def run_sync():
    print("\n" + "=" * 60)
    print("Auto Sync Running:", datetime.now().strftime("%d-%b-%Y %H:%M:%S"))
    print("=" * 60)

    try:
        result = subprocess.run(
            [sys.executable, XML_GENERATOR_FILE],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        if result.stdout:
            print(clean_text(result.stdout))

        if result.stderr:
            print("ERROR:")
            print(clean_text(result.stderr))

    except Exception as e:
        print("Auto Sync Failed")
        print("Error:", clean_text(str(e)))


if __name__ == "__main__":
    print("Receivable Bills Auto Sync Running...")
    print("Press CTRL + C to stop")

    while True:
        run_sync()
        print("Waiting", REFRESH_INTERVAL_SECONDS, "seconds...")
        time.sleep(REFRESH_INTERVAL_SECONDS)