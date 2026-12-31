# Teach APEX defensive security skills

We invite ethical hackers, incident responders, engineers and researchers to improve **what APEX detects, explains and recommends**. The current release uses explicit rules. A maintainer must review and merge a change before a new build uses it. Posting an issue does not train a model or grant access to any system.

## A contribution that changes behavior

Suppose a fictional shop reports a failed backup. APEX should ask for the last successful restore point, keep the finding pending and avoid claiming that records were lost. A repeated notice should not create another finding. If a different client sends the same event ID, the two records must remain separate.

This example captures an existing behavior. For a new contribution, pick a case the current rules miss, show the gap with a test, then propose the smallest change that closes it.

### Example regression test

Save this example as `tests/test_backup_review.py` in your local branch.

```python
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source"))
from engine import Lab, RULES


class BackupReview(unittest.TestCase):
    def test_repeat_and_client_boundary(self):
        lab = Lab()
        lab.start()
        event = {"tenant": "store-a", "id": "42", "kind": "backup_failed"}
        other = {"tenant": "gym-b", "id": "42", "kind": "access_changed"}
        lab.simulate([event, event.copy(), other])

        def report(client):
            staff = lab.spaces[client].staff
            return lab.report(client, staff["Reporter"])

        self.assertEqual(report("store-a"), [("42", "backup_failed", "pending")])
        self.assertEqual(report("gym-b"), [("42", "access_changed", "pending")])
        self.assertIn("restore point", RULES["backup_failed"][2])
        self.assertIn("unconfirmed", RULES["backup_failed"][2])
        self.assertEqual(report("school-c"), [("gap", "no_telemetry", "pending")])
```

Run `python -I -B -m unittest discover -s tests` from the project root with Python 3.13 and Tkinter. Include the results in the pull request.

## Propose a skill

Open a [public proposal](https://github.com/ss8194438-alt/apex-community/issues/new) for a non-sensitive improvement or submit a pull request using this outline.

| Field | What to include |
| --- | --- |
| Skill | The decision APEX should make better |
| Evidence | Small invented events, expected client and role |
| Current result | What APEX does today and why it is incomplete |
| Expected result | Finding, uncertainty, suggested next step and when to ask a human |
| Negative case | Similar input that should not trigger the same conclusion |
| Boundaries | Missing evidence, duplicates, client separation and stop behavior |
| Verification | Test results, rule change and rollback instructions |

Good first proposals include a missing-backup warning that distinguishes late evidence from failure, an access-change review that recognizes an approved change, and reporting that explains why evidence is insufficient.

## Review and recognition

Use only fictional data and authorized offline fixtures. Keep recommendations review-only. No credentials, real logs, executable samples, external targets or automatic remediation. Use the [private reporting process](SECURITY.md) for sensitive findings. Maintainers review the evidence, false positives and permission boundaries before merging. Contributors can request credit under the [Founding Contributors Program](FOUNDERS.md).
