"""Source policy guards for dispatch/publication boundaries, without YAML deps."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


def jobs(text):
    source = text.split("\njobs:\n", 1)[1]
    found = list(re.finditer(r"^  ([a-z][a-z-]*):\n", source, re.M))
    return {match.group(1): source[match.end():found[index + 1].start() if index + 1 < len(found) else len(source)]
            for index, match in enumerate(found)}


class ReleaseWorkflowPolicyTests(unittest.TestCase):
    def setUp(self):
        self.release = (ROOT / ".github/workflows/release.yml").read_text()
        self.proposal = (ROOT / ".github/workflows/release-proposal.yml").read_text()

    def test_publication_can_only_start_from_explicit_manual_choice(self):
        trigger = self.release.split("\npermissions:", 1)[0]
        self.assertIn("\n  workflow_dispatch:", trigger)
        self.assertNotIn("\n  push:", trigger)
        self.assertNotIn("pull_request", trigger)
        self.assertIn("default: prepare", trigger)
        sections = jobs(self.release)
        self.assertEqual(set(sections), {"qualify", "prepare", "publish"})
        self.assertIn("if: inputs.operation == 'publish'", sections["publish"])
        self.assertIn("needs: prepare", sections["publish"])
        self.assertIn("if: inputs.operation != 'qualify'", sections["prepare"])

    def test_mutation_permissions_are_split_from_read_only_preparation(self):
        sections = jobs(self.release)
        self.assertIn("contents: read", sections["prepare"])
        self.assertIn("actions: read", sections["prepare"])
        self.assertNotIn("contents: write", sections["prepare"])
        self.assertNotIn("actions: write", sections["prepare"])
        self.assertIn("actions: write", sections["qualify"])
        self.assertNotIn("contents: write", sections["qualify"])
        self.assertIn("contents: write", sections["publish"])
        self.assertNotIn("id-token: write", self.release)

    def test_approval_is_read_from_event_into_private_file_not_echoed_env(self):
        publish = jobs(self.release)["publish"]
        self.assertIn("GITHUB_EVENT_PATH", publish)
        self.assertIn("os.O_EXCL, 0o600", publish)
        self.assertNotIn("${{ inputs.approval_json }}", publish)
        self.assertNotIn("${{ inputs.confirmation }}", publish)
        self.assertIn("'--approval', str(path), '--confirm'", publish)
        self.assertIn("$RUNNER_TEMP/publish-plan", publish)

    def test_owner_inputs_never_become_unquoted_shell_source(self):
        for source in (self.release, self.proposal):
            for run in re.split(r"^\s+run:\s*\|\n", source, flags=re.M)[1:]:
                # A run block ends when indentation drops back to the step key.
                lines = []
                for line in run.splitlines():
                    if line.strip() and not line.startswith("          "):
                        break
                    lines.append(line)
                self.assertNotIn("${{ inputs.", "\n".join(lines))

    def test_both_reauditing_jobs_use_pinned_tools_and_exact_source(self):
        sections = jobs(self.release)
        for name in ("prepare", "publish"):
            self.assertIn("go-version: '1.27.4'", sections[name])
            self.assertIn("python-version: '3.12'", sections[name])
            self.assertIn("go mod download", sections[name])
            self.assertIn("ref: ${{", sections[name])
        for source in (self.release, self.proposal):
            uses = re.findall(r"uses: ([^\s]+)", source)
            self.assertTrue(uses)
            self.assertTrue(all(re.fullmatch(r"[^@]+@[0-9a-f]{40}", action) for action in uses))

    def test_main_push_only_creates_reviewable_proposals_never_publishes(self):
        self.assertIn("branches: [main]", self.proposal)
        self.assertNotIn("pull_request:", self.proposal)
        self.assertEqual(set(jobs(self.proposal)), {"propose"})
        self.assertIn("scripts/release_proposal.py", self.proposal)
        self.assertNotIn("release_publisher.py", self.proposal)
        self.assertNotIn("secrets.", self.proposal)
        self.assertNotIn("gh release", self.proposal)


if __name__ == "__main__":
    unittest.main()
