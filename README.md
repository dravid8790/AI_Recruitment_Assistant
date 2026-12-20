# AI Recruitment Assistant — AI-RH-004

**Student Code:** DAS016486  
**Project:** AI Recruitment Assistant  
**Stack:** Python, Flask, NLP, scikit-learn, Pandas, JSON, HTML, CSS, Bootstrap

## 1. Project overview

RecruitAI is a local recruitment workflow demo. It parses candidate resumes, extracts skills, compares candidates with job descriptions, ranks candidate-role matches, records shortlists, schedules interviews, generates email drafts and displays recruitment analytics. It also includes a simple bias-aware matching design audit.

The application uses JSON files instead of a database. Eight fictional sample candidates and five sample job roles are included so the main workflows can be demonstrated immediately.

## 2. Features

- **Resume parsing:** upload PDF, DOCX or TXT files, or paste resume text.
- **Skill extraction:** identify skills from a configurable skill dictionary.
- **Job description analysis:** identify supported skills and experience phrases.
- **Candidate matching:** weighted score based on required skills (50%), preferred skills (15%), experience (20%) and TF-IDF text similarity (15%).
- **Ranking and shortlisting:** rank profiles by score and save candidate-role shortlist entries.
- **Interview scheduling:** save an interview date, time, candidate and job role.
- **Candidate communication:** generate shortlist, interview and application-update email drafts.
- **Recruitment analytics:** display candidate, shortlist, interview and role counts.
- **Bias-aware design audit:** matching excludes names, email addresses and listed protected characteristics. This is not a fairness certification; human review remains necessary.
- **Bulk-ready data structure:** candidate data is stored as JSON and can be extended to support batch imports.

## 3. Requirements

- Windows 10/11, macOS or Linux
- Python 3.10 or later (Python 3.11 or 3.12 recommended)
- Internet connection for the Bootstrap stylesheet and Google Fonts CDN, or replace those links with local assets for offline use

## 4. Run on Windows (PowerShell)

1. Extract `AI_Recruitment_Assistant.zip`.
2. Open the extracted `AI_Recruitment_Assistant` folder in VS Code.
3. Open Terminal → New Terminal. Confirm the terminal is inside the project folder.
4. Create a virtual environment:

   ```powershell
   py -m venv venv
   ```

5. Activate it:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt and run `venv\Scripts\activate.bat`, or run commands using `venv\Scripts\python.exe` directly.

6. Upgrade pip and install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

7. Start the application:

   ```powershell
   python app.py
   ```

8. Open this address in your browser:

   `http://127.0.0.1:5000`

9. To stop the server, return to the terminal and press `Ctrl + C`.

### If `py` is not recognized

Use `python -m venv venv` instead. If `pip.exe` is blocked by Windows Application Control, try `python -m pip install -r requirements.txt` from the activated environment. If your organization's policy blocks package installation, use an approved Python environment or ask the administrator; do not bypass the policy.

## 5. Demo workflow

1. Open **Candidates** to view the eight fictional sample profiles.
2. Select **Add Candidate** and upload a PDF/DOCX/TXT resume or paste resume text.
3. Open the new candidate profile and review extracted skills.
4. Open **Job Roles**, then select **Match candidates** for a role.
5. Review ranked candidates, score breakdown, matched skills and missing skills. Add a candidate to the shortlist.
6. Open **Interviews** and create an appointment.
7. Open **Communication** and generate an email draft.
8. Open **Analytics & Bias** to review pipeline counts and the matching design audit.
9. Open **Job Analysis** to analyze a pasted job description.

## 6. Data storage

- `data/candidates.json` — candidate profiles and resume text
- `data/job_roles.json` — job role requirements
- `data/shortlisted.json` — candidate-role shortlist entries
- `data/interviews.json` — interview appointments
- `data/email_log.json` — generated email drafts
- `uploads/` — uploaded resumes

Back up the `data` and `uploads` folders before moving or deleting the project. The included candidate profiles are fictional demonstration data.

## 7. Scoring explanation

| Criterion | Weight | Calculation |
|---|---:|---|
| Required skills | 50% | Percentage of required skills detected |
| Preferred skills | 15% | Percentage of preferred skills detected |
| Experience | 20% | Candidate years relative to role minimum, capped at 100% of this component |
| Resume/job text similarity | 15% | TF-IDF cosine similarity between resume text and job description |

The four component scores are added to produce a score from 0 to 100. The score is a transparent prototype indicator, not a validated hiring prediction. A missing skill may be absent from the resume text rather than absent from the candidate's abilities.

## 8. Testing

Run the included unit tests from the project directory:

```powershell
python -m unittest discover -s tests -v
```

## 9. Limitations and responsible use

- PDF extraction reads embedded text. Scanned/image-only resumes require OCR, which is not included.
- Skill extraction uses a keyword dictionary; add domain-specific terms in `SKILL_DICTIONARY` inside `recruitment.py`.
- TF-IDF is a classical text similarity method, not a trained hiring model or BERT model.
- Email generation creates local drafts only; no external email is sent.
- Interview scheduling records appointments locally; it does not check calendars or send invitations.
- No live candidate sourcing or external job-board integration is included.
- The bias audit documents excluded fields but does not establish that outcomes are unbiased. Recruiters must review candidates consistently and make decisions with human oversight.
- This demo has no authentication and is intended for local learning, not production use with real personal data.

## 10. Suggested screenshots for internship submission

Capture at least five screenshots: Dashboard, Add Candidate/Resume Parsing, Candidate Profile/Extracted Skills, Candidate Matching/Score Breakdown, Interview Scheduling, Email Draft Preview, and Analytics & Bias Review.

## 11. Task submission

Task ID: **AI-RH-004**  
Student Code: **DAS016486**  
Blog: https://www.freeinternships.in/blog/

Before submission, create your own public GitHub repository, push the source code and README, record a demo showing the workflows, and add your actual GitHub and YouTube URLs to your blog submission. Do not submit the sample email addresses as real candidate information.
=======
# AI_Recruitment_Assistant
An AI-powered Recruitment Assistant that automates resume parsing, skill extraction, job description analysis, and candidate matching. It ranks candidates based on skills and experience, supports shortlisting, interview scheduling, and provides recruitment analytics through a user-friendly web interface.
>>>>>>> 7e63fb9d68dc740141eba52ba50092b5cd38e346
