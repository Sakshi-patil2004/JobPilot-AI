
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

JOBS_FILE = DATA_DIR / "jobs.json"
MATCHED_FILE = DATA_DIR / "matched_jobs.json"
REVIEW_FILE = DATA_DIR / "review_jobs.json"


# Roles to search: IT and non-IT
JOB_ROLES = [

    # IT roles
    "python developer",
    "software developer",
    "software engineer",
    "data analyst",
    "data analytics",
    "frontend developer",
    "front end developer",
    "web developer",
    "full-stack developer",
    "full stack developer",
    "java developer",
    "sql developer",
    "business analyst",
    "technical support",
    "data science",
    "machine learning",
    "ai engineer",
    "qa tester",
    "software tester",
    "testing engineer",

    # Non-IT roles
    "hr intern",
    "hr executive",
    "human resource",
    "talent acquisition",
    "recruiter",
    "recruitment intern",
    "admin assistant",
    "administrative assistant",
    "operations associate",
    "operations executive",
    "customer support",
    "customer service",
    "business development",
    "sales executive",
    "marketing executive",
    "digital marketing",
    "content writer",
    "data entry operator",
    "office assistant",
    "copywriter",
    "writer"
]


# Preferred locations
PREFERRED_LOCATIONS = [

    "india",
    "remote",
    "work from home",
    "wfh",

    "bangalore",
    "bengaluru",
    "hyderabad",
    "pune",
    "mumbai",
    "delhi",
    "noida",
    "chennai",
    "kolkata",
    "mysore",
    "mysuru"
]


# Clearly senior-level terms
SENIOR_KEYWORDS = [
    "senior",
    "sr.",
    "lead developer",
    "tech lead",
    "team lead",
    "principal engineer",
    "staff engineer",
    "director",
    "head of department"
]


# Entry-level wording
ENTRY_LEVEL_KEYWORDS = [
    "fresher",
    "entry level",
    "entry-level",
    "graduate",
    "trainee",
    "junior",
    "intern",
    "internship",
    "no experience required",
    "0-1 year",
    "0 to 1 year"
]


# Experience requirements that need careful review
HIGH_EXPERIENCE_KEYWORDS = [
    "2+ years",
    "3+ years",
    "4+ years",
    "5+ years",
    "minimum 2 years",
    "minimum 3 years",
    "minimum 4 years",
    "minimum 5 years",
    "at least 2 years",
    "at least 3 years",
    "at least 4 years",
    "at least 5 years"
]


def load_jobs():

    if not JOBS_FILE.exists():
        print("jobs.json not found!")
        return []

    try:
        with open(JOBS_FILE, "r", encoding="utf-8") as file:
            jobs = json.load(file)

        if not isinstance(jobs, list):
            print("Invalid jobs.json format.")
            return []

        return jobs

    except (json.JSONDecodeError, OSError) as error:
        print("Error reading jobs.json:", error)
        return []


def save_jobs(file_path, jobs):

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(jobs, file, indent=4, ensure_ascii=False)


def is_matching_role(job):

    title = job.get("title", "").lower()

    return any(
        role in title
        for role in JOB_ROLES
    )


def is_matching_location(job):

    location = job.get("location", "").lower()

    # Platform email alerts may not include location.
    # Keep these jobs for manual checking.
    if "check original listing" in location:
        return True

    if not location:
        return False

    return any(
        place in location
        for place in PREFERRED_LOCATIONS
    )


def get_experience_status(job):

    title = job.get("title", "").lower()
    experience = job.get("experience", "").lower()
    description = job.get("description", "").lower()

    combined_text = " ".join([
        title,
        experience,
        description
    ])

    # Reject clearly senior positions
    if any(
        keyword in title
        for keyword in SENIOR_KEYWORDS
    ):
        return "Rejected - Senior Role"

    # Reject clearly stated high experience requirements
    if any(
        keyword in combined_text
        for keyword in HIGH_EXPERIENCE_KEYWORDS
    ):
        return "Rejected - Experience Requirement"

    # Positive entry-level wording is not proof of eligibility
    if any(
        keyword in combined_text
        for keyword in ENTRY_LEVEL_KEYWORDS
    ):
        return "Entry-level wording found - Verify"

    return "Needs Manual Review"


def filter_jobs():

    print("\n===== JOBPILOT AI JOB FILTER =====")

    jobs = load_jobs()

    if not jobs:
        print("No jobs available for filtering.")
        return

    matched_jobs = []
    review_jobs = []

    rejected_role = 0
    rejected_location = 0
    rejected_experience = 0

    seen_urls = set()

    for job in jobs:

        title = job.get("title", "").strip()
        job_url = job.get("job_url", "").strip()

        if not title or not job_url:
            continue

        # Avoid duplicate listings
        if job_url in seen_urls:
            continue

        seen_urls.add(job_url)

        # Check role
        if not is_matching_role(job):
            rejected_role += 1
            continue

        # Check location
        if not is_matching_location(job):
            rejected_location += 1
            continue

        # Check experience
        experience_status = get_experience_status(job)

        if experience_status.startswith("Rejected"):
            rejected_experience += 1
            continue

        job["eligibility_status"] = experience_status

        # Keep potential matches for manual verification.
        # No job is automatically declared eligible.
        review_jobs.append(job)

    # Save files
    save_jobs(MATCHED_FILE, matched_jobs)
    save_jobs(REVIEW_FILE, review_jobs)

    print("\nFILTERING COMPLETED")

    print("Total collected jobs:", len(jobs))
    print("Potential matches:", len(review_jobs))
    print("Rejected by role:", rejected_role)
    print("Rejected by location:", rejected_location)
    print("Rejected by experience/title:", rejected_experience)
    print("Confirmed eligible:", len(matched_jobs))

    print("\n===== JOBS FOR YOUR REVIEW =====")

    for number, job in enumerate(review_jobs, start=1):

        print(f"\nJOB {number}")
        print("Title:", job.get("title"))
        print("Company:", job.get("company"))
        print("Location:", job.get("location"))
        print("Source:", job.get("source"))
        print("Status:", job.get("eligibility_status"))
        print("Link:", job.get("job_url"))

    print("\nSaved review jobs to review_jobs.json")


if __name__ == "__main__":
    filter_jobs()
