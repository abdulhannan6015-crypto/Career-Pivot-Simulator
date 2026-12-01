import tempfile
import unittest
from pathlib import Path
from app import create_app
from app.careers import CAREERS, COMMON_SKILLS

class CareerPivotTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "DATABASE": str(Path(self.temp_dir.name) / "test.sqlite"),
        })
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def register(self):
        return self.client.post("/register", data={
            "name": "Test User", "email": "test@example.com", "password": "strongpass123"
        }, follow_redirects=True)

    def test_home_loads(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_register_and_dashboard(self):
        response = self.register()
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Welcome back", response.data)

    def test_duplicate_email_rejected(self):
        self.register()
        response = self.client.post("/register", data={
            "name": "Another", "email": "test@example.com", "password": "strongpass123"
        })
        self.assertIn(b"already registered", response.data)


    def test_core_computer_science_careers_added(self):
        added = [
            "Software Engineer",
            "Cybersecurity Engineer",
            "Database Engineer",
            "Network Engineer",
            "AI / Machine Learning Engineer",
            "Cloud / DevOps Engineer",
        ]
        for name in added:
            self.assertIn(name, CAREERS)
            career = CAREERS[name]
            self.assertTrue(career["skills"])
            self.assertTrue(set(career["skills"]).issubset(set(COMMON_SKILLS)))
            for field in ("responsibilities", "subjects", "tools", "soft_skills", "roadmap"):
                self.assertTrue(career[field], f"{name} is missing {field}")

    def test_skill_and_simulation_flow(self):
        self.register()
        self.client.post("/profile", data={
            "current_career": "Software Developer", "education": "BS", "experience_years": "2", "location": "Karachi"
        })
        self.client.post("/skills", data={
            "skill_name": "Python", "category": "Technical", "proficiency": "4"
        })
        response = self.client.post("/simulate", data={"target_career": "Data Analyst"}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Data Analyst", response.data)
        self.assertIn(b"Skill gaps", response.data)

if __name__ == "__main__":
    unittest.main()
