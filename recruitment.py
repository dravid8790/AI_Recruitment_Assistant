"""Core NLP, candidate matching and recruitment workflow logic."""
from pathlib import Path
from datetime import datetime
import json, re

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None
try:
    from docx import Document
except ImportError:
    Document = None
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    TfidfVectorizer = cosine_similarity = None

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

SKILL_DICTIONARY = [
    'python','java','javascript','typescript','sql','mysql','postgresql','mongodb','html','css','bootstrap',
    'react','node.js','flask','django','rest api','machine learning','deep learning','nlp','natural language processing',
    'tensorflow','pytorch','scikit-learn','pandas','numpy','data science','data analysis','statistics','power bi','tableau',
    'aws','azure','gcp','docker','kubernetes','jenkins','git','linux','terraform','airflow','spark','kafka',
    'communication','problem solving','excel','c++','c#','spring boot','microservices','computer vision'
]

DEFAULT_JOBS = {
    'AI/ML Engineer': {'required_skills':['Python','Machine Learning','Deep Learning','TensorFlow'], 'preferred_skills':['PyTorch','NLP','Computer Vision','AWS'], 'min_experience':3, 'description':'Build, evaluate and deploy machine learning and deep learning models.'},
    'Data Scientist': {'required_skills':['Python','Data Science','Pandas','Scikit-learn'], 'preferred_skills':['SQL','Statistics','Power BI','Machine Learning'], 'min_experience':2, 'description':'Analyze datasets, develop predictive models and communicate insights.'},
    'Python Developer': {'required_skills':['Python','SQL','Flask','REST API'], 'preferred_skills':['Django','Docker','Git','AWS'], 'min_experience':1, 'description':'Develop and maintain Python applications and APIs.'},
    'Full Stack Developer': {'required_skills':['JavaScript','React','Node.js','MongoDB'], 'preferred_skills':['HTML','CSS','Bootstrap','AWS'], 'min_experience':2, 'description':'Build frontend and backend web application features.'},
    'DevOps Engineer': {'required_skills':['AWS','Docker','Kubernetes','Linux'], 'preferred_skills':['Jenkins','Terraform','Python','Git'], 'min_experience':3, 'description':'Maintain cloud infrastructure and automated CI/CD workflows.'}
}

class RecruitmentAssistant:
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.candidate_file = self.data_dir / 'candidates.json'
        self.shortlist_file = self.data_dir / 'shortlisted.json'
        self.interview_file = self.data_dir / 'interviews.json'
        self.email_file = self.data_dir / 'email_log.json'
        self.job_file = self.data_dir / 'job_roles.json'
        self._ensure_files()

    def _ensure_files(self):
        defaults = [(self.candidate_file, []), (self.shortlist_file, []), (self.interview_file, []), (self.email_file, []), (self.job_file, DEFAULT_JOBS)]
        for path, data in defaults:
            if not path.exists(): self._save(path, data)

    def _load(self, path, fallback):
        try:
            with open(path, encoding='utf-8') as f: return json.load(f)
        except (OSError, json.JSONDecodeError): return fallback

    def _save(self, path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(path.suffix + '.tmp')
        with open(temp, 'w', encoding='utf-8') as f: json.dump(data, f, indent=2, ensure_ascii=False)
        temp.replace(path)

    def candidates(self): return self._load(self.candidate_file, [])
    def job_roles(self): return self._load(self.job_file, DEFAULT_JOBS)
    def interviews(self): return self._load(self.interview_file, [])
    def email_log(self): return self._load(self.email_file, [])
    def get_candidate(self, candidate_id): return next((c for c in self.candidates() if c['candidate_id'] == candidate_id), None)

    def extract_file_text(self, path):
        ext = Path(path).suffix.lower()
        if ext == '.txt': return Path(path).read_text(encoding='utf-8', errors='ignore')
        if ext == '.pdf':
            if PdfReader is None: raise RuntimeError('Install pypdf: pip install pypdf')
            reader = PdfReader(str(path))
            return '\n'.join(page.extract_text() or '' for page in reader.pages)
        if ext == '.docx':
            if Document is None: raise RuntimeError('Install python-docx: pip install python-docx')
            doc = Document(str(path))
            return '\n'.join(p.text for p in doc.paragraphs)
        raise ValueError('Unsupported file type')

    def extract_profile_fields(self, text):
        """Best-effort extraction of common contact/profile fields; recruiter must verify them."""
        email_match = re.search(r'[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}', text, re.I)
        years_match = re.search(r'(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)', text, re.I)
        education = ''
        for term in ['Ph.D', 'M.Tech', 'M.Sc', 'B.Tech', 'B.E', 'B.Sc', 'MBA', 'Bachelor', 'Master']:
            if re.search(re.escape(term), text, re.I):
                education = term
                break
        name = ''
        for line in text.splitlines():
            candidate_line = re.sub(r'[^A-Za-z .\'-]', '', line).strip()
            if 2 <= len(candidate_line.split()) <= 4 and len(candidate_line) <= 55 and not re.search(r'resume|curriculum vitae|profile|email|phone|address', candidate_line, re.I):
                name = candidate_line
                break
        return {'name': name, 'email': email_match.group(0) if email_match else '',
                'experience_years': float(years_match.group(1)) if years_match else 0,
                'education': education}

    def extract_skills(self, text):
        normalized = re.sub(r'\s+', ' ', text.lower())
        found = []
        for skill in SKILL_DICTIONARY:
            pattern = r'(?<![a-z0-9])' + re.escape(skill.lower()) + r'(?![a-z0-9])'
            if re.search(pattern, normalized): found.append(skill)
        return found

    def add_candidate(self, name, email, experience, education, resume_text):
        found = self.extract_skills(resume_text)
        candidate = {'candidate_id': f'C{datetime.now().strftime("%y%m%d%H%M%S")}{len(self.candidates())+1}', 'name':name, 'email':email,
                     'experience_years':float(experience), 'education':education or 'Not specified', 'skills':found,
                     'resume_text':resume_text[:20000], 'status':'Available', 'created_at':datetime.now().isoformat(timespec='seconds')}
        data = self.candidates(); data.append(candidate); self._save(self.candidate_file, data)
        return candidate

    def _similarity(self, resume, description):
        if not resume.strip() or not description.strip() or TfidfVectorizer is None: return 0.0
        try:
            matrix = TfidfVectorizer(stop_words='english', ngram_range=(1,2)).fit_transform([resume, description])
            return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0]) * 100
        except ValueError: return 0.0

    def calculate_match_score(self, candidate, job_role):
        job = self.job_roles().get(job_role)
        if not job: return None
        cskills = {s.lower() for s in candidate.get('skills', [])}
        required = job.get('required_skills', []); preferred = job.get('preferred_skills', [])
        required_matches = [s for s in required if s.lower() in cskills]
        preferred_matches = [s for s in preferred if s.lower() in cskills]
        required_score = len(required_matches)/len(required)*50 if required else 50
        preferred_score = len(preferred_matches)/len(preferred)*15 if preferred else 15
        minimum = float(job.get('min_experience', 0))
        exp_score = min(float(candidate.get('experience_years',0))/minimum, 1)*20 if minimum else 20
        text_score = self._similarity(candidate.get('resume_text',''), job.get('description','')) * .15
        total = min(100, required_score + preferred_score + exp_score + text_score)
        return {'total_score':round(total,1), 'required_score':round(required_score,1), 'preferred_score':round(preferred_score,1),
                'experience_score':round(exp_score,1), 'text_similarity_score':round(text_score,1),
                'matched_skills':required_matches, 'missing_skills':[s for s in required if s not in required_matches],
                'preferred_matches':preferred_matches}

    def screen_candidates(self, job_role, min_score=0):
        results=[]
        for c in self.candidates():
            score=self.calculate_match_score(c,job_role)
            if score and score['total_score'] >= min_score:
                results.append({**c, 'match':score})
        return sorted(results,key=lambda x:x['match']['total_score'],reverse=True)

    def shortlist_candidate(self, candidate_id, job_role):
        c=self.get_candidate(candidate_id); score=self.calculate_match_score(c,job_role) if c else None
        if not c or not score: return None
        data=self._load(self.shortlist_file,[])
        if any(x['candidate_id']==candidate_id and x['job_role']==job_role for x in data): return next(x for x in data if x['candidate_id']==candidate_id and x['job_role']==job_role)
        entry={'candidate_id':candidate_id,'candidate_name':c['name'],'email':c['email'],'job_role':job_role,'match_score':score['total_score'],'shortlisted_at':datetime.now().isoformat(timespec='seconds')}
        data.append(entry); self._save(self.shortlist_file,data); return entry

    def schedule_interview(self,candidate_id,job_role,date,time):
        c=self.get_candidate(candidate_id)
        if not c or job_role not in self.job_roles(): return None
        try: datetime.strptime(f'{date} {time}','%Y-%m-%d %H:%M')
        except ValueError: return None
        data=self.interviews(); entry={'interview_id':f'INT-{len(data)+1:04d}','candidate_id':candidate_id,'candidate_name':c['name'],'email':c['email'],'job_role':job_role,'interview_date':date,'interview_time':time,'status':'Scheduled','created_at':datetime.now().isoformat(timespec='seconds')}
        data.append(entry); self._save(self.interview_file,data); return entry

    def create_email(self,candidate_id,email_type):
        c=self.get_candidate(candidate_id)
        if not c: return None
        templates={'shortlist':('Profile shortlisted',f"Dear {c['name']},\n\nThank you for your interest. Your profile has been shortlisted for the position. Our recruitment team will contact you regarding the next steps.\n\nRegards,\nRecruitment Team"),
                   'interview':('Interview invitation',f"Dear {c['name']},\n\nWe would like to invite you to an interview. Please reply with your availability so that we can confirm a suitable time.\n\nRegards,\nRecruitment Team"),
                   'rejection':('Application update',f"Dear {c['name']},\n\nThank you for taking the time to apply. We have decided to proceed with other applicants for this role. We appreciate your interest and wish you success.\n\nRegards,\nRecruitment Team")}
        if email_type not in templates: return None
        subject,body=templates[email_type]; entry={'to':c['email'],'candidate_id':candidate_id,'type':email_type,'subject':subject,'content':body,'created_at':datetime.now().isoformat(timespec='seconds'),'delivery':'Draft only - not sent'}
        log=self.email_log(); log.append(entry); self._save(self.email_file,log); return entry

    def analyze_job_description(self, description):
        skills=self.extract_skills(description)
        words=re.findall(r'[A-Za-z][A-Za-z+#.]{1,}',description.lower())
        return {'skills':skills,'word_count':len(words),'experience_mentions':re.findall(r'\b\d+\+?\s*(?:years?|yrs?)\b',description.lower()),'text':description}

    def analytics(self):
        candidates=self.candidates(); shortlisted=self._load(self.shortlist_file,[]); interviews=self.interviews()
        return {'total_candidates':len(candidates),'available_candidates':sum(c.get('status')=='Available' for c in candidates),'shortlisted_count':len(shortlisted),'interviews_scheduled':len(interviews),'open_positions':len(self.job_roles()),'average_experience':round(sum(float(c.get('experience_years',0)) for c in candidates)/len(candidates),1) if candidates else 0,'email_drafts':len(self.email_log())}

    def bias_audit(self):
        # The matching formula intentionally excludes names, age, gender, photos, religion and other protected traits.
        return {'status':'Designed to reduce proxy bias','included':['job-related skills','stated years of experience','resume/job-description text similarity'],'excluded':['name','email','age','gender','religion','caste','photo','marital status'],'note':'This is a basic design audit, not proof that the system is bias-free. Human review is required before hiring decisions.'}
