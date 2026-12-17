"""Small dependency-free hybrid course recommender used by the demo API."""
from collections import Counter, defaultdict
from math import log
import re


class Recommender:
    def __init__(self):
        self.courses = {}
        self.events = []

    def load(self, courses, events):
        self.courses = {str(c["id"]): dict(c) for c in courses if c.get("id")}
        self.events = [dict(e) for e in events if e.get("course_id") in self.courses]
        return {"ok": True, "courses": len(self.courses), "events": len(self.events)}

    @staticmethod
    def _words(course):
        text = " ".join([str(course.get("title", "")), str(course.get("description", "")),
                         " ".join(course.get("tags", [])), " ".join(course.get("skills", []))]).lower()
        return set(re.findall(r"[a-z0-9+#.]+", text))

    def _similarity(self, a, b):
        wa, wb = self._words(a), self._words(b)
        return len(wa & wb) / max(1, len(wa | wb))

    def _popular(self):
        counts = Counter(e["course_id"] for e in self.events)
        return sorted(self.courses, key=lambda cid: (counts[cid], self.courses[cid].get("rating", 0)), reverse=True)

    def user(self, user_id, k=8):
        events = [e for e in self.events if str(e.get("user_id")) == str(user_id)]
        history = {e["course_id"] for e in events}
        if not history:
            return self._popular()[:k]
        # Collaborative signal: users who interacted with the same courses inform candidates.
        peers = {str(e.get("user_id")) for e in self.events if e["course_id"] in history}
        scores = defaultdict(float)
        for e in self.events:
            cid = e["course_id"]
            if cid in history:
                continue
            if str(e.get("user_id")) in peers:
                scores[cid] += 2.0
        # Content signal from courses the learner has viewed, enrolled in, or completed.
        seeds = [self.courses[cid] for cid in history]
        for cid, course in self.courses.items():
            if cid not in history:
                scores[cid] += 2.5 * max((self._similarity(course, seed) for seed in seeds), default=0)
        popular = self._popular()
        for rank, cid in enumerate(popular):
            if cid not in history:
                scores[cid] += 0.05 / (rank + 1)
        return sorted(scores, key=scores.get, reverse=True)[:k]

    def similar(self, course_id, k=8):
        source = self.courses.get(str(course_id))
        if not source:
            return []
        return [cid for cid, c in sorted(self.courses.items(), key=lambda pair: self._similarity(source, pair[1]), reverse=True)
                if cid != str(course_id)][:k]

    def skillgap(self, user_skills, target_skills, k=8):
        missing = {s.lower() for s in target_skills} - {s.lower() for s in user_skills}
        if not missing:
            return []
        popularity = Counter(e["course_id"] for e in self.events)
        matches = [(cid, sum(s.lower() in missing for s in c.get("skills", [])), popularity[cid])
                   for cid, c in self.courses.items()]
        return [cid for cid, count, _ in sorted(matches, key=lambda x: (x[1], x[2]), reverse=True) if count][:k]
