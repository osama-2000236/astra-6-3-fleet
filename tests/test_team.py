import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "team.py"


class TeamManagerTests(unittest.TestCase):
    def run_team(self, *args, home=None, check=True):
        env = os.environ.copy()
        env["ASTRA_FLEET_HOME"] = str(home or self.home)
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "team", *args],
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
        )
        if check and result.returncode:
            self.fail(f"command failed: {result.args}\n{result.stdout}\n{result.stderr}")
        return result

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_provider_agnostic_add_and_identity_change(self):
        self.run_team("init")
        self.run_team(
            "add",
            "provider=claudeAgent",
            "model=claude-opus-5-5",
            "tier=heavy",
            "cost=subscription",
            "roles=review",
        )
        self.run_team("set", "claude-opus", "id=antigravity_3/gemini-4-neon", "roles=review,research")
        team = json.loads((self.home / "team.json").read_text(encoding="utf-8"))
        member = next(m for m in team["members"] if m["id"] == "antigravity_3/gemini-4-neon")
        self.assertEqual(member["provider"], "antigravity_3")
        self.assertEqual(member["model"], "gemini-4-neon")
        self.assertEqual(member["record"], {"pass": 0, "fail": 0, "escalated": 0})

    def test_free_models_are_pinned_to_maximum_effort(self):
        self.run_team("init")
        self.run_team("add", "opencode/kimi-k3.1-pro", "cost=open-weight", "tier=mid")
        team = json.loads((self.home / "team.json").read_text(encoding="utf-8"))
        member = next(m for m in team["members"] if "kimi" in m["id"])
        self.assertEqual(member["effort"], "MAX")
        self.assertEqual(self.run_team("check").stdout.strip(), "Roster is valid.")

    def test_menu_and_leader_guard(self):
        self.run_team("init")
        menu = self.run_team("menu").stdout
        self.assertIn("[x] codex/gpt-6.3-astra", menu)
        failed = self.run_team("remove", "codex/gpt-6.3-astra", check=False)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("active leader", failed.stderr)


if __name__ == "__main__":
    unittest.main()
