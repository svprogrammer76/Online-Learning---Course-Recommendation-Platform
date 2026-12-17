import unittest
from recommender import Recommender

COURSES = [
    {"id":"python", "title":"Python for Data Analysis", "description":"Learn pandas and data science", "skills":["Python","Analytics"], "tags":["data"]},
    {"id":"sql", "title":"SQL for Analytics", "description":"Query data with SQL", "skills":["SQL","Analytics"], "tags":["data"]},
    {"id":"design", "title":"Product Design Systems", "description":"Build thoughtful interfaces", "skills":["Figma","Design"], "tags":["design"]},
]
EVENTS = [{"user_id":"a", "course_id":"python"}, {"user_id":"b", "course_id":"python"},
          {"user_id":"b", "course_id":"sql"}, {"user_id":"c", "course_id":"design"}]

class RecommendationTests(unittest.TestCase):
    def setUp(self):
        self.r = Recommender(); self.r.load(COURSES, EVENTS)

    def test_load_and_cold_start_popularity(self):
        self.assertEqual(self.r.load(COURSES, EVENTS)["courses"], 3)
        self.assertEqual(self.r.user("new", 1), ["python"])

    def test_personalized_recommendations_exclude_history(self):
        items = self.r.user("a", 2)
        self.assertNotIn("python", items)
        self.assertIn("sql", items)

    def test_similar_courses_excludes_source_and_unknown_is_empty(self):
        self.assertNotIn("python", self.r.similar("python"))
        self.assertEqual(self.r.similar("missing"), [])

    def test_skill_gap_matches_missing_skills(self):
        self.assertEqual(self.r.skillgap(["Python"], ["Python", "SQL"]), ["sql"])
        self.assertEqual(self.r.skillgap(["Python", "SQL"], ["Python", "SQL"]), [])

if __name__ == "__main__": unittest.main()
