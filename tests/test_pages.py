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
        cls.directory = (pathlib.Path(cls.dir.name) / "directory.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_both_pages_are_built_and_match_the_committed_copies(self):
        for name, page in (("track.html", self.track), ("account.html", self.account), ("directory.html", self.directory)):
            self.assertEqual((ROOT / name).read_text(encoding="utf-8"), page, f"{name} is out of date: rebuild with python3 -I src/build.py .")

    def test_both_are_kept_out_of_search_engines(self):
        for page in (self.track, self.account, self.directory):
            self.assertIn('<meta name="robots" content="noindex">', page)

    def test_the_pages_use_the_networks_relay_and_its_own_google_sign_in_id(self):
        # The client ID the owner created in the IBN Gmail's Google Cloud project on 5 December 2026. Not a secret.
        self.assertEqual(D.GOOGLE_CLIENT_ID, "1068256415000-26n56p8rqt9hqe93b0e7cvk0nrmolhro.apps.googleusercontent.com")
        for page in (self.track, self.account, self.directory):
            self.assertIn('data-relay="https://ibn-relay.blueoceanlegacies.workers.dev"', page)
            self.assertIn(f'data-google="{D.GOOGLE_CLIENT_ID}"', page)

    def test_while_closed_the_pages_would_say_so_and_ask_for_nothing(self):
        self.assertIn("Tracking is not open yet", self.track)
        self.assertIn("Your account is not open yet", self.account)
        self.assertIn("else if(!RELAY){show('closed');}", self.track)
        self.assertIn("else if(!RELAY){show('closed');}", self.account)

    def test_the_example_is_made_up_and_labelled(self):
        for page in (self.track, self.account, self.directory):
            self.assertIn("Made-up example.", page)
        self.assertIn("rosa@example.com", self.account)
        words = "".join(page.split("</style>")[1] for page in (self.track, self.account, self.directory))       # the text and script, not the styles
        self.assertNotRegex(words, r"\$\s?\d|\d+\s?%", "no price or percentage")

    def test_the_only_outside_script_is_google_sign_in_and_only_when_it_is_switched_on(self):
        for page in (self.track, self.account, self.directory):
            self.assertEqual(re.findall(r'<script src=', page), [])
        self.assertIn("if(!GOOGLE){return;}", self.account)
        self.assertNotIn("accounts.google.com", self.track)

    def test_nothing_the_server_sends_is_written_as_html(self):
        for page in (self.track, self.account, self.directory):
            script = page.split("<script>")[1]
            self.assertNotIn("innerHTML", script)

    def test_a_profile_is_listed_only_with_its_own_consent_box(self):
        self.assertIn('id="p-listed"', self.account)
        self.assertIn('id="p-ok"', self.account)
        self.assertIn("if(body.listed&&!body.consent)", self.account)
        self.assertIn("I can take them down here at any time", self.account)

    def test_a_referral_needs_the_senders_agreement_and_counts_no_money(self):
        self.assertIn("if(!body.consent)", self.directory)
        self.assertIn("Nothing is counted in money", self.account)

    def test_a_members_website_link_must_be_https(self):
        self.assertIn("if(/^https:\\/\\//.test(m.site||''))", self.directory)

    def test_a_member_has_a_link_to_share_and_a_code_to_log(self):
        self.assertIn('id="my-link"', self.account)
        self.assertIn('id="my-code"', self.account)
        self.assertIn("api('/api/code',{method:'POST'", self.account)

    def test_the_directory_marks_what_came_through_a_members_link(self):
        self.assertIn("if(/^M-[A-Z0-9]{6}$/.test(PAR.get('m')||'')){ONLY=PAR.get('m');SRC='link';}", self.directory)
        self.assertIn("source:SRC", self.directory)


if __name__ == "__main__":
    unittest.main()
