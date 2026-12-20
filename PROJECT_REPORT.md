# AI Recruitment Assistant — Project Report

**Task ID:** AI-RH-004  
**Student Code:** DAS016486

## 1. Introduction

The AI Recruitment Assistant is a Python-based recruitment workflow prototype designed to reduce repetitive recruiter tasks. It supports resume intake, skill extraction, job-description analysis, candidate-role matching, ranking, shortlisting, interview scheduling, communication drafts and recruitment analytics. Candidate and workflow information is stored in JSON files, so a relational database is not required.

## 2. Technologies used

Python is used for application and workflow logic. Flask provides the web application. Scikit-learn supplies TF-IDF vectorization and cosine similarity for resume/job-description text comparison. Regular expressions and a configurable skill dictionary are used for skill extraction. Pandas is included as a data-processing dependency for possible reporting extensions. PyPDF and python-docx extract text from supported resume formats. HTML, CSS, Bootstrap and Jinja templates provide the interface. JSON files persist application data.

## 3. System workflow

A recruiter adds a candidate by uploading a PDF, DOCX or TXT resume, or by pasting resume text. The application extracts text and detects skills from a maintained dictionary. The recruiter selects a job role and the matching engine compares the candidate's skills, experience and resume text with role requirements. Candidates are ranked by a weighted score and the recruiter can add a candidate-role pair to the shortlist. The recruiter can then schedule an interview and generate a communication draft. Analytics summarize candidates, shortlists, interviews, roles and email drafts.

## 4. Matching algorithm

The prototype uses a transparent 100-point scoring model: required skills 50%, preferred skills 15%, experience 20%, and TF-IDF cosine similarity between resume text and the role description 15%. Each component is calculated separately and displayed with matched and missing skills. This is a rule-based ranking aid combined with classical NLP similarity; it is not a validated prediction of job performance.

## 5. Bias awareness and limitations

Names, email addresses, age, gender, religion, caste, photographs and marital status are not used in the matching score. The included audit explains which fields are included and excluded. This design choice alone cannot prove that the system is free of bias: resume wording and career-history variables may still create indirect effects. Recruiters must use consistent criteria, review results, and retain final decision-making responsibility. Scanned PDF OCR, real email delivery, calendar integration, authentication and production-grade privacy controls are outside the scope of this learning prototype.

## 6. Conclusion

The project demonstrates an end-to-end recruitment workflow using Python, NLP techniques, machine-learning text similarity and automation-style application logic. It provides a runnable local web interface and sample data for demonstrations. Future improvements could include OCR, semantic embeddings, configurable job-role administration, secure recruiter login, calendar integration, email-provider integration, audit logging and a carefully designed fairness evaluation.
