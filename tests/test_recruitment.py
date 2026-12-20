import tempfile, unittest
from pathlib import Path
from recruitment import RecruitmentAssistant

class RecruitmentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.app = RecruitmentAssistant(Path(self.temp.name))
        self.candidate = self.app.add_candidate('Test Candidate','test@example.com',3,'B.Tech','Python developer with SQL, Flask, REST API and AWS experience.')
    def tearDown(self): self.temp.cleanup()
    def test_skill_extraction(self):
        self.assertIn('python', self.candidate['skills'])
        self.assertIn('sql', self.candidate['skills'])
    def test_match_score(self):
        score = self.app.calculate_match_score(self.candidate,'Python Developer')
        self.assertGreater(score['total_score'], 0)
        self.assertIn('python', [s.lower() for s in score['matched_skills']])
    def test_schedule_interview(self):
        result = self.app.schedule_interview(self.candidate['candidate_id'],'Python Developer','2027-01-10','10:30')
        self.assertEqual(result['status'],'Scheduled')
    def test_email_draft(self):
        result = self.app.create_email(self.candidate['candidate_id'],'shortlist')
        self.assertIn('test@example.com', result['to'])
        self.assertEqual(result['delivery'],'Draft only - not sent')

if __name__ == '__main__': unittest.main()
