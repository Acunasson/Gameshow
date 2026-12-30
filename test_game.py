import unittest
from unittest.mock import patch

from server import Quiz, QUESTIONS
from preview import preview


class QuizTests(unittest.TestCase):
    def setUp(self):
        self.game = Quiz("http://localhost:8080")
        self.host = self.game.host
        self.a, self.b = [self.game.play(dict(action="join", name=n))["key"]
                          for n in ("A", "B")]

    def act(self, key, action="advance", **kwargs):
        data = dict(key=key, action=action, phase=self.game.phase, round=self.game.index)
        return self.game.play({**data, **kwargs})

    def test_names_and_access(self):
        for name in (" a ", " ", "s"*19):
            self.assertIn("error", self.act("", "join", name=name))
        self.assertNotIn("url", self.act(self.a))
        self.assertTrue(self.act("unknown")["guest"])
        self.assertEqual(self.game.phase, "lobby")
        self.act(self.host)
        self.assertIn("error", self.act("", "join", name="Late"))

    def test_lock_tie_and_repeated_reveal(self):
        self.act(self.host)
        self.assertEqual(self.act(self.host, "lock")["phase"], "open")
        for key in (self.a, self.b):
            self.assertIsNone(self.act(key, "vote", choice=True, seq=1)["choice"])
            self.act(key, "vote", choice=QUESTIONS[0][2], seq=2)
        self.assertEqual(self.act(self.a, "lock")["phase"], "open")
        self.assertEqual(self.act(self.host, "lock")["phase"], "locked")
        result = self.act(self.host)
        self.assertEqual(result["board"], [["A", 1], ["B", 1]])
        self.assertEqual(self.act(self.host, phase="locked")["phase"], "result")
        self.assertEqual(self.act(self.a)["score"], 1)

    @patch("server.time.monotonic")
    def test_full_game(self, clock):
        clock.return_value = 0
        for i, (_, options, correct, _) in enumerate(QUESTIONS):
            self.assertEqual(len(set(options)), 4)
            self.assertIn(correct, range(4))
            self.assertEqual(self.act(self.host)["phase"], "open")
            self.assertNotIn("correct", self.act(self.a))
            self.act(self.a, "vote", choice=(correct+1)%4, seq=1)
            self.act(self.a, "vote", choice=correct, seq=3)
            old = self.act(self.a, "vote", choice=(correct+1)%4, seq=2)
            self.assertEqual(old["choice"], correct)
            clock.return_value = self.game.deadline
            self.assertIsNone(self.act(self.b, "vote", choice=correct, seq=1)["choice"])
            self.assertEqual(self.game.phase, "locked")
            self.assertNotIn("votes", self.act(self.b))
            self.assertEqual(self.act(self.host)["votes"][correct], 1)
            self.assertEqual(self.act(self.a)["score"], i+1)
        self.assertEqual(self.act(self.host)["phase"], "final")
        self.assertEqual(self.act(self.host)["board"], [])
        self.assertTrue(self.act(self.a)["guest"])

    def test_standalone_preview(self):
        html = preview()
        self.assertNotIn("<script src=", html)
        self.assertNotIn('rel="stylesheet"', html)
        self.assertIn("window.quizDemo =", html)


if __name__ == "__main__":
    unittest.main()
