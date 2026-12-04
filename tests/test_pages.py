"""The tracker and account pages that go with the Network's relay. They are built, private, and closed while there is
no relay address; a made-up example is shown only when asked for, and labelled as one."""
import pathlib, re, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import data as D  # noqa: E402
import pages  # noqa: E402


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        subprocess.run([sys.executable, "-I", str(ROOT / "src" / "build.py"), cls.dir.name], check=True, capture_output=True)
        cls.track = (pathlib.Path(cls.dir.name) / "track.html").read_text(encoding="utf-8")
        cls.account = (pathlib.Path(cls.dir.name) / "account.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_both_pages_are_built_and_match_the_committed_copies(self):
        for name, page in (("track.html", self.track), ("account.html", self.account)):
            self.assertEqual((ROOT / name).read_text(encoding="utf-8"), page, f"{name} is out of date: rebuild with python3 -I src/build.py .")

    def test_both_are_kept_out_of_search_engines(self):
        for page in (self.track, self.account):
            self.assertIn('<meta name="robots" content="noindex">', page)

    def test_no_relay_address_or_sign_in_id_is_invented(self):
        self.assertEqual(D.RELAY_URL, "", "the relay address stays empty until the owner approves it")
        self.assertEqual(D.GOOGLE_CLIENT_ID, "")
        for page in (self.track, self.account):
            self.assertIn('data-relay=""', page)
            self.assertIn('data-google=""', page)

    def test_while_closed_the_pages_say_so_and_ask_for_nothing(self):
        self.assertIn("Tracking is not open yet", self.track)
        self.assertIn("Your account is not open yet", self.account)
        self.assertIn("else if(!RELAY){show('closed');}", self.track)
        self.assertIn("else if(!RELAY){show('closed');}", self.account)

    def test_the_example_is_made_up_and_labelled(self):
        for page in (self.track, self.account):
            self.assertIn("Made-up example.", page)
        self.assertIn("rosa@example.com", self.account)
        words = "".join(page.split("</style>")[1] for page in (self.track, self.account))       # the text and script, not the styles
        self.assertNotRegex(words, r"\$\s?\d|\d+\s?%", "no price or percentage")

    def test_the_only_outside_script_is_google_sign_in_and_only_when_it_is_switched_on(self):
        for page in (self.track, self.account):
            self.assertEqual(re.findall(r'<script src=', page), [])
        self.assertIn("if(!GOOGLE){return;}", self.account)
        self.assertNotIn("accounts.google.com", self.track)

    def test_nothing_the_server_sends_is_written_as_html(self):
        for page in (self.track, self.account):
            script = page.split("<script>")[1]
            self.assertNotIn("innerHTML", script)


if __name__ == "__main__":
    unittest.main()
