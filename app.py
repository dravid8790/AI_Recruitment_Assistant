from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from pathlib import Path
from datetime import datetime, timedelta
import json, re, uuid

from recruitment import RecruitmentAssistant, ALLOWED_EXTENSIONS

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / 'data'
UPLOAD_DIR = BASE_DIR / 'uploads'
DATA_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.secret_key = 'change-this-development-secret-key'
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = str(UPLOAD_DIR)
assistant = RecruitmentAssistant(DATA_DIR)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def dashboard():
    return render_template('dashboard.html', stats=assistant.analytics(), recent=assistant.candidates()[-5:])


@app.route('/candidates')
def candidates():
    return render_template('candidates.html', candidates=assistant.candidates())


@app.route('/candidates/add', methods=['GET', 'POST'])
def add_candidate():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        experience = request.form.get('experience_years', '0').strip()
        education = request.form.get('education', '').strip()
        resume_text = request.form.get('resume_text', '').strip()
        uploaded = request.files.get('resume')
        if uploaded and uploaded.filename:
            if not allowed_file(uploaded.filename):
                flash('Upload a PDF, DOCX or TXT resume.', 'danger')
                return render_template('add_candidate.html')
            filename = f"{uuid.uuid4().hex}_{secure_filename(uploaded.filename)}"
            path = UPLOAD_DIR / filename
            uploaded.save(path)
            try:
                resume_text = assistant.extract_file_text(path)
            except Exception as exc:
                path.unlink(missing_ok=True)
                flash(f'Could not read resume: {exc}', 'danger')
                return render_template('add_candidate.html')
        if not resume_text:
            flash('Upload a resume or paste resume text so skills can be extracted.', 'danger')
            return render_template('add_candidate.html')
        extracted = assistant.extract_profile_fields(resume_text)
        name = name or extracted.get('name', '')
        email = email or extracted.get('email', '')
        education = education or extracted.get('education', '')
        if not name or not email:
            flash('Could not confidently detect the candidate name or email. Please enter the missing details and submit again.', 'danger')
            return render_template('add_candidate.html', detected=extracted, pasted=resume_text)
        try:
            experience = max(0, float(experience if experience else extracted.get('experience_years', 0)))
        except ValueError:
            flash('Experience must be a valid number.', 'danger')
            return render_template('add_candidate.html')
        item = assistant.add_candidate(name, email, experience, education, resume_text)
        flash(f"Candidate {item['name']} added. Extracted {len(item['skills'])} skills.", 'success')
        return redirect(url_for('candidate_detail', candidate_id=item['candidate_id']))
    return render_template('add_candidate.html')


@app.route('/candidates/<candidate_id>')
def candidate_detail(candidate_id):
    candidate = assistant.get_candidate(candidate_id)
    if not candidate:
        flash('Candidate not found.', 'warning')
        return redirect(url_for('candidates'))
    return render_template('candidate_detail.html', candidate=candidate)


@app.route('/jobs')
def jobs():
    return render_template('jobs.html', jobs=assistant.job_roles())


@app.route('/screen', methods=['GET', 'POST'])
def screen():
    results, selected_job = [], request.values.get('job_role', '')
    if selected_job:
        results = assistant.screen_candidates(selected_job)
    return render_template('screen.html', jobs=assistant.job_roles(), results=results, selected_job=selected_job)


@app.route('/shortlist/<candidate_id>/<job_role>', methods=['POST'])
def shortlist(candidate_id, job_role):
    entry = assistant.shortlist_candidate(candidate_id, job_role)
    if entry:
        flash('Candidate added to the shortlist.', 'success')
    else:
        flash('Unable to shortlist candidate.', 'danger')
    return redirect(url_for('screen', job_role=job_role))


@app.route('/interviews', methods=['GET', 'POST'])
def interviews():
    if request.method == 'POST':
        candidate_id = request.form.get('candidate_id', '')
        job_role = request.form.get('job_role', '')
        date = request.form.get('interview_date', '')
        time = request.form.get('interview_time', '')
        if not date or not time:
            flash('Please select an interview date and time.', 'danger')
        else:
            result = assistant.schedule_interview(candidate_id, job_role, date, time)
            flash('Interview scheduled.' if result else 'Candidate not found.', 'success' if result else 'danger')
        return redirect(url_for('interviews'))
    return render_template('interviews.html', interviews=assistant.interviews(), candidates=assistant.candidates(), jobs=assistant.job_roles(), default_date=(datetime.now()+timedelta(days=3)).strftime('%Y-%m-%d'))


@app.route('/communication', methods=['GET', 'POST'])
def communication():
    preview = None
    if request.method == 'POST':
        preview = assistant.create_email(request.form.get('candidate_id', ''), request.form.get('email_type', 'shortlist'))
        if preview:
            flash('Email template generated. This demo does not send messages externally.', 'info')
        else:
            flash('Candidate not found.', 'danger')
    return render_template('communication.html', candidates=assistant.candidates(), emails=assistant.email_log(), preview=preview)


@app.route('/analytics')
def analytics():
    return render_template('analytics.html', stats=assistant.analytics(), jobs=assistant.job_roles(), bias=assistant.bias_audit())


@app.route('/job-analysis', methods=['GET', 'POST'])
def job_analysis():
    analysis = None
    if request.method == 'POST':
        analysis = assistant.analyze_job_description(request.form.get('description', ''))
    return render_template('job_analysis.html', analysis=analysis)


@app.errorhandler(413)
def too_large(_error):
    flash('File is too large. Maximum upload size is 10 MB.', 'danger')
    return redirect(url_for('add_candidate'))


if __name__ == '__main__':
    app.run(debug=True)
