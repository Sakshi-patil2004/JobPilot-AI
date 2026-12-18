
import json
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.email_notifier import send_job_alerts


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

ELIGIBLE_FILE = DATA_DIR / "matched_jobs.json"
REVIEW_FILE = DATA_DIR / "review_jobs.json"

SENT_FILE = DATA_DIR / "sent_jobs.json"


def load_json(file_path):

    if not file_path.exists():
        return []

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        print(f"Could not read {file_path.name}")
        return []


def save_sent_jobs(sent_jobs):

    DATA_DIR.mkdir(exist_ok=True)

    with open(SENT_FILE, "w", encoding="utf-8") as file:
        json.dump(sorted(sent_jobs), file, indent=4)


def run_job_alert():

    print("\n===== JOBPILOT AI ALERT SYSTEM =====")

    eligible_jobs = load_json(ELIGIBLE_FILE)
    review_jobs = load_json(REVIEW_FILE)

    sent_jobs = set(load_json(SENT_FILE))

    new_jobs = []

    # Add eligible and review jobs to one alert
    all_jobs = eligible_jobs + review_jobs

    for job in all_jobs:

        job_url = job.get("job_url", "").strip()

        if not job_url or job_url in sent_jobs:
            continue

        new_jobs.append(job)

    if not new_jobs:
        print("No new jobs to notify.")
        return

    print("New opportunities found:", len(new_jobs))

    # Send one combined email
    success = send_job_alerts(new_jobs)

    if success:

        for job in new_jobs:
            sent_jobs.add(job["job_url"].strip())

        save_sent_jobs(sent_jobs)

        print("Job alerts sent successfully!")
        print("Sent jobs saved to sent_jobs.json")

    else:
        print("Email failed. Jobs were not marked as sent.")


if __name__ == "__main__":
    run_job_alert()
