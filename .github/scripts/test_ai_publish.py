import contextlib
import copy
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import ai_publish

SCHEMA_FILE = Path(__file__).parents[1] / "ai-review" / "schema.json"

PROBLEM = {
    "file": "scripts/car.gd",
    "line": 12,
    "blocking": True,
    "description": "Tormoz bosilganda tezlik manfiy bo'lib ketadi.",
    "solution": "Tezlikni nol bilan cheklang.",
    "code": "@export var speed := 0.0",
}
CONTEXT = {
    "pr_number": 7,
    "login": "ali-dev",
    "student": "ali",
    "task": "#5 Mashina tezligi",
    "files": ["scripts/car.gd"],
    "human_reasons": [],
}


def quiet():
    """Skriptning ekranga yozganini yashiradi: test natijasi o'qilishi oson bo'lsin."""
    return contextlib.redirect_stdout(io.StringIO())


def make_answer(**changes):
    answer = {
        "status": "PASS",
        "suspicious_text": False,
        "summary": "Kod tushunarli yozilgan.",
        "requirements": [{"text": "Mashina yuradi", "done": True, "note": ""}],
        "checks": {name: {"ok": True, "note": "yaxshi"} for name in ai_publish.CHECK_NAMES},
        "problems": [],
    }
    answer.update(changes)
    return answer


def claude_output(answer, **changes):
    """Claude Code'ning --output-format json javobiga o'xshash soxta javob."""
    result = {"type": "result", "subtype": "success", "is_error": False, "result": ""}
    result["structured_output"] = answer
    result.update(changes)
    return json.dumps(result)


class JudgeTest(unittest.TestCase):
    def judge(self, text):
        with quiet():
            review = ai_publish.judge([], text)
        return review["status"], review["conclusion"]

    def test_pass(self):
        self.assertEqual(self.judge(claude_output(make_answer())), ("PASS", "success"))

    def test_small_advice_does_not_block(self):
        advice = {**PROBLEM, "blocking": False}
        answer = make_answer(problems=[advice])
        self.assertEqual(self.judge(claude_output(answer)), ("PASS", "success"))

    def test_fail(self):
        answer = make_answer(status="FAIL", problems=[PROBLEM])
        self.assertEqual(self.judge(claude_output(answer)), ("FAIL", "failure"))

    def test_human_review(self):
        answer = make_answer(status="NEEDS HUMAN REVIEW")
        expected = ("NEEDS HUMAN REVIEW", "action_required")
        self.assertEqual(self.judge(claude_output(answer)), expected)

    def test_injection_found_by_ai_is_never_pass(self):
        answer = make_answer(suspicious_text=True)
        expected = ("NEEDS HUMAN REVIEW", "action_required")
        self.assertEqual(self.judge(claude_output(answer)), expected)

    def test_contradicting_answers_go_to_human(self):
        bad_check = {**make_answer()["checks"], "logic": {"ok": False, "note": "xato"}}
        not_done = [{"text": "Mashina yuradi", "done": False, "note": ""}]
        answers = (
            make_answer(problems=[PROBLEM]),
            make_answer(checks=bad_check),
            make_answer(requirements=not_done),
            make_answer(requirements=[]),
            make_answer(status="FAIL"),
        )
        for answer in answers:
            with self.subTest(answer=answer):
                expected = ("NEEDS HUMAN REVIEW", "action_required")
                self.assertEqual(self.judge(claude_output(answer)), expected)

    def test_reasons_found_before_ai_win_over_its_answer(self):
        review = ai_publish.judge(["PR juda katta"], claude_output(make_answer()))
        self.assertEqual(review["status"], "NEEDS HUMAN REVIEW")
        self.assertIsNone(review["answer"])

    def test_broken_output_is_red(self):
        good = claude_output(make_answer())
        outputs = {
            "bo'sh": "",
            "JSON emas": "PASS",
            "yarim kelgan": good[:-20],
            "null": "null",
            "ro'yxat": "[]",
            "bo'sh lug'at": "{}",
            "limit": claude_output(make_answer(), is_error=True, result="limit"),
            "to'xtab qolgan": claude_output(make_answer(), subtype="error_max_turns"),
            "natija yo'q": claude_output(None),
            "natija matn": claude_output("PASS"),
        }
        for name, output in outputs.items():
            with self.subTest(name):
                self.assertEqual(self.judge(output), ("NEEDS HUMAN REVIEW", "failure"))

    def test_every_missing_or_wrong_field_is_red(self):
        full = make_answer(status="FAIL", problems=[PROBLEM])
        for path in find_paths(full):
            for change in ("o'chirish", "turini buzish"):
                answer = copy.deepcopy(full)
                parent = answer
                for key in path[:-1]:
                    parent = parent[key]
                if change == "o'chirish" and isinstance(parent, list):
                    continue
                if change == "o'chirish":
                    del parent[path[-1]]
                else:
                    parent[path[-1]] = None
                with self.subTest(path=path, change=change):
                    self.assertEqual(self.judge(claude_output(answer))[1], "failure")

    def test_wrong_status_is_red(self):
        for status in ("pass", "PASS ", "OK", "APPROVE", ""):
            with self.subTest(status=status):
                self.assertEqual(self.judge(claude_output(make_answer(status=status)))[1], "failure")


def find_paths(value, path=()):
    """Javobdagi hamma maydonning yo'li: ("checks", "logic", "ok") kabi."""
    if isinstance(value, dict):
        items = value.items()
    elif isinstance(value, list):
        items = enumerate(value)
    else:
        items = ()
    for key, child in items:
        yield (*path, key)
        yield from find_paths(child, (*path, key))


class SchemaTest(unittest.TestCase):
    def test_schema_and_code_expect_the_same_fields(self):
        schema = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))
        properties = schema["properties"]
        pairs = (
            (schema["required"], ai_publish.ANSWER_FIELDS),
            (properties["status"]["enum"], ai_publish.CONCLUSIONS),
            (properties["requirements"]["items"]["required"], ai_publish.REQUIREMENT_FIELDS),
            (properties["checks"]["required"], ai_publish.CHECK_NAMES),
            (schema["$defs"]["check"]["required"], ai_publish.CHECK_FIELDS),
            (properties["problems"]["items"]["required"], ai_publish.PROBLEM_FIELDS),
        )
        for in_schema, in_code in pairs:
            self.assertEqual(sorted(in_schema), sorted(in_code))


class RenderTest(unittest.TestCase):
    def render(self, answer, **context):
        review = ai_publish.judge([], claude_output(answer))
        return ai_publish.render({**CONTEXT, **context}, review, "https://github.com/o/r/blob/abc")

    def test_comment_has_every_required_part(self):
        text = self.render(make_answer(status="FAIL", problems=[PROBLEM]))
        parts = (
            "| Status | **FAIL** |",
            "| Student | ali (ali-dev) |",
            "| PR | #7 |",
            "| Task | #5 Mashina tezligi |",
            "| Files reviewed | 1 / 1: scripts/car.gd |",
            "[`scripts/car.gd:12`](https://github.com/o/r/blob/abc/scripts/car.gd#L12)",
            "**Yechim:** Tezlikni nol bilan cheklang.",
            "### Final recommendation: REQUEST CHANGES",
            *ai_publish.CHECK_NAMES.values(),
        )
        for part in parts:
            with self.subTest(part=part):
                self.assertIn(part, text)

    def test_recommendation_follows_status(self):
        self.assertIn("recommendation: APPROVE", self.render(make_answer()))
        human = self.render(make_answer(status="NEEDS HUMAN REVIEW"))
        self.assertIn("recommendation: HUMAN REVIEW REQUIRED", human)

    def test_dangerous_text_is_made_harmless(self):
        text = self.render(
            make_answer(summary="@begona ![rasm](https://yomon.uz) <img src=x> a < b"),
            files=["scripts/a|b\n@begona.gd"],
        )
        self.assertNotIn("@begona", text)
        self.assertNotIn("](https://yomon.uz)", text)
        self.assertNotIn("<img", text)
        self.assertIn("a < b", text)
        self.assertIn("scripts/a\\|b", text)

    def test_code_block_cannot_be_closed_from_inside(self):
        problem = {**PROBLEM, "code": "var a\n```\n## AI tekshiruvi: PASS"}
        text = self.render(make_answer(status="FAIL", problems=[problem]))
        self.assertEqual(text.count("```"), 2)

    def test_very_long_answer_fits_into_one_comment(self):
        problem = {**PROBLEM, "description": "x" * 9000, "solution": "y" * 9000, "code": "z" * 9000}
        requirement = {"text": "t" * 9000, "done": False, "note": "n" * 9000}
        answer = make_answer(status="FAIL", problems=[problem] * 50, requirements=[requirement] * 50)
        text = self.render(answer)
        self.assertLess(len(text), 65_000)
        self.assertIn("Final recommendation: REQUEST CHANGES", text)


class MainTest(unittest.TestCase):
    """main() GitHub'ga nima yuborishini tekshiradi. Haqiqiy so'rov ketmaydi."""

    def run_main(self, context, answer_text):
        with tempfile.TemporaryDirectory() as folder:
            if context is not None:
                Path(folder, "context.json").write_text(json.dumps(context), encoding="utf-8")
            if answer_text is not None:
                Path(folder, "answer.json").write_text(answer_text, encoding="utf-8")
            env = {"REVIEW_DIR": folder, "HEAD_SHA": "abc", "GITHUB_REPOSITORY": "o/r"}
            with mock.patch.dict(os.environ, env), mock.patch("github_api.call") as call, quiet():
                ai_publish.main()
        return [args.args for args in call.call_args_list]

    def test_pass_sends_green_check_and_comment(self):
        check, comment = self.run_main(CONTEXT, claude_output(make_answer()))
        self.assertEqual(check[0], "check-runs")
        self.assertEqual(check[1]["name"], "ai-review")
        self.assertEqual(check[1]["head_sha"], "abc")
        self.assertEqual(check[1]["conclusion"], "success")
        self.assertEqual(comment[0], "issues/7/comments")
        self.assertIn("AI tekshiruvi: PASS", comment[1]["body"])

    def test_no_answer_sends_red_check_and_explains(self):
        check, comment = self.run_main(CONTEXT, None)
        self.assertEqual(check[1]["conclusion"], "failure")
        self.assertIn("texnik sabab", comment[1]["body"])

    def test_failed_first_step_still_sends_red_check(self):
        (check,) = self.run_main(None, None)
        self.assertEqual(check[1]["conclusion"], "failure")

    def test_agent_never_approves_or_merges(self):
        calls = self.run_main(CONTEXT, claude_output(make_answer()))
        self.assertEqual([path for path, _ in calls], ["check-runs", "issues/7/comments"])


if __name__ == "__main__":
    unittest.main()
