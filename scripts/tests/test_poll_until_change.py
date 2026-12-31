"""Unit tests for scripts/poll-until-change.py (stdlib unittest, recorded fixtures, no network).

Run: python3 -m unittest discover -s scripts/tests
"""

from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import os
import re
import tempfile
import unittest
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
_spec = importlib.util.spec_from_file_location("poll_until_change", HERE.parent / "poll-until-change.py")
poll = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(poll)

TOKEN = "fake-token-value-123"
ROLE_DOC = HERE.parent.parent / "shared" / "role-markers.md"
DEV = "<!-- pw-role: developer -->\n"
REV = "<!-- pw-role: reviewer -->\n"
LEGACY = "<!-- claude-review -->\n"


def fixture(host: str, name: str):
    return json.loads((FIXTURES / host / f"{name}.json").read_text())


class FakeTransport:
    """Routes `GET <api>/<path>` to JSON bodies. A route is a body, a list of pages
    (`paged=True`), a Response, or a callable returning one of those.

    With a `clock` and `latency`, each request advances the clock by `latency`, or
    by `timeout` and then times out (like a socket timeout) when `latency` exceeds it."""

    def __init__(self, api_base: str, routes: dict, clock=None, latency: float = 0.0):
        self.api_base = api_base
        self.routes = routes
        self.calls = []
        self.timeouts = []
        self.clock = clock
        self.latency = latency

    def __call__(self, method, url, headers, timeout):
        self.calls.append((method, url, dict(headers)))
        self.timeouts.append(timeout)
        if self.clock and self.latency:
            if self.latency > timeout:
                self.clock.t += timeout
                raise poll.TransientError(f"GET {url}: timed out")
            self.clock.t += self.latency
        parsed = urllib.parse.urlsplit(url)
        path = urllib.parse.unquote(parsed.path)[len(urllib.parse.urlsplit(self.api_base).path):]
        query = dict(urllib.parse.parse_qsl(parsed.query))
        if path not in self.routes:
            return poll.Response(404, {}, b'{"message":"404 Not found"}')
        route = self.routes[path]
        if callable(route):
            route = route()
        if isinstance(route, poll.Response):
            return route
        if isinstance(route, Paged):
            page = int(query.get("page", 1))
            body = route.pages[page - 1] if page <= len(route.pages) else []
            return poll.Response(200, {}, json.dumps(body).encode())
        return poll.Response(200, {}, json.dumps(route).encode())


class Paged:
    def __init__(self, *pages):
        self.pages = list(pages)


class Sequenced:
    """Returns successive values per call; the last repeats."""

    def __init__(self, *values):
        self.values = list(values)
        self.n = 0

    def __call__(self):
        value = self.values[min(self.n, len(self.values) - 1)]
        self.n += 1
        return value


class FakeClock:
    def __init__(self):
        self.t = 1000.0
        self.sleeps = []

    def now(self):
        return self.t

    def sleep(self, s):
        self.sleeps.append(s)
        self.t += s


def unauthorized():
    return poll.Response(401, {}, b'{"message":"401 Unauthorized"}')


GL_API = "https://gitlab.example.test/api/v4"
GL_MR = "/projects/grp/repo/merge_requests/12"


def gitlab_routes(**overrides):
    routes = {
        GL_MR: fixture("gitlab", "mr"),
        f"{GL_MR}/discussions": Paged(fixture("gitlab", "discussions")),
        f"{GL_MR}/pipelines": fixture("gitlab", "pipelines_running"),
    }
    routes.update(overrides)
    return routes


class Harness:
    def __init__(self, routes, api=GL_API, environ=None, latency=0.0):
        self.clock = FakeClock()
        self.transport = FakeTransport(api, routes, self.clock, latency)
        self.stdout = []
        self.environ = {"API_TOKEN_ENV_VAR": TOKEN} if environ is None else environ

    def run(self, *argv):
        deps = poll.Deps(self.transport, self.environ, self.clock.now, self.clock.sleep, self.stdout.append)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = poll.run(list(argv), deps)
        self.stderr = err.getvalue()
        self.result = json.loads(self.stdout[-1]) if self.stdout else None
        self.elapsed = self.clock.t - FakeClock().t
        return code


def gl_args(*extra, watch="pipeline", crs=("grp/repo:12",)):
    args = ["--host", "gitlab", "--watch", watch, "--api-base", GL_API, "--token-env", "API_TOKEN_ENV_VAR"]
    for cr in crs:
        args += ["--cr", cr]
    return args + list(extra)


# ── GET-only guard ───────────────────────────────────────────────────────────


class GetOnlyGuardTest(unittest.TestCase):
    def test_request_refuses_every_non_get_method_before_any_io(self):
        transport = FakeTransport(GL_API, {})
        for method in ("POST", "PUT", "PATCH", "DELETE", "HEAD", "get"):
            with self.subTest(method=method), self.assertRaises(poll.NonGetRequestError):
                poll.request(transport, method, f"{GL_API}/user", {})
        self.assertEqual(transport.calls, [])

    def test_network_transport_refuses_non_get(self):
        with self.assertRaises(poll.NonGetRequestError):
            poll.urllib_transport("POST", "http://127.0.0.1:9/never", {}, 1)

    def test_a_full_watch_issues_only_get_requests(self):
        h = Harness(gitlab_routes())
        h.run(*gl_args("--ignore-role", "developer", watch="cr-activity"))
        self.assertTrue(h.transport.calls)
        self.assertEqual({c[0] for c in h.transport.calls}, {"GET"})


# ── --cr / --fingerprint parsing ─────────────────────────────────────────────


class ParsingTest(unittest.TestCase):
    def test_cr_splits_on_the_last_colon(self):
        self.assertEqual(poll.parse_cr("grp/sub/repo:12"), poll.Target("grp/sub/repo", 12))
        self.assertEqual(poll.parse_cr("weird:name:7"), poll.Target("weird:name", 7))
        self.assertEqual(poll.parse_cr("42:3"), poll.Target("42", 3))

    def test_cr_rejects_malformed_entries(self):
        for bad in ("repo", "repo:", ":5", "repo:abc", "repo:0", "repo:-1"):
            with self.subTest(bad=bad), self.assertRaises(poll.UsageError):
                poll.parse_cr(bad)

    def test_fingerprint_accepts_comma_lists_and_repeats(self):
        fp = poll.parse_fingerprint(["a/b:1=0123456789abcdef,c/d:2=fedcba9876543210", "e:f:3=00000000000000ff"])
        self.assertEqual(fp, {"a/b:1": "0123456789abcdef", "c/d:2": "fedcba9876543210", "e:f:3": "00000000000000ff"})
        with self.assertRaises(poll.UsageError):
            poll.parse_fingerprint(["a/b:1=nothex"])

    def test_bad_arguments_exit_4(self):
        cases = {
            "bad --cr": gl_args(crs=("repo",)),
            "unknown host": ["--host", "bitbucket", "--watch", "pipeline", "--api-base", GL_API, "--cr", "a/b:1",
                             "--token-env", "API_TOKEN_ENV_VAR"],
            "max-wait over limit": gl_args("--max-wait", "600"),
            "missing required arg": ["--host", "gitlab"],
            "token value instead of name": gl_args()[:-4] + ["--token-env", "glpat-xyz.abc", "--cr", "grp/repo:12"],
            "bad api base": gl_args("--api-base", "gitlab.example.test"),
            "unknown project": gl_args(crs=("grp/missing:1",)),
            "role without cr-activity": gl_args("--ignore-role", "developer"),
            "unknown role": gl_args("--ignore-role", "tester", watch="cr-activity"),
            "removed --ignore-self": gl_args("--ignore-self", watch="cr-activity"),
        }
        for name, argv in cases.items():
            with self.subTest(name):
                h = Harness(gitlab_routes())
                self.assertEqual(h.run(*argv), poll.EXIT_USAGE)
                self.assertEqual(h.result["outcome"], "usage-error")

    def test_missing_token_exits_4_and_env_file_is_a_fallback(self):
        h = Harness(gitlab_routes(), environ={})
        self.assertEqual(h.run(*gl_args()), poll.EXIT_USAGE)
        with tempfile.TemporaryDirectory() as tmp:
            env = os.path.join(tmp, ".env")
            Path(env).write_text(f"# c\nOTHER=x\nexport API_TOKEN_ENV_VAR='{TOKEN}'\n")
            h = Harness(gitlab_routes(), environ={})
            self.assertEqual(h.run(*gl_args("--env-file", env)), poll.EXIT_CHANGED)
            self.assertEqual(h.transport.calls[0][2]["PRIVATE-TOKEN"], TOKEN)


# ── Pure fingerprint functions, per host ─────────────────────────────────────


def fp(obs):
    return poll.digest(obs.material)


T0, T1, T2 = "2026-10-05T10:00:00Z", "2026-10-05T11:00:00Z", "2026-10-05T12:00:00Z"
HOSTS = ("gitlab", "github", "gitea")
# The logins of (developer session, reviewer session, person).
ACCOUNTS = {"one account": ("agent", "agent", "agent"), "two accounts": ("dev-bot", "review-bot", "human")}


def note(id_, body, login="someone", at=T0, edited=None, **extra):
    return {"id": id_, "body": body, "user": {"login": login}, "author": {"username": login},
            "created_at": at, "updated_at": edited or at, **extra}


def observe(host, role=None, inline=(), general=(), reviews=(), **cr):
    """The activity observation of one CR holding these comments, in the host's own shapes."""
    pr = {"state": "open", "merged": False, "head": {"sha": "aaaa"}, **cr}
    if host == "gitlab":
        mr = {"state": "opened", "sha": "aaaa", **cr}
        discussions = [{"id": "t", "notes": list(inline)}] + [{"id": n["id"], "notes": [n]} for n in general]
        return poll.gitlab_activity_observation(mr, discussions, role)
    if host == "github":
        return poll.github_activity_observation(pr, list(inline), list(reviews), list(general), role)
    return poll.gitea_activity_observation(pr, list(reviews), list(inline), list(general), role)


def resolved(host, comment, by="someone"):
    """The comment as the host returns it once its thread is resolved. No timestamp moves on Gitea."""
    return dict(comment, resolved=True) if host == "gitlab" else dict(comment, resolver={"login": by})


class RoleRuleTest(unittest.TestCase):
    """Which comments count, on every host, with one account and with two."""

    def each(self):
        for host in HOSTS:
            for name, logins in ACCOUNTS.items():
                with self.subTest(host=host, accounts=name):
                    yield (host, *logins)

    def assertCounts(self, host, role, **comments):
        self.assertNotEqual(fp(observe(host, role, **comments)), fp(observe(host, role)))

    def assertDoesNotCount(self, host, role, **comments):
        self.assertEqual(fp(observe(host, role, **comments)), fp(observe(host, role)))

    def test_the_own_role_is_ignored_and_every_other_comment_counts(self):
        for host, dev, rev, person in self.each():
            for where in ("inline", "general"):
                mine = {"developer": note(1, DEV + "done", dev), "reviewer": note(2, REV + "finding", rev)}
                for role, other in (("developer", "reviewer"), ("reviewer", "developer")):
                    self.assertDoesNotCount(host, role, **{where: [mine[role]]})
                    self.assertCounts(host, role, **{where: [mine[other]]})
                    self.assertCounts(host, role, **{where: [note(3, "please fix", person)]})
                    self.assertCounts(host, role, **{where: [note(4, "<!-- other-bot -->\ncoverage", "ci-bot")]})
                self.assertCounts(host, None, **{where: [mine["developer"]]})

    def test_an_old_summary_is_the_reviewers_own(self):
        for host, dev, rev, person in self.each():
            summary = [note(1, LEGACY + "## Code Review", rev)]
            self.assertDoesNotCount(host, "reviewer", general=summary)
            self.assertCounts(host, "developer", general=summary)

    def test_only_the_start_of_a_comment_is_checked(self):
        for host, dev, rev, person in self.each():
            for body in ("> " + DEV + "> done\n\nstill broken", "> " + LEGACY, "see " + REV):
                for role in ("developer", "reviewer"):
                    self.assertCounts(host, role, general=[note(1, body, person)])

    def test_a_comment_without_text_does_not_count(self):
        for host, dev, rev, person in self.each():
            for body in (None, "", "  \n "):
                self.assertDoesNotCount(host, "developer", general=[note(1, body, rev)])
            self.assertDoesNotCount(host, "developer", general=[{"id": 2, "created_at": T0}])

    def test_an_edit_counts_but_not_of_the_own_comment(self):
        for host, dev, rev, person in self.each():
            for body, changes in ((REV + "finding", True), (DEV + "done", False)):
                before = observe(host, "developer", inline=[note(1, body, rev)])
                after = observe(host, "developer", inline=[note(1, body, rev, edited=T2)])
                self.assertEqual(fp(before) != fp(after), changes)

    def test_a_comment_dated_before_the_newest_one_still_counts(self):
        for host, dev, rev, person in self.each():
            newest = note(2, "newest", person, at=T2)
            drafted = note(1, "drafted earlier", person, at=T0)
            before = observe(host, "developer", inline=[newest])
            after = observe(host, "developer", inline=[drafted, newest])
            self.assertEqual(before.summary["latest_activity"], after.summary["latest_activity"])
            self.assertNotEqual(fp(before), fp(after))

    def test_order_and_repeats_do_not_matter(self):
        for host, dev, rev, person in self.each():
            a, b = note(1, "a", person), note(2, "b", person, at=T1)
            self.assertEqual(fp(observe(host, "developer", general=[a, b])),
                             fp(observe(host, "developer", general=[b, a, b])))

    def test_head_and_state_change_the_fingerprint(self):
        for host, dev, rev, person in self.each():
            base = fp(observe(host, "reviewer"))
            pushed = {"sha": "ffff"} if host == "gitlab" else {"head": {"sha": "ffff"}}
            merged = {"state": "merged"} if host == "gitlab" else {"state": "closed", "merged": True}
            self.assertNotEqual(fp(observe(host, "reviewer", **pushed)), base)
            self.assertEqual(observe(host, "reviewer", **merged).summary["state"], "merged")

    def test_resolving_a_thread_is_noticed_whoever_resolves_it(self):
        for host, dev, rev, person in self.each():
            if host == "github":  # the REST API does not report it
                continue
            thread = [note(1, REV + "finding", rev), note(2, DEV + "done", dev, at=T1)]
            done = [resolved(host, thread[0], by=dev), thread[1]]
            if host == "gitlab":
                done = [resolved(host, n, by=dev) for n in thread]
            self.assertNotEqual(fp(observe(host, "developer", inline=thread)),
                                fp(observe(host, "developer", inline=done)))

    def test_resolving_a_thread_without_a_comment_that_counts_is_not_noticed(self):
        for host, dev, rev, person in self.each():
            own = note(1, DEV + "note to self", dev)
            self.assertEqual(fp(observe(host, "developer", inline=[own])),
                             fp(observe(host, "developer", inline=[resolved(host, own)])))

    def test_gitlab_system_notes_never_count(self):
        for role in ("developer", "reviewer", None):
            self.assertDoesNotCount("gitlab", role, general=[note(1, "requested review from @x", system=True)])

    def test_a_draft_review_and_its_comments_do_not_count_until_submitted(self):
        for host in ("github", "gitea"):
            with self.subTest(host=host):
                draft = {"id": 9, "body": "unfinished", "state": "PENDING", "user": {"login": "agent"},
                         "submitted_at": T0 if host == "gitea" else None}
                inline = [note(1, "draft inline", "agent", pull_request_review_id=9)]
                pending = observe(host, "developer", reviews=[draft], inline=inline)
                self.assertEqual(fp(pending), fp(observe(host, "developer")))
                self.assertIsNone(pending.summary["latest_activity"])
                # Submitted without a text: only the inline comment counts.
                submitted = observe(host, "developer", reviews=[dict(draft, state="COMMENT", body="")], inline=inline)
                self.assertNotEqual(fp(submitted), fp(pending))
                self.assertNotEqual(fp(observe(host, "developer", reviews=[dict(draft, state="COMMENT")])),
                                    fp(observe(host, "developer")))


class GitLabReplyTouchTest(unittest.TestCase):
    """GitLab moves a general comment's edit time when the first reply turns it into a thread."""

    def observe(self, *notes):
        return poll.gitlab_activity_observation({"state": "opened", "sha": "a"}, [{"notes": list(notes)}], "developer")

    def note(self, note_id, body, created, updated=None, **extra):
        return {"id": note_id, "body": body, "created_at": created, "updated_at": updated or created, **extra}

    def test_the_own_first_reply_does_not_end_the_wait(self):
        asked = self.note(1, "please fix", "2026-01-01T10:00:00.000Z")
        reply = self.note(2, DEV + "done", "2026-01-01T10:05:00.000Z")
        touched = dict(asked, updated_at="2026-01-01T10:05:00.138Z")
        self.assertEqual(fp(self.observe(touched, reply)), fp(self.observe(asked)))

    def test_a_later_edit_and_an_edit_of_an_inline_comment_still_count(self):
        reply = self.note(2, DEV + "done", "2026-01-01T10:05:00.000Z")
        for extra, edited in (({}, "2026-01-01T10:09:00.000Z"),
                              ({"position": {"new_line": 3}}, "2026-01-01T10:05:00.138Z")):
            asked = self.note(1, "please fix", "2026-01-01T10:00:00.000Z", **extra)
            self.assertNotEqual(fp(self.observe(dict(asked, updated_at=edited), reply)), fp(self.observe(asked)))


    def test_an_unreadable_time_is_left_to_the_caller(self):
        self.observe(self.note(1, "please fix", "soon"), self.note(2, DEV + "done", "soon"))


class RoleMarkerModuleTest(unittest.TestCase):
    def test_the_script_uses_the_markers_of_the_shared_module(self):
        text = ROLE_DOC.read_text()
        rows = dict(re.findall(r"^\| `(pw-[a-z-]+)` \| `(<!-- [^`]*-->)` \|", text, re.M))
        self.assertEqual(rows, {"pw-development": poll.ROLE_MARKERS["developer"][0],
                                "pw-code-review": poll.ROLE_MARKERS["reviewer"][0]})
        self.assertEqual(poll.ROLE_MARKERS["developer"][1:], ())
        for older in poll.ROLE_MARKERS["reviewer"][1:]:
            self.assertIn(f"`{older}`", text)


class TimestampTest(unittest.TestCase):
    def test_mixed_precision_and_offsets_compare_correctly(self):
        a = poll.parse_ts("2026-10-05T12:00:00Z")
        b = poll.parse_ts("2026-10-05T12:00:00.5Z")
        c = poll.parse_ts("2026-10-05T14:00:00.123456789+02:00")
        self.assertLess(a, b)
        self.assertLess(c, b)
        self.assertIsNone(poll.parse_ts(None))
        with self.assertRaises(ValueError):
            poll.parse_ts("yesterday")


# ── Exit code values ─────────────────────────────────────────────────────────


class ExitCodeTest(unittest.TestCase):
    def test_no_exit_code_collides_with_a_python_failure(self):
        """Python exits 1 on an uncaught error and 2 on a script it cannot open."""
        codes = {name: value for name, value in vars(poll).items() if name.startswith("EXIT_")}
        self.assertTrue(codes)
        self.assertFalse({1, 2} & set(codes.values()), codes)


# ── Watch loop: exit codes via the injected transport and clock ──────────────


class WatchLoopTest(unittest.TestCase):
    def baseline(self, watch="pipeline", routes=None, crs=("grp/repo:12",)):
        h = Harness(routes or gitlab_routes())
        self.assertEqual(h.run(*gl_args(*self.role(watch), watch=watch, crs=crs)), poll.EXIT_CHANGED)
        return h.result["fingerprint"]

    @staticmethod
    def role(watch):
        return ("--ignore-role", "developer") if watch == "cr-activity" else ()

    def test_no_fingerprint_reports_current_state_at_once(self):
        h = Harness(gitlab_routes())
        self.assertEqual(h.run(*gl_args()), poll.EXIT_CHANGED)
        self.assertEqual(h.result["changed"], ["grp/repo:12"])
        self.assertEqual(h.result["targets"]["grp/repo:12"]["summary"]["status"], "running")
        self.assertEqual(h.clock.sleeps, [])

    def test_pipeline_finishing_wakes_with_the_changed_target(self):
        prev = self.baseline()
        pipes = Sequenced(fixture("gitlab", "pipelines_running"), fixture("gitlab", "pipelines_running"),
                          fixture("gitlab", "pipelines_success"))
        h = Harness(gitlab_routes(**{f"{GL_MR}/pipelines": pipes}))
        self.assertEqual(h.run(*gl_args("--fingerprint", prev)), poll.EXIT_CHANGED)
        self.assertEqual(h.result["outcome"], "changed")
        self.assertEqual(h.result["changed"], ["grp/repo:12"])
        self.assertTrue(h.result["targets"]["grp/repo:12"]["summary"]["terminal"])
        self.assertNotEqual(h.result["fingerprint"], prev)
        self.assertEqual(h.clock.sleeps, [60, 90])

    def test_unchanged_state_ends_the_chunk_within_max_wait_with_backoff(self):
        prev = self.baseline()
        h = Harness(gitlab_routes())
        self.assertEqual(h.run(*gl_args("--fingerprint", prev)), poll.EXIT_MAX_WAIT)
        self.assertEqual(h.result["outcome"], "max-wait")
        self.assertEqual(h.result["fingerprint"], prev)  # resume from the same fingerprint
        self.assertEqual(h.clock.sleeps[:4], [60, 90, 135, 202.5])
        self.assertLessEqual(sum(h.clock.sleeps), poll.MAX_WAIT_LIMIT)
        self.assertLessEqual(h.result["elapsed_s"], poll.MAX_WAIT_LIMIT)

    def test_backoff_caps_and_interval_option(self):
        prev = self.baseline()
        h = Harness(gitlab_routes())
        self.assertEqual(h.run(*gl_args("--fingerprint", prev, "--interval", "200", "--max-interval", "250")),
                         poll.EXIT_MAX_WAIT)
        self.assertEqual(h.clock.sleeps, [200, 250, 90])

    def test_cr_activity_default_interval_is_90(self):
        prev = self.baseline(watch="cr-activity")
        h = Harness(gitlab_routes())
        h.run(*gl_args("--ignore-role", "developer", "--fingerprint", prev, "--max-wait", "100", watch="cr-activity"))
        self.assertEqual(h.clock.sleeps, [90, 10])

    def test_own_reply_keeps_waiting_and_reviewer_comment_wakes(self):
        prev = self.baseline(watch="cr-activity")
        args = gl_args("--ignore-role", "developer", "--fingerprint", prev, watch="cr-activity")
        own = fixture("gitlab", "discussions") + [{"id": "d3", "notes": [note(103, DEV + "done", "agent", at=T2)]}]
        h = Harness(gitlab_routes(**{f"{GL_MR}/discussions": Paged(own)}))
        self.assertEqual(h.run(*args), poll.EXIT_MAX_WAIT)

        finding = own + [{"id": "d4", "notes": [note(104, REV + "finding", "agent", at=T2)]}]
        h = Harness(gitlab_routes(**{f"{GL_MR}/discussions": Sequenced(Paged(own), Paged(finding))}))
        self.assertEqual(h.run(*args), poll.EXIT_CHANGED)
        self.assertEqual(h.result["changed"], ["grp/repo:12"])

    def test_discussions_are_read_across_all_pages(self):
        page1 = [{"id": f"x{i}", "notes": [note(i, "old", at=T0)]} for i in range(100)]
        page2 = [{"id": "late", "notes": [note(100, "new", at="2026-10-06T09:00:00Z")]}]
        h = Harness(gitlab_routes(**{f"{GL_MR}/discussions": Paged(page1, page2)}))
        h.run(*gl_args("--ignore-role", "developer", watch="cr-activity"))
        self.assertEqual(h.result["targets"]["grp/repo:12"]["summary"]["latest_activity"], "2026-10-06T09:00:00.000000Z")

    def test_no_account_is_looked_up_and_a_rejected_token_exits_3(self):
        h = Harness(gitlab_routes(**{GL_MR: unauthorized()}))
        self.assertEqual(h.run(*gl_args("--ignore-role", "reviewer", watch="cr-activity")), poll.EXIT_AUTH)
        self.assertEqual(len(h.transport.calls), poll.DEFAULT_MAX_AUTH_FAILURES)
        self.assertFalse([c for c in h.transport.calls if c[1].endswith("/user")])

    def test_multi_cr_reports_only_the_changed_one(self):
        other = "/projects/grp/other/merge_requests/3"
        routes = gitlab_routes(**{other: fixture("gitlab", "mr"), f"{other}/discussions": Paged(fixture("gitlab", "discussions"))})
        crs = ("grp/repo:12", "grp/other:3")
        prev = self.baseline(watch="cr-activity", routes=routes, crs=crs)
        routes[other] = Sequenced(fixture("gitlab", "mr"), dict(fixture("gitlab", "mr"), sha="ffff"))
        h = Harness(routes)
        self.assertEqual(h.run(*gl_args("--ignore-role", "developer", "--fingerprint", prev, watch="cr-activity", crs=crs)),
                         poll.EXIT_CHANGED)
        self.assertEqual(h.result["changed"], ["grp/other:3"])
        self.assertEqual(set(h.result["targets"]), set(crs))

    def test_target_missing_from_fingerprint_is_reported_at_once(self):
        prev = self.baseline()
        h = Harness(gitlab_routes(**{"/projects/grp/other/merge_requests/3/pipelines": fixture("gitlab", "pipelines_success")}))
        self.assertEqual(h.run(*gl_args("--fingerprint", prev, crs=("grp/repo:12", "grp/other:3"))), poll.EXIT_CHANGED)
        self.assertEqual(h.result["changed"], ["grp/other:3"])

    def test_transient_401_keeps_waiting_and_is_logged(self):
        prev = self.baseline()
        pipes = Sequenced(unauthorized(), fixture("gitlab", "pipelines_running"), unauthorized(),
                          fixture("gitlab", "pipelines_running"))
        h = Harness(gitlab_routes(**{f"{GL_MR}/pipelines": pipes}))
        self.assertEqual(h.run(*gl_args("--fingerprint", prev)), poll.EXIT_MAX_WAIT)
        self.assertEqual(h.stderr.count("authentication rejected"), 2)
        self.assertIn("HTTP 401", h.stderr)

    def test_5xx_and_network_errors_keep_waiting_and_are_logged(self):
        prev = self.baseline()

        def network_down():
            raise poll.TransientError("GET x: connection refused")

        pipes = Sequenced(poll.Response(502, {}, b"bad gateway"), poll.Response(200, {}, b"<html>"),
                          fixture("gitlab", "pipelines_success"))
        transport_routes = gitlab_routes(**{f"{GL_MR}/pipelines": pipes})
        h = Harness(transport_routes)
        self.assertEqual(h.run(*gl_args("--fingerprint", prev)), poll.EXIT_CHANGED)
        self.assertIn("HTTP 502", h.stderr)
        self.assertIn("not JSON", h.stderr)

        h = Harness(gitlab_routes(**{f"{GL_MR}/pipelines": network_down}))
        self.assertEqual(h.run(*gl_args("--fingerprint", prev, "--max-wait", "60")), poll.EXIT_MAX_WAIT)
        self.assertIn("connection refused", h.stderr)

    def test_rate_limited_403_is_transient_not_auth(self):
        prev = self.baseline()
        limited = poll.Response(403, {"x-ratelimit-remaining": "0"}, b"{}")
        h = Harness(gitlab_routes(**{f"{GL_MR}/pipelines": limited}))
        self.assertEqual(h.run(*gl_args("--fingerprint", prev)), poll.EXIT_MAX_WAIT)
        self.assertIn("transient", h.stderr)

    def test_consecutive_401s_exit_3_distinct_from_timeout(self):
        prev = self.baseline()
        h = Harness(gitlab_routes(**{f"{GL_MR}/pipelines": unauthorized()}))
        self.assertEqual(h.run(*gl_args("--fingerprint", prev)), poll.EXIT_AUTH)
        self.assertEqual(h.result["outcome"], "auth-failure")
        self.assertEqual(len(h.clock.sleeps), poll.DEFAULT_MAX_AUTH_FAILURES - 1)
        h = Harness(gitlab_routes(**{f"{GL_MR}/pipelines": unauthorized()}))
        self.assertEqual(h.run(*gl_args("--fingerprint", prev, "--max-auth-failures", "5")), poll.EXIT_AUTH)
        self.assertEqual(len(h.clock.sleeps), 4)

    def test_fingerprint_survives_compaction_roundtrip(self):
        """A fingerprint stored in a state file and passed back resumes without a spurious wake."""
        prev = self.baseline(watch="cr-activity")
        state = json.loads(json.dumps({"loop": {"last_fingerprint_activity": prev}}))
        h = Harness(gitlab_routes())
        code = h.run(*gl_args("--ignore-role", "developer", "--fingerprint", state["loop"]["last_fingerprint_activity"],
                              watch="cr-activity"))
        self.assertEqual(code, poll.EXIT_MAX_WAIT)
        entry = h.result["targets"]["grp/repo:12"]["fingerprint"]
        self.assertEqual(poll.parse_fingerprint([entry]), poll.parse_fingerprint([prev]))

    def test_fingerprint_of_the_other_watch_kind_reports_current_state(self):
        """A pipeline fingerprint passed to a cr-activity watch is just a non-matching entry."""
        pipeline_fp = self.baseline(watch="pipeline")
        h = Harness(gitlab_routes())
        self.assertEqual(h.run(*gl_args("--ignore-role", "developer", "--fingerprint", pipeline_fp, watch="cr-activity")),
                         poll.EXIT_CHANGED)
        self.assertEqual(h.result["changed"], ["grp/repo:12"])
        self.assertEqual(h.result["targets"]["grp/repo:12"]["summary"]["state"], "open")
        self.assertEqual(h.clock.sleeps, [])
        self.assertEqual(h.result["fingerprint"], self.baseline(watch="cr-activity"))

    def test_token_never_printed(self):
        h = Harness(gitlab_routes(**{f"{GL_MR}/pipelines": unauthorized()}))
        h.run(*gl_args())
        self.assertNotIn(TOKEN, "".join(h.stdout) + h.stderr)


class ChunkDeadlineTest(unittest.TestCase):
    """--max-wait bounds the whole chunk, request time included."""

    OTHER = "/projects/grp/other/merge_requests/3"
    CRS = ("grp/repo:12", "grp/other:3")

    def routes(self):
        return gitlab_routes(**{self.OTHER: fixture("gitlab", "mr"),
                                f"{self.OTHER}/discussions": Paged(fixture("gitlab", "discussions")),
                                f"{self.OTHER}/pipelines": fixture("gitlab", "pipelines_running")})

    def baseline(self, watch):
        h = Harness(self.routes())
        role = ("--ignore-role", "developer") if watch == "cr-activity" else ()
        self.assertEqual(h.run(*gl_args(*role, watch=watch, crs=self.CRS)), poll.EXIT_CHANGED)
        return h.result["fingerprint"]

    def assertWithinMaxWait(self, h, max_wait):
        self.assertLessEqual(h.elapsed, max_wait + 1e-9)

    def test_slow_requests_across_two_crs_end_within_max_wait(self):
        prev = self.baseline("cr-activity")
        h = Harness(self.routes(), latency=1.0)
        code = h.run(*gl_args("--ignore-role", "developer", "--fingerprint", prev, "--max-wait", "3", watch="cr-activity",
                              crs=self.CRS))
        self.assertEqual(code, poll.EXIT_MAX_WAIT)
        self.assertWithinMaxWait(h, 3)
        self.assertEqual(h.result["fingerprint"], prev)  # the unread CR keeps its previous entry
        self.assertIn("max-wait reached before grp/other:3", h.stderr)

    def test_request_timeout_is_clamped_to_the_time_left(self):
        prev = self.baseline("pipeline")
        h = Harness(self.routes(), latency=30.0)  # every request hangs past its timeout
        code = h.run(*gl_args("--fingerprint", prev, "--max-wait", "25", crs=self.CRS))
        self.assertEqual(code, poll.EXIT_MAX_WAIT)
        self.assertEqual(h.transport.timeouts, [poll.REQUEST_TIMEOUT_S, 5.0])
        self.assertWithinMaxWait(h, 25)
        self.assertEqual(h.result["fingerprint"], prev)

    def test_no_request_starts_with_too_little_time_left(self):
        prev = self.baseline("pipeline")
        h = Harness(self.routes(), latency=1.0)
        self.assertEqual(h.run(*gl_args("--fingerprint", prev, "--max-wait", "1.2", crs=self.CRS)), poll.EXIT_MAX_WAIT)
        self.assertEqual(len(h.transport.calls), 1)
        self.assertWithinMaxWait(h, 1.2)

    def test_cut_short_poll_reports_only_real_changes(self):
        prev = self.baseline("pipeline")
        routes = self.routes()
        routes[f"{GL_MR}/pipelines"] = fixture("gitlab", "pipelines_success")
        h = Harness(routes, latency=1.0)
        self.assertEqual(h.run(*gl_args("--fingerprint", prev, "--max-wait", "1.2", crs=self.CRS)), poll.EXIT_CHANGED)
        self.assertEqual(h.result["changed"], ["grp/repo:12"])
        self.assertIn(poll.parse_fingerprint([prev])["grp/other:3"], h.result["fingerprint"])

    def test_unread_target_without_a_previous_entry_is_not_reported_changed(self):
        prev = self.baseline("pipeline").split(",")
        repo_only = next(e for e in prev if e.startswith("grp/repo:12="))
        h = Harness(self.routes(), latency=1.0)
        self.assertEqual(h.run(*gl_args("--fingerprint", repo_only, "--max-wait", "1.2", crs=self.CRS)), poll.EXIT_MAX_WAIT)
        self.assertEqual(h.result["changed"], [])
        self.assertEqual(h.result["fingerprint"], repo_only)


class HostAdapterTest(unittest.TestCase):
    """The GitHub and Gitea adapters hit the documented endpoints and shape the responses."""

    def test_github_pipeline_and_activity(self):
        api = "https://api.github.example.test"
        routes = {
            "/repos/grp/repo/pulls/12": fixture("github", "pr"),
            "/repos/grp/repo/commits/aaaa111122223333444455556666777788889999/check-runs": fixture("github", "check_runs_failed"),
            "/repos/grp/repo/pulls/12/comments": Paged(fixture("github", "review_comments")),
            "/repos/grp/repo/pulls/12/reviews": Paged(fixture("github", "reviews")),
            "/repos/grp/repo/issues/12/comments": Paged(fixture("github", "issue_comments")),
        }
        base = ["--host", "github", "--api-base", api, "--cr", "grp/repo:12", "--token-env", "API_TOKEN_ENV_VAR"]
        h = Harness(routes, api=api)
        self.assertEqual(h.run(*base, "--watch", "pipeline"), poll.EXIT_CHANGED)
        self.assertEqual(h.result["targets"]["grp/repo:12"]["summary"]["status"], "failed")
        self.assertEqual(h.transport.calls[0][2]["Authorization"], f"Bearer {TOKEN}")
        for role, latest in (("developer", "2026-10-05T15:49:35.000000Z"), ("reviewer", "2026-10-05T16:20:00.000000Z")):
            h = Harness(routes, api=api)
            self.assertEqual(h.run(*base, "--watch", "cr-activity", "--ignore-role", role), poll.EXIT_CHANGED)
            self.assertEqual(h.result["targets"]["grp/repo:12"]["summary"]["latest_activity"], latest)

    def test_gitea_pipeline_and_activity(self):
        api = "https://gitea.example.test/api/v1"
        routes = {
            "/repos/grp/repo/pulls/12": fixture("gitea", "pr"),
            "/repos/grp/repo/commits/aaaa111122223333444455556666777788889999/status": fixture("gitea", "status_pending"),
            "/repos/grp/repo/pulls/12/reviews": Paged(fixture("gitea", "reviews")),
            "/repos/grp/repo/pulls/12/reviews/31/comments": fixture("gitea", "review_31_comments"),
            "/repos/grp/repo/pulls/12/reviews/32/comments": fixture("gitea", "review_32_comments"),
            "/repos/grp/repo/issues/12/comments": Paged(fixture("gitea", "issue_comments")),
        }
        base = ["--host", "gitea", "--api-base", api, "--cr", "grp/repo:12", "--token-env", "API_TOKEN_ENV_VAR"]
        h = Harness(routes, api=api)
        self.assertEqual(h.run(*base, "--watch", "pipeline"), poll.EXIT_CHANGED)
        self.assertEqual(h.result["targets"]["grp/repo:12"]["summary"]["status"], "running")
        self.assertEqual(h.transport.calls[0][2]["Authorization"], f"token {TOKEN}")
        h = Harness(routes, api=api)  # review 33 is a draft: its comments have no route and are not fetched
        self.assertEqual(h.run(*base, "--watch", "cr-activity", "--ignore-role", "developer"), poll.EXIT_CHANGED)
        self.assertEqual(h.result["targets"]["grp/repo:12"]["summary"]["latest_activity"], "2026-10-05T13:49:35.000000Z")


if __name__ == "__main__":
    unittest.main()
