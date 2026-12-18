# 🤖 JobPilot AI – Intelligent Job Discovery & Email Notification System

JobPilot AI is a Python-based job discovery and notification system designed to help job seekers find relevant IT and Non-IT opportunities.

It collects job listings from multiple platforms, filters opportunities based on role, location, and experience preferences, and sends email notifications so users can review and apply manually.

## ✨ Key Features

- **Multi-Platform Job Discovery:** Collects opportunities from Naukri, LinkedIn, Internshala, and Remotive.
- **Smart Job Filtering:** Filters jobs based on role, location, and fresher-friendly opportunities.
- **IT & Non-IT Opportunities:** Supports software development, data analytics, HR, recruitment, administration, operations, customer support, and other roles.
- **Email Notifications:** Sends relevant job alerts directly to the user's email.
- **Gmail Integration:** Reads job alert emails using Gmail IMAP.
- **Automated Scheduling:** Supports scheduled morning and evening job checks.
- **Manual Application Workflow:** Users review opportunities and apply themselves. No automatic applications are submitted.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core development |
| Requests | API communication |
| APScheduler | Automated scheduling |
| SMTP | Email notifications |
| IMAP | Gmail job alert collection |
| JSON | Job data storage |
| Git & GitHub | Version control |

## 📂 Project Structure

```text
JobPilot-AI/
│
├── data/
│   └── jobs_sample.json
│
├── modules/
│   ├── email_notifier.py
│   ├── job_alert.py
│   ├── job_collector.py
│   └── job_search.py
│
├── scheduler.py
├── start_jobpilot.bat
├── .gitignore
└── README.md
```

## ⚙️ How It Works

1. **Job Collection:** Collects job opportunities from supported job sources.
2. **Email Collection:** Reads relevant job alert emails from Gmail.
3. **Job Filtering:** Filters listings according to job preferences.
4. **Job Matching:** Identifies suitable opportunities.
5. **Email Notification:** Sends new job opportunities through email.
6. **Manual Review:** Users review the opportunities and submit applications themselves.

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Sakshi-patil2004/JobPilot-AI.git
```

### 2. Navigate to the Project

```bash
cd JobPilot-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

Install the required Python packages used by the project:

```bash
pip install requests APScheduler python-dotenv
```

Install any additional dependencies required by the modules.

### 5. Configure Environment Variables

Create a `.env` file in the project root and configure the Gmail credentials and other settings required by the application.

**Important:** Never upload your `.env` file or email credentials to GitHub.

## ▶️ Run the Project

Run the scheduler:

```bash
python scheduler.py
```

To execute a manual test cycle:

```bash
python scheduler.py --run-now
```

You can also use the Windows batch file:

```bash
start_jobpilot.bat
```

## 🔐 Security

- Sensitive credentials are stored in environment variables.
- Private job data is excluded from version control.
- Users manually review and apply for opportunities.

## 🔮 Future Enhancements

- Improved job relevance scoring.
- Advanced filtering based on skills.
- More job platform integrations.
- Dashboard for tracking opportunities.
- Improved duplicate detection.
- Better job analytics and reporting.

## 👩‍💻 Developer

**Sakshi Patil**

B.Tech – Artificial Intelligence & Machine Learning

Interested in Python Development, Data Analytics, and AI-powered automation.

- GitHub: [Sakshi-patil2004](https://github.com/Sakshi-patil2004)
- Project: [JobPilot AI](https://github.com/Sakshi-patil2004/JobPilot-AI)

---

⭐ If you find this project interesting, consider giving the repository a star!

**Built with Python and a passion for automation.**
