"""Exercise the trust boundary without Cloudflare credentials or remote mutations."""

import copy
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import preview_ci as ci
import publish

HEAD, BASE, BUILD = "a" * 40, "b" * 40, "c" * 40
NOW = datetime(2026, 10, 17, tzinfo=timezone.utc)


def fixture():
    run = {"id": 101, "run_attempt": 2, "workflow_id": 10, "path": ci.WORKFLOW,
           "repository": {"full_name": ci.REPO}, "head_repository": {"full_name": ci.REPO},
           "event": "pull_request", "status": "completed", "conclusion": "success",
           "created_at": "2026-10-16T12:00:00Z", "head_sha": HEAD}
    pr = {"number": 5, "state": "open", "draft": False,
          "base": {"repo": {"full_name": ci.REPO}, "ref": "main", "sha": BASE},
          "head": {"repo": {"full_name": ci.REPO}, "sha": HEAD}, "merge_commit_sha": BUILD}
    commit = {"sha": BUILD, "parents": [{"sha": BASE}, {"sha": HEAD}]}
    return run, pr, commit


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.run, self.pr, self.commit = fixture()
        self.context = ci.validate_identity(self.run, self.pr, BASE, self.commit)

    def test_only_fresh_successful_same_repo_verification_is_accepted(self):
        ci.validate_run(self.run, 10, 101, 2, NOW)
        for change in ({"run_attempt": 3}, {"workflow_id": 11}, {"path": ".github/workflows/evil.yml"},
                       {"event": "push"}, {"conclusion": "failure"}, {"status": "in_progress"},
                       {"created_at": "2026-10-01T00:00:00Z"}, {"head_repository": {"full_name": "other/repo"}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                ci.validate_run({**self.run, **change}, 10, 101, 2, NOW)

    def test_stale_closed_draft_fork_wrong_base_and_non_merge_build_are_rejected(self):
        for field, value in (("state", "closed"), ("draft", True), ("merge_commit_sha", HEAD)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                ci.validate_identity(self.run, {**self.pr, field: value}, BASE, self.commit)
        for section, key, value in (("head", "sha", BASE), ("base", "sha", HEAD),
                                    ("base", "ref", "other"), ("head", "repo", {"full_name": "fork/repo"})):
            pr = copy.deepcopy(self.pr)
            pr[section][key] = value
            with self.subTest(section=section, key=key), self.assertRaises(ValueError):
                ci.validate_identity(self.run, pr, BASE, self.commit)
        with self.assertRaisesRegex(ValueError, "base/head merge"):
            ci.validate_identity(self.run, self.pr, BASE, {**self.commit, "parents": [{"sha": HEAD}]})

    def test_all_provenance_dimensions_and_artifact_attempt_must_match(self):
        metadata = {"expired": False, "workflow_run": {"id": 101, "head_sha": HEAD}, "name": f"site-{BUILD}-2"}
        version = {"ci": self.context, "source_commit": BUILD, "dirty": False}
        ci.validate_artifact(metadata, version, self.context)
        for key, wrong in (("run_id", 102), ("run_attempt", 1), ("pr", 6), ("head_sha", BASE),
                           ("base_sha", HEAD), ("build_sha", HEAD), ("repository", "other/repo")):
            altered = copy.deepcopy(version)
            altered["ci"][key] = wrong
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "provenance"):
                ci.validate_artifact(metadata, altered, self.context)
        for altered in ({**metadata, "expired": True}, {**metadata, "name": f"site-{BUILD}-1"},
                        {**metadata, "workflow_run": {"id": 102, "head_sha": HEAD}}):
            with self.assertRaises(ValueError):
                ci.validate_artifact(altered, version, self.context)

    def archive(self, replace=None, extra=None, symlink=False):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            for name in sorted(publish.FILES):
                item = zipfile.ZipInfo(replace if replace and name == "index.html" else name)
                if symlink and name == "index.html":
                    item.create_system = 3
                    item.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(item, "data")
            if extra:
                archive.writestr(extra, "data")
        return buffer.getvalue()

    def test_zip_rejects_paths_extra_files_links_and_duplicate_entries(self):
        with tempfile.TemporaryDirectory() as temp:
            for kwargs in ({"replace": "../index.html"}, {"replace": "/index.html"},
                           {"extra": "package.json"}, {"symlink": True}, {"replace": "version.json"}):
                with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                    ci.unpack(self.archive(**kwargs), Path(temp) / "site")
            ci.unpack(self.archive(), Path(temp) / "site")
            self.assertEqual({p.name for p in (Path(temp) / "site").iterdir()}, publish.FILES)
            with self.assertRaisesRegex(ValueError, "empty"):
                ci.unpack(self.archive(), Path(temp) / "site")

    def test_archive_digest_is_checked_and_bearer_is_not_sent_to_blob(self):
        import hashlib
        from urllib.error import HTTPError
        from email.message import Message
        data = self.archive()
        headers = Message()
        headers["Location"] = "https://artifacts.blob.core.windows.net/container/signed"
        redirect = HTTPError("https://api.github.com", 302, "Found", headers, None)
        with patch.dict(os.environ, {"GH_TOKEN": "test-token"}), patch.object(ci, "build_opener") as opener, patch.object(ci, "urlopen") as fetch:
            opener.return_value.open.side_effect = redirect
            fetch.return_value.read.return_value = data
            ci.download({"id": 123, "digest": "sha256:" + hashlib.sha256(data).hexdigest()})
            self.assertNotIn("Authorization", fetch.call_args.args[0].headers)
            with self.assertRaisesRegex(ValueError, "digest"):
                ci.download({"id": 123, "digest": "sha256:wrong"})
            headers.replace_header("Location", "https://untrusted.example/download")
            with self.assertRaisesRegex(ValueError, "host"):
                ci.download({"id": 123, "digest": "sha256:wrong"})

    def test_urls_require_isolated_account_workers_dev_and_two_distinct_deployments(self):
        result = {"preview": {"name": "pr-5", "id": "preview-1", "urls": ["https://pr-5-model-observatory-preview.openai-proxy-local.workers.dev"]},
                  "deployment": {"id": "deployment-1", "urls": ["https://version-model-observatory-preview.openai-proxy-local.workers.dev"]}}
        self.assertIn("stable_url", ci.preview_urls(result, "pr-5"))
        for url in ("https://models.localgpt.net", "https://model-observatory.openai-proxy-local.workers.dev",
                    "https://other.workers.dev", "https://x.openai-proxy-local.workers.dev/path", "http://x.openai-proxy-local.workers.dev"):
            altered = copy.deepcopy(result)
            altered["preview"]["urls"] = [url]
            with self.subTest(url=url), self.assertRaises(ValueError):
                ci.preview_urls(altered, "pr-5")

    def test_upload_accepts_real_static_config_and_drops_github_credentials(self):
        from types import SimpleNamespace
        record = {"type": "preview", "version": 1, "worker_name": ci.WORKER,
                  "preview_name": "pr-5", "preview_id": "preview-1", "deployment_id": "deployment-1",
                  "preview_urls": ["https://pr-5-model-observatory-preview.openai-proxy-local.workers.dev"],
                  "deployment_urls": ["https://version-model-observatory-preview.openai-proxy-local.workers.dev"]}
        def fake_run(*args, **kwargs):
            Path(kwargs["env"]["WRANGLER_OUTPUT_FILE_PATH"]).write_text(json.dumps(record) + "\n")
            return SimpleNamespace(returncode=0, stdout="Asset upload progress\nnot pure JSON\n", stderr="")
        with patch.object(ci, "parent_exists"), patch.object(ci, "cf", return_value=None), \
                patch.dict(os.environ, {"GH_TOKEN": "unit-test", "GITHUB_TOKEN": "unit-test"}), \
                patch.object(ci.subprocess, "run", side_effect=fake_run) as run:
            published = ci.upload("pr-5", "config-regression", BUILD)
            self.assertEqual(published["deployment_id"], "deployment-1")
            env = run.call_args.kwargs["env"]
            self.assertNotIn("GH_TOKEN", env)
            self.assertNotIn("GITHUB_TOKEN", env)
            self.assertEqual(env["GITHUB_SHA"], BUILD)
            self.assertIn("preview", run.call_args.args[0])

    def test_upload_requires_one_matching_versioned_machine_record(self):
        from types import SimpleNamespace
        for records in (None, [], [{"type": "preview", "version": 2}],
                        [{"type": "preview", "version": 1}, {"type": "preview", "version": 1}],
                        [{"type": "preview", "version": 1, "worker_name": "other", "preview_name": "pr-5"}]):
            def fake_run(*args, **kwargs):
                if records is not None:
                    Path(kwargs["env"]["WRANGLER_OUTPUT_FILE_PATH"]).write_text(
                        "".join(json.dumps(record) + "\n" for record in records))
                return SimpleNamespace(returncode=0, stdout="untrusted progress", stderr="")
            with self.subTest(records=records), patch.object(ci, "parent_exists"), \
                    patch.object(ci, "cf", return_value=None), patch.object(ci.subprocess, "run", side_effect=fake_run):
                with self.assertRaises(ValueError):
                    ci.upload("pr-5", "output-contract")

    def test_upload_rejects_routes_bindings_and_non_release_asset_directory(self):
        config = json.loads((ci.ROOT / "wrangler.preview.json").read_text())
        for changed in ({**config, "routes": []}, {**config, "main": "worker.js"},
                        {**config, "previews": {"vars": {"UNEXPECTED": "binding"}}},
                        {**config, "assets": {**config["assets"], "directory": "./"}}):
            with self.subTest(config=changed), patch.object(ci, "parent_exists"), \
                    patch.object(Path, "read_text", return_value=json.dumps(changed)), \
                    patch.object(ci, "cf") as cf, patch.object(ci.subprocess, "run") as run:
                with self.assertRaisesRegex(ValueError, "static-only"):
                    ci.upload("pr-5", "config-regression")
                cf.assert_not_called()
                run.assert_not_called()

    def test_initialization_targets_only_dedicated_worker_with_checked_assets(self):
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as temp, patch.object(ci, "RECORD", Path(temp) / "record.json"), \
                patch.object(ci, "parent_exists") as parent, patch.object(ci.publish, "check") as check, \
                patch.object(ci.publish, "git", return_value=BUILD), patch.object(ci.publish, "probe") as probe, \
                patch.object(ci.subprocess, "run", return_value=SimpleNamespace(returncode=0)) as run:
            ci.initialize()
            parent.assert_called_once()
            check.assert_called_once_with(ci.SITE, BUILD)
            self.assertEqual(run.call_args.args[0][-3:], ["deploy", "--config", "wrangler.preview.json"])
            probe.assert_called_once_with("https://model-observatory-preview.openai-proxy-local.workers.dev", ci.SITE)
            self.assertEqual(json.loads(ci.RECORD.read_text())["status"], "initialized")

    def test_cleanup_requires_closed_pr_and_never_deletes_parent(self):
        with patch.object(ci, "repo_api", return_value=self.pr), patch.object(ci, "delete_preview") as delete:
            with self.assertRaisesRegex(ValueError, "closed PR"):
                ci.cleanup(5)
            delete.assert_not_called()
        with patch.object(ci, "parent_exists"), patch.object(ci.time, "sleep") as sleep, \
                patch.object(ci, "cf", side_effect=[{"id": "p"}, None, None]) as cf:
            self.assertEqual(ci.delete_preview("pr-5"), "deleted")
            self.assertEqual(cf.call_args_list[1].args, ("/previews/pr-5",))
            self.assertEqual(cf.call_args_list[1].kwargs, {"method": "DELETE"})
            sleep.assert_called_once_with(ci.DELETE_CONFIRM_DELAYS[0])
        # Deletion that lags behind the DELETE response is confirmed on a later read.
        with patch.object(ci, "parent_exists"), patch.object(ci.time, "sleep") as sleep, \
                patch.object(ci, "cf", side_effect=[{"id": "p"}, None, {"id": "p"}, {"id": "p"}, None]) as cf:
            self.assertEqual(ci.delete_preview("pr-5"), "deleted")
            self.assertEqual(cf.call_count, 5)
            self.assertEqual(sleep.call_count, 3)
        retries = len(ci.DELETE_CONFIRM_DELAYS)
        with patch.object(ci, "parent_exists"), patch.object(ci.time, "sleep") as sleep, \
                patch.object(ci, "cf", side_effect=[{"id": "p"}, None] + [{"id": "p"}] * retries) as cf:
            with self.assertRaisesRegex(ValueError, "not confirmed"):
                ci.delete_preview("pr-5")
            self.assertEqual(cf.call_count, 2 + retries)
            self.assertEqual(sleep.call_count, retries)
        with self.assertRaisesRegex(ValueError, "target"):
            ci.delete_preview(ci.WORKER)
        with patch.object(ci, "parent_exists"), patch.object(ci, "cf", side_effect=ValueError("HTTP 403")) as cf:
            with self.assertRaisesRegex(ValueError, "403"):
                ci.delete_preview("pr-5")
            self.assertEqual(cf.call_count, 1)

    def test_smoke_updates_probes_and_cleans_without_reusing_production(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(ci, "RECORD", Path(temp) / "record.json"), \
                patch.object(ci.publish, "check"), patch.object(ci.publish, "git", return_value=BUILD), \
                patch.object(ci.publish, "probe") as probe, patch.object(ci, "delete_preview", return_value="deleted") as delete, \
                patch.object(ci, "upload", side_effect=[
                    {"stable_url": "https://stable", "deployment_url": "https://first", "deployment_id": "one"},
                    {"stable_url": "https://stable", "deployment_url": "https://second", "deployment_id": "two"}]):
            ci.smoke()
            self.assertEqual(json.loads(ci.RECORD.read_text())["status"], "passed")
            self.assertEqual(probe.call_count, 5)
            self.assertEqual([c.args[0] for c in delete.call_args_list], ["permission-smoke", "permission-smoke"])

    def test_stale_after_upload_is_removed_and_never_reported_verified(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(ci, "CONTEXT", Path(temp) / "context.json"), \
                patch.object(ci, "RECORD", Path(temp) / "record.json"), patch.object(ci, "still_current", side_effect=[None, ValueError("advanced")]), \
                patch.object(ci.publish, "check"), patch.object(ci, "upload", return_value={}), \
                patch.object(ci, "delete_preview", return_value="deleted") as delete:
            ci.save(ci.CONTEXT, self.context)
            with self.assertRaisesRegex(ValueError, "advanced"):
                ci.deploy()
            self.assertEqual(json.loads(ci.RECORD.read_text())["status"], "stale-removed")
            delete.assert_called_once_with("pr-5")

    def test_build_records_ci_provenance_without_tokens(self):
        with tempfile.TemporaryDirectory() as temp:
            event = Path(temp) / "event.json"
            event.write_text(json.dumps({"number": 5, "pull_request": self.pr}))
            with patch.dict(os.environ, {"GITHUB_ACTIONS": "true", "GITHUB_SHA": BUILD, "GITHUB_REPOSITORY": ci.REPO,
                                         "GITHUB_RUN_ID": "101", "GITHUB_RUN_ATTEMPT": "2", "GITHUB_EVENT_NAME": "pull_request",
                                         "GITHUB_EVENT_PATH": str(event)}, clear=True):
                self.assertEqual(publish.ci_context(BUILD), self.context)
                with self.assertRaisesRegex(ValueError, "Checkout"):
                    publish.ci_context(HEAD)

    def api(self, pulls):
        responses = {"/actions/workflows/verify.yml": {"id": 10}, "/actions/runs/101": self.run,
                     f"/commits/{HEAD}/pulls": pulls, "/pulls/5": pulls[0] if pulls else self.pr,
                     "/branches/main": {"commit": {"sha": BASE}}, f"/commits/{BUILD}": self.commit}
        return lambda path, **_: responses[path]

    def test_pr_closed_before_resolve_is_a_skip_not_a_failure(self):
        with patch.object(ci, "datetime") as clock:
            clock.now.return_value, clock.fromisoformat = NOW, datetime.fromisoformat
            for state, draft in (("closed", False), ("open", True)):
                with self.subTest(state=state, draft=draft):
                    with patch.object(ci, "repo_api", self.api([{**self.pr, "state": state, "draft": draft}])), \
                            self.assertRaises(ci.PrClosed):
                        ci.current_context(101, 2, 5 if draft else None)
            # No PR at all for this commit is still an error, never a silent skip.
            with patch.object(ci, "repo_api", self.api([])), self.assertRaisesRegex(ValueError, "Cannot identify") as caught:
                ci.current_context(101, 2)
            self.assertNotIsInstance(caught.exception, ci.PrClosed)

    def test_pr_closed_during_deploy_removes_preview_then_skips(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(ci, "CONTEXT", Path(temp) / "context.json"), \
                patch.object(ci, "RECORD", Path(temp) / "record.json"), \
                patch.object(ci, "still_current", side_effect=[None, ci.PrClosed("PR is closed or draft")]), \
                patch.object(ci.publish, "check"), patch.object(ci, "upload", return_value={}), \
                patch.object(ci, "delete_preview", return_value="deleted") as delete:
            ci.save(ci.CONTEXT, self.context)
            with self.assertRaises(ci.PrClosed):
                ci.deploy()
            self.assertEqual(json.loads(ci.RECORD.read_text())["status"], "stale-removed")
            delete.assert_called_once_with("pr-5")

    def test_main_exits_zero_with_skip_output_only_for_closed_pr(self):
        for error, code in ((ci.PrClosed("PR is closed or draft"), None), (ValueError("PR head advanced"), 1)):
            with self.subTest(error=str(error)), tempfile.TemporaryDirectory() as temp, \
                    patch.object(ci, "EVIDENCE", Path(temp) / "evidence"), patch.object(ci, "prepare", side_effect=error), \
                    patch.object(sys, "argv", ["preview_ci.py", "prepare", "--run-id", "101", "--attempt", "2", "--pr", "5"]), \
                    patch.dict(os.environ, {"GITHUB_OUTPUT": str(Path(temp) / "out")}), patch("sys.stdout", io.StringIO()), \
                    patch("sys.stderr", io.StringIO()):
                if code is None:
                    ci.main()
                    self.assertEqual((Path(temp) / "out").read_text(), "skipped=true\nmode=skip\n")
                    self.assertFalse((Path(temp) / "evidence/failure.txt").exists())
                else:
                    with self.assertRaises(SystemExit) as caught:
                        ci.main()
                    self.assertEqual(caught.exception.code, code)
                    self.assertFalse((Path(temp) / "out").exists())

    def resolve_with(self, kind, event):
        with tempfile.TemporaryDirectory() as temp:
            path, out = Path(temp) / "event.json", Path(temp) / "out"
            path.write_text(json.dumps(event))
            env = {"GITHUB_REPOSITORY": ci.REPO, "GITHUB_REF": "refs/heads/main", "GITHUB_EVENT_NAME": kind,
                   "GITHUB_EVENT_PATH": str(path), "GITHUB_OUTPUT": str(out)}
            with patch.dict(os.environ, env):
                ci.resolve()
            return out.read_text()

    def test_release_schedule_and_manual_sweep_resolve_without_pr_target(self):
        release = {"path": ci.RELEASE_WORKFLOW, "event": "push", "head_branch": "main",
                   "head_repository": {"full_name": ci.REPO}}
        self.assertEqual(self.resolve_with("workflow_run", {"workflow_run": release}), "mode=sweep\npr=sweep\n")
        self.assertEqual(self.resolve_with("schedule", {}), "mode=sweep\npr=sweep\n")
        self.assertEqual(self.resolve_with("workflow_dispatch", {"inputs": {"operation": "sweep", "pr": ""}}),
                         "mode=sweep\npr=sweep\n")
        self.assertEqual(self.resolve_with("workflow_dispatch", {"inputs": {"operation": "cleanup", "pr": "57"}}),
                         "mode=cleanup\npr=57\n")
        for bad in ({**release, "head_branch": "feature"}, {**release, "event": "pull_request"},
                    {**release, "head_repository": {"full_name": "someone/fork"}}):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "release run"):
                self.resolve_with("workflow_run", {"workflow_run": bad})
        with self.assertRaisesRegex(ValueError, "Unexpected workflow event"):
            self.resolve_with("pull_request_target", {"action": "closed", "number": 5})

    def test_sweep_cleans_recent_closed_prs_and_comments_only_where_a_preview_existed(self):
        def pr(number, state="closed", closed="2026-10-15T00:00:00Z", repo=ci.REPO):
            return {"number": number, "state": state, "closed_at": closed, "base": {"repo": {"full_name": repo}}}
        pulls = [pr(7), pr(6), pr(5), pr(4, closed="2026-09-01T00:00:00Z"), pr(3, repo="someone/fork"),
                 pr(2, state="open", closed=None)]
        results = {"pr-7": "deleted", "pr-6": "already-absent", "pr-5": "already-absent"}
        existing = {7: [], 6: [], 5: [{"id": 55, "body": ci.MARKER + "\nold link"}]}
        calls = []

        def api(path, method="GET", data=None):
            calls.append((method, path, data))
            if path.startswith("/pulls?state=closed"):
                return pulls
            match = path.split("/issues/")[1].split("/comments")[0] if "/issues/" in path and "/comments?" in path else None
            if match:
                return [{"user": {"login": "github-actions[bot]"}, **c} for c in existing[int(match)]]
            return {}

        with tempfile.TemporaryDirectory() as temp, patch.object(ci, "RECORD", Path(temp) / "record.json"), \
                patch.object(ci, "repo_api", side_effect=api), \
                patch.object(ci, "delete_preview", side_effect=lambda name: results[name]) as delete:
            ci.sweep(now=NOW)
            record = json.loads(ci.RECORD.read_text())
        self.assertEqual([c.args[0] for c in delete.call_args_list], ["pr-7", "pr-6", "pr-5"])
        self.assertEqual(record["status"], "swept")
        self.assertEqual([c["pr"] for c in record["checked"]], [7, 6, 5])
        writes = [(m, p) for m, p, _ in calls if m != "GET"]
        # PR 7's preview was deleted: new comment. PR 5 had a stale link: updated. PR 6 never had one: silent.
        self.assertEqual(writes, [("POST", "/issues/7/comments"), ("PATCH", "/issues/comments/55")])
        self.assertTrue(all(d == {"body": ci.CLEANED} for m, _, d in calls if m != "GET"))

    def test_workflow_never_uses_pull_request_target(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/preview.yml").read_text()
        triggers = workflow.split("\npermissions:")[0]
        self.assertNotIn("\n  pull_request_target:", triggers)
        self.assertIn("workflows: [Verify static report, Deploy static preview]", triggers)
        self.assertIn("schedule:", triggers)
        self.assertIn("sweep) python scripts/preview_ci.py sweep ;;", workflow)

    def test_workflow_publishes_nothing_after_a_skip(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/preview.yml").read_text()
        self.assertIn("if: needs.resolve.outputs.mode != 'skip'", workflow)
        self.assertIn("id: prepare", workflow)
        publish_step = workflow.split("- name: Publish or clean the isolated native Preview")[1].split("- name:")[0]
        self.assertIn("if: steps.prepare.outputs.skipped != 'true'", publish_step)
        comment_step = workflow.split("- name: Update the PR link")[1].split("- name:")[0]
        self.assertIn("steps.prepare.outputs.skipped != 'true' && steps.publish.outputs.skipped != 'true'", comment_step)


if __name__ == "__main__":
    unittest.main()
