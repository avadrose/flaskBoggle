from unittest import TestCase
from app import app
from flask import session
from boggle import Boggle


class FlaskTests(TestCase):

    # TODO -- write tests for every view function / feature!

    def setUp(self):
        """Stuff to do before every test."""
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_homepage(self):
        """Test homepage shows and stores board in session."""
        with self.client as client:
            resp = client.get("/")

            self.assertEqual(resp.status_code, 200)
            self.assertIn(b"Boggle", resp.data)

            self.assertIn("board", session)
            self.assertEqual(len(session["board"]), 5)
            self.assertEqual(len(session["board"][0]), 5)

    def test_check_word(self):
        """Test /check-word returns JSON with valid result key."""
        with self.client as client:
            with client.session_transaction() as sess:
                sess["board"] = [
                    ["C", "A", "T", "S", "E"],
                    ["D", "O", "G", "H", "I"],
                    ["L", "M", "N", "O", "P"],
                    ["Q", "R", "S", "T", "U"],
                    ["V", "W", "X", "Y", "Z"]
                ]

            resp = client.get("/check-word", query_string={"word": "cat"})

            self.assertEqual(resp.status_code, 200)
            self.assertIn(resp.json["result"], ["ok", "not-on-board", "not-word"])

    def test_check_word_not_a_word(self):
        """Test invalid dictionary word response."""
        with self.client as client:
            with client.session_transaction() as sess:
                sess["board"] = [
                    ["C", "A", "T", "S", "E"],
                    ["D", "O", "G", "H", "I"],
                    ["L", "M", "N", "O", "P"],
                    ["Q", "R", "S", "T", "U"],
                    ["V", "W", "X", "Y", "Z"]
                ]

            resp = client.get("/check-word", query_string={"word": "asdfgh"})

            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.json["result"], "not-word")

    def test_post_score(self):
        """Test posting score updates highscore and number of plays."""
        with self.client as client:
            with client.session_transaction() as sess:
                sess["highscore"] = 5
                sess["nplays"] = 2

            resp = client.post("/post-score", json={"score": 10})

            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.json["brokeRecord"], True)

            with client.session_transaction() as sess:
                self.assertEqual(sess["highscore"], 10)
                self.assertEqual(sess["nplays"], 3)

    def test_post_score_no_new_record(self):
        """Test posting score without beating high score."""
        with self.client as client:
            with client.session_transaction() as sess:
                sess["highscore"] = 20
                sess["nplays"] = 4

            resp = client.post("/post-score", json={"score": 7})

            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.json["brokeRecord"], False)

            with client.session_transaction() as sess:
                self.assertEqual(sess["highscore"], 20)
                self.assertEqual(sess["nplays"], 5)
