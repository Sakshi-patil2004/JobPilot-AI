
import json
import os
import re
import imaplib
import requests

from pathlib import Path
from email import message_from_bytes
from email.header import decode_header
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote
from dotenv import load_dotenv


# ==========================================
# PROJECT SETTINGS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_FILE = DATA_DIR / "jobs.json"

load_dotenv(BASE_DIR / ".env")

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
IMAP_SERVER = os.getenv("IMAP_SERVER", "imap.gmail.com")

REMOTIVE_API = "https://remotive.com/api/remote-jobs"

ALLOWED_LOCATIONS = [
    "worldwide",
    "anywhere",
    "india",
    "asia",
    "apac",
    "all countries"
]

PLATFORM_DOMAINS = {
    "Naukri": ["naukri.com"],
    "LinkedIn": ["linkedin.com"],
    "Internshala": ["internshala.com"]
}

GENERIC_LINK_TEXT = {
    "click here",
    "view job",
    "view jobs",
    "apply now",
    "unsubscribe",
    "manage preferences",
    "view in browser",
    "learn more",
    "read more",
    "login",
    "sign in"
}


# ==========================================
# HTML EMAIL LINK EXTRACTOR
# ==========================================

class JobLinkParser(HTMLParser):

    def __init__(self):
        super().__init__()
        self.links = []
        self.current_href = None
        self.current_text = []

    def handle_starttag(self, tag, attrs):

        if tag == "a":

            self.current_href = dict(attrs).get("href")
            self.current_text = []

    def handle_data(self, data):

        if self.current_href:
            self.current_text.append(data.strip())

    def handle_endtag(self, tag):

        if tag == "a" and self.current_href:

            text = " ".join(self.current_text).strip()

            self.links.append({
                "url": self.current_href,
                "text": text
            })

            self.current_href = None
            self.current_text = []


# ==========================================
# GENERAL HELPERS
# ==========================================

def clean_description(description):

    description = re.sub(
        r"<[^>]+>",
        " ",
        description or ""
    )

    return re.sub(r"\s+", " ", description).strip()


def decode_email_text(value):

    if not value:
        return ""

    decoded_parts = decode_header(value)
    result = []

    for part, encoding in decoded_parts:

        if isinstance(part, bytes):
            result.append(
                part.decode(encoding or "utf-8", errors="replace")
            )
        else:
            result.append(part)

    return " ".join(result)


def get_email_body(message):

    plain_text = ""
    html_text = ""

    parts = (
        message.walk()
        if message.is_multipart()
        else [message]
    )

    for part in parts:

        if part.get_content_disposition() == "attachment":
            continue

        content_type = part.get_content_type()

        if content_type not in [
            "text/plain",
            "text/html"
        ]:
            continue

        payload = part.get_payload(decode=True)

        if not payload:
            continue

        charset = part.get_content_charset() or "utf-8"

        content = payload.decode(
            charset,
            errors="replace"
        )

        if content_type == "text/plain":
            plain_text += content + "\n"

        elif content_type == "text/html":
            html_text += content + "\n"

    return plain_text, html_text


# ==========================================
# REMOTIVE JOB COLLECTOR
# ==========================================

def get_experience(job):

    title = job.get("title", "").lower()

    description = clean_description(
        job.get("description", "")
    ).lower()

    if any(word in title for word in ["senior", "sr."]):
        return "Senior - Review"

    if any(word in description for word in [
        "3+ years",
        "4+ years",
        "5+ years",
        "minimum of 3 years",
        "at least 3 years"
    ]):
        return "Experience requirement needs review"

    if any(word in description for word in [
        "fresher",
        "entry-level",
        "entry level",
        "recent graduate",
        "no experience required",
        "0-1 year",
        "0 to 1 year"
    ]):
        return "Entry-level wording - Verify"

    return "Not specified"


def collect_remotive_jobs():

    print("\nConnecting to Remotive API...")

    collected = []

    try:

        response = requests.get(
            REMOTIVE_API,
            params={"limit": 100},
            timeout=30
        )

        response.raise_for_status()

        api_jobs = response.json().get("jobs", [])

    except requests.RequestException as error:

        print("Remotive collection failed:", error)
        return collected

    for job in api_jobs:

        location = job.get(
            "candidate_required_location", ""
        ).strip()

        location_lower = location.lower()

        if not any(
            allowed in location_lower
            for allowed in ALLOWED_LOCATIONS
        ):
            continue

        collected.append({
            "title": job.get("title", ""),
            "company": job.get("company_name", ""),
            "location": "Remote - " + location,
            "experience": get_experience(job),
            "description": clean_description(
                job.get("description", "")
            ),
            "job_url": job.get("url", ""),
            "source": "Remotive"
        })

    print("Remotive listings collected:", len(collected))

    return collected


# ==========================================
# EMAIL PLATFORM IDENTIFICATION
# ==========================================

def identify_platform(sender):

    sender = sender.lower()

    for platform, domains in PLATFORM_DOMAINS.items():

        if any(domain in sender for domain in domains):
            return platform

    return None


def is_valid_job_link(url):

    url = unquote(url).lower()

    blocked_words = [
        "unsubscribe",
        "preferences",
        "privacy",
        "terms",
        "login",
        "signin",
        "facebook.com",
        "instagram.com",
        "youtube.com"
    ]

    if not url.startswith(("http://", "https://")):
        return False

    if any(word in url for word in blocked_words):
        return False

    return True


def title_from_url(url):

    path = urlparse(url).path

    slug = path.rstrip("/").split("/")[-1]

    slug = re.sub(r"\?.*", "", slug)
    slug = re.sub(r"[-_]+", " ", slug)
    slug = re.sub(r"\d+", "", slug)

    return slug.strip().title()


# ==========================================
# PLATFORM EMAIL COLLECTOR
# ==========================================

def collect_platform_email_jobs():

    collected = []

    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:

        print("Gmail credentials are missing.")
        return collected

    print("\nConnecting to Gmail job alerts...")

    try:

        mail = imaplib.IMAP4_SSL(
            IMAP_SERVER,
            993,
            timeout=30
        )

        mail.login(
            EMAIL_ADDRESS,
            EMAIL_PASSWORD
        )

        status, _ = mail.select("INBOX", readonly=True)

        if status != "OK":
            print("Could not open Gmail inbox.")
            mail.logout()
            return collected

        # Read recent platform alert emails.
        # Does not mark them as read.
        query = (
            '"newer_than:7d '
            '{from:naukri.com from:linkedin.com '
            'from:internshala.com}"'
        )

        status, data = mail.search(
            None,
            "X-GM-RAW",
            query
        )

        if status != "OK":
            print("Could not search Gmail alerts.")
            mail.logout()
            return collected

        message_ids = data[0].split()

        print("Platform alert emails found:", len(message_ids))

        for message_id in message_ids:

            status, message_data = mail.fetch(
                message_id,
                "(BODY.PEEK[])"
            )

            if status != "OK":
                continue

            raw_email = next(
                (
                    item[1]
                    for item in message_data
                    if isinstance(item, tuple)
                ),
                None
            )

            if not raw_email:
                continue

            message = message_from_bytes(raw_email)

            sender = message.get("From", "")
            platform = identify_platform(sender)

            if not platform:
                continue

            subject = decode_email_text(
                message.get("Subject", "")
            )

            plain_text, html_text = get_email_body(message)

            parser = JobLinkParser()
            parser.feed(html_text)

            for link in parser.links:

                url = link.get("url", "").strip()
                title = link.get("text", "").strip()

                if not is_valid_job_link(url):
                    continue

                if not title or title.lower() in GENERIC_LINK_TEXT:
                    continue

                if len(title) < 5:
                    continue

                collected.append({
                    "title": title,
                    "company": "Check original listing",
                    "location": "Check original listing",
                    "experience": "Not specified",
                    "description": (
                        "Collected from a platform job-alert email. "
                        + subject
                    ),
                    "job_url": url,
                    "source": platform
                })

        mail.logout()

    except (imaplib.IMAP4.error, OSError) as error:

        print("Gmail alert collection failed:", error)

    except Exception as error:

        print("Unexpected email collection error:", error)

    # Remove duplicate links within this collection
    unique_jobs = []
    seen = set()

    for job in collected:

        url = job["job_url"]

        if url not in seen:
            seen.add(url)
            unique_jobs.append(job)

    for platform in PLATFORM_DOMAINS:

        count = sum(
            1 for job in unique_jobs
            if job["source"] == platform
        )

        print(platform, "listings collected:", count)

    return unique_jobs


# ==========================================
# SAVE COMBINED JOBS
# ==========================================

def collect_jobs():

    print("\n================================")
    print("     JOBPILOT AI COLLECTOR")
    print("================================")

    all_jobs = []

    # Source 1: Remotive
    all_jobs.extend(
        collect_remotive_jobs()
    )

    # Sources 2, 3 and 4: Platform email alerts
    all_jobs.extend(
        collect_platform_email_jobs()
    )

    unique_jobs = []
    seen = set()

    for job in all_jobs:

        url = job.get("job_url", "").strip()

        if url and url not in seen:

            seen.add(url)
            unique_jobs.append(job)

    DATA_DIR.mkdir(exist_ok=True)

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            unique_jobs,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n================================")
    print("COLLECTION SUMMARY")
    print("================================")

    print("Total unique listings:", len(unique_jobs))

    for source in [
        "Remotive",
        "Naukri",
        "LinkedIn",
        "Internshala"
    ]:

        count = sum(
            1 for job in unique_jobs
            if job["source"] == source
        )

        print(source + ":", count)

    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    collect_jobs()
