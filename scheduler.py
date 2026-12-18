
import sys
import subprocess
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

from apscheduler.schedulers.blocking import BlockingScheduler


BASE_DIR = Path(__file__).resolve().parent
IST = ZoneInfo("Asia/Kolkata")


def run_script(script_path):

    subprocess.run(
        [sys.executable, str(BASE_DIR / script_path)],
        cwd=str(BASE_DIR),
        check=True
    )


def run_jobpilot():

    current_time = datetime.now(IST)

    print("\n================================")
    print("       JOBPILOT AI STARTED")
    print("================================")

    print("Date:", current_time.strftime("%d-%m-%Y"))
    print("Time:", current_time.strftime("%I:%M:%S %p"))

    try:

        print("\nSTEP 1: COLLECTING JOBS")
        run_script("modules/job_collector.py")

        print("\nSTEP 2: FILTERING JOBS")
        run_script("modules/job_search.py")

        print("\nSTEP 3: SENDING EMAIL ALERTS")
        run_script("modules/job_alert.py")

        print("\nJOBPILOT AI CYCLE COMPLETED")

    except subprocess.CalledProcessError as error:

        print("\nJOBPILOT AI TASK FAILED")
        print("Failed command:", error.cmd)

    except Exception as error:

        print("\nUnexpected error:", error)

    print("================================")


scheduler = BlockingScheduler(
    timezone=IST,
    job_defaults={
        "max_instances": 1,
        "coalesce": True,
        "misfire_grace_time": 300
    }
)


# Morning check: 9 AM
scheduler.add_job(
    run_jobpilot,
    trigger="cron",
    hour=9,
    minute=0,
    id="morning_job_check",
    replace_existing=True
)


# Night check: 9 PM
scheduler.add_job(
    run_jobpilot,
    trigger="cron",
    hour=21,
    minute=0,
    id="night_job_check",
    replace_existing=True
)


if __name__ == "__main__":

    if "--run-now" in sys.argv:

        print("Running one test cycle...")
        run_jobpilot()

    else:

        print("\n================================")
        print(" JOBPILOT AI SCHEDULER")
        print("================================")
        print("Morning check: 09:00 AM IST")
        print("Night check: 09:00 PM IST")
        print("Email notifications: Enabled")
        print("Applications: Approval required")
        print("Keep this terminal open.")

        try:
            scheduler.start()

        except (KeyboardInterrupt, SystemExit):
            scheduler.shutdown()
            print("\nJobPilot AI stopped.")
