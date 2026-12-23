"""AI tekshiruvi, 2-qadam: AI javobini o'qiydi, «ai-review» check'ini qo'yadi va PR'ga izoh yozadi.

Asosiy qoida: AI javobi to'liq va o'ziga zid bo'lmasagina PASS bo'ladi. Qolgan har qanday
holatda (xato, limit, buzilgan yoki bo'sh javob) check yashil bo'lmaydi.
"""

import json
import os
import re
import urllib.parse
from pathlib import Path

import github_api

PASS = "PASS"
FAIL = "FAIL"
HUMAN = "NEEDS HUMAN REVIEW"

# GitHub'dagi check natijasi. Uchtasidan faqat «success» birlashtirishga yo'l beradi.
CONCLUSIONS = {PASS: "success", FAIL: "failure", HUMAN: "action_required"}
RECOMMENDATIONS = {PASS: "APPROVE", FAIL: "REQUEST CHANGES", HUMAN: "HUMAN REVIEW REQUIRED"}

CHECK_NAMES = {
    "syntax": "Sintaksis",
    "logic": "Mantiq",
    "security": "Xavfsizlik",
    "performance": "Tezlik",
    "code_quality": "Kod sifati",
    "tests": "Testlar",
}

# Javobda bo'lishi shart maydonlar va ularning turi. schema.json bilan bir xil bo'lishi kerak.
ANSWER_FIELDS = {
    "status": str,
    "suspicious_text": bool,
    "summary": str,
    "requirements": list,
    "checks": dict,
    "problems": list,
}
REQUIREMENT_FIELDS = {"text": str, "done": bool, "note": str}
CHECK_FIELDS = {"ok": bool, "note": str}
PROBLEM_FIELDS = {
    "file": str,
    "line": int,
    "blocking": bool,
    "description": str,
    "solution": str,
    "code": str,
}

TECHNICAL_PROBLEM = (
    "AI tekshiruvi texnik sabab bilan tugamadi. Bu kodingizga baho emas, "
    "mentor uni qayta ishga tushiradi."
)

MAX_PROBLEMS = 12
# GitHub bitta izohga 65 536 belgi sig'diradi.
MAX_COMMENT_LENGTH = 60_000


def require_fields(value, fields, where):
    """value lug'at bo'lishi va undagi har bir maydon kerakli turda bo'lishi shart."""
    if not isinstance(value, dict):
        raise ValueError(f"{where}: lug'at emas")
    for name, kind in fields.items():
        # type() ishlatiladi: isinstance(True, int) Python'da rost bo'lib chiqadi.
        if type(value.get(name)) is not kind:
            raise ValueError(f"{where}: «{name}» yo'q yoki turi noto'g'ri")


def read_answer(text):
    """Claude Code chiqargan JSON'dan natijani oladi. Nimadir noto'g'ri bo'lsa, ValueError."""
    result = json.loads(text)
    if not isinstance(result, dict):
        raise ValueError("javob lug'at emas")
    if result.get("is_error") is not False or result.get("subtype") != "success":
        raise ValueError(f"Claude xato bilan tugadi: {str(result.get('result'))[:300]}")

    answer = result.get("structured_output")
    require_fields(answer, ANSWER_FIELDS, "javob")
    if answer["status"] not in CONCLUSIONS:
        raise ValueError("notanish status")
    for requirement in answer["requirements"]:
        require_fields(requirement, REQUIREMENT_FIELDS, "talab")
    for name in CHECK_NAMES:
        require_fields(answer["checks"].get(name), CHECK_FIELDS, name)
    for problem in answer["problems"]:
        require_fields(problem, PROBLEM_FIELDS, "muammo")
    return answer


def find_doubts(answer):
    """AI javobiga ishonib bo'lmaydigan holatlar. Bo'lsa, status NEEDS HUMAN REVIEW ga aylanadi."""
    doubts = []
    if answer["suspicious_text"]:
        doubts.append("AI matnda o'ziga qaratilgan gap topdi.")

    all_done = all(requirement["done"] for requirement in answer["requirements"])
    all_ok = all(check["ok"] for check in answer["checks"].values())
    has_blocking = any(problem["blocking"] for problem in answer["problems"])
    is_clean = all_done and all_ok and not has_blocking

    if answer["status"] == PASS and not answer["requirements"]:
        doubts.append("AI kodni vazifa talablari bilan solishtirmagan.")
    if answer["status"] == PASS and not is_clean:
        doubts.append("AI javobi o'ziga zid: PASS deydi, lekin tuzatish kerakligini ham aytadi.")
    if answer["status"] == FAIL and is_clean:
        doubts.append("AI javobi o'ziga zid: FAIL deydi, lekin nimani tuzatishni aytmaydi.")
    return doubts


def judge(human_reasons, answer_text):
    """Yakuniy xulosa: status, check natijasi, odam ko'rishi kerak bo'lgan sabablar va AI javobi."""
    if human_reasons:
        return make_review(HUMAN, human_reasons)
    try:
        answer = read_answer(answer_text)
    except ValueError as error:
        print("AI javobi qabul qilinmadi:", error)
        return make_review(HUMAN, [TECHNICAL_PROBLEM], conclusion="failure")
    doubts = find_doubts(answer)
    return make_review(HUMAN if doubts else answer["status"], doubts, answer)


def make_review(status, reasons, answer=None, conclusion=None):
    return {
        "status": status,
        "conclusion": conclusion or CONCLUSIONS[status],
        "reasons": reasons,
        "answer": answer,
    }


def clean(text, limit=1000):
    """Matnni izohga xavfsiz qiladi: @ism birovga xabar yubormaydi, havola va HTML ishlamaydi."""
    text = text[:limit].replace("@", "@\u200b").replace("](", "] (")
    return re.sub(r"<(?=[a-zA-Z/!])", "< ", text)


def one_line(text):
    """Jadval katagi va ro'yxat uchun: qator tashlash va | belgisi jadvalni buzmasin."""
    return " ".join(clean(text, limit=400).split()).replace("|", "\\|")


def render_problem(problem, commit_url):
    place = one_line(problem["file"]).replace("`", "'")
    link = f"{commit_url}/{urllib.parse.quote(problem['file'][:200])}"
    if problem["line"] > 0:
        place += f":{problem['line']}"
        link += f"#L{problem['line']}"
    level = "tuzatish shart" if problem["blocking"] else "maslahat"
    lines = [
        f"#### [`{place}`]({link}) ({level})",
        clean(problem["description"]),
        f"**Yechim:** {clean(problem['solution'])}",
    ]
    if problem["code"].strip():
        code = problem["code"][:1000].replace("```", "'''")
        lines.append(f"```gdscript\n{code}\n```")
    return lines


def render(context, review, commit_url):
    """PR izohi va check sahifasida ko'rinadigan matn."""
    status = review["status"]
    answer = review["answer"]
    files = context["files"]
    file_names = ", ".join(one_line(name) for name in files[:20])
    lines = [
        f"## AI tekshiruvi: {status}",
        "| | |\n|---|---|\n"
        f"| Status | **{status}** |\n"
        f"| Student | {one_line(context['student'])} ({one_line(context['login'])}) |\n"
        f"| PR | #{context['pr_number']} |\n"
        f"| Task | {one_line(context['task'])} |\n"
        f"| Files reviewed | {len(files) if answer else 0} / {len(files)}: {file_names} |",
    ]

    if review["reasons"]:
        lines.append("### Nega odam ko'rishi kerak")
        lines += [f"- {one_line(reason)}" for reason in review["reasons"]]
    if answer:
        lines.append(clean(answer["summary"]))
        lines.append("### Vazifa talablari")
        for requirement in answer["requirements"]:
            mark = "x" if requirement["done"] else " "
            lines.append(f"- [{mark}] {one_line(requirement['text'])}. {one_line(requirement['note'])}")
        lines.append("### Checks")
        rows = ["| Yo'nalish | Natija | Izoh |", "|---|---|---|"]
        for name, title in CHECK_NAMES.items():
            check = answer["checks"][name]
            result = "yaxshi" if check["ok"] else "**tuzatish kerak**"
            rows.append(f"| {title} | {result} | {one_line(check['note'])} |")
        lines.append("\n".join(rows))
        lines.append("### Topilgan muammolar")
        # Avval tuzatilishi shart bo'lganlari.
        problems = sorted(answer["problems"], key=lambda problem: not problem["blocking"])
        for problem in problems[:MAX_PROBLEMS]:
            lines += render_problem(problem, commit_url)
        if not problems:
            lines.append("Muammo topilmadi.")
        if len(problems) > MAX_PROBLEMS:
            lines.append(f"Yana {len(problems) - MAX_PROBLEMS} ta muammo bor.")

    text = "\n\n".join(lines)[:MAX_COMMENT_LENGTH]
    return (
        f"{text}\n\n### Final recommendation: {RECOMMENDATIONS[status]}\n\n"
        "Bu xulosani AI yozgan, u adashishi mumkin. PR'ni birlashtirishdan oldin mentor ham ko'radi."
    )


def publish_check(head_sha, conclusion, title, text):
    check = {
        "name": "ai-review",
        "head_sha": head_sha,
        "status": "completed",
        "conclusion": conclusion,
        "output": {"title": title, "summary": text},
    }
    github_api.call("check-runs", check)


def main():
    folder = Path(os.environ["REVIEW_DIR"])
    head_sha = os.environ["HEAD_SHA"]

    context_file = folder / "context.json"
    if not context_file.exists():
        # 1-qadam yiqilgan: PR raqami ham noma'lum, shuning uchun faqat check qo'yiladi.
        publish_check(head_sha, "failure", HUMAN, TECHNICAL_PROBLEM)
        return
    context = json.loads(context_file.read_text(encoding="utf-8"))

    answer_file = folder / "answer.json"
    answer_text = answer_file.read_text(encoding="utf-8") if answer_file.exists() else ""
    review = judge(context["human_reasons"], answer_text)

    commit_url = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/blob/{head_sha}"
    text = render(context, review, commit_url)
    print(text)
    publish_check(head_sha, review["conclusion"], review["status"], text)
    github_api.call(f"issues/{context['pr_number']}/comments", {"body": text})


if __name__ == "__main__":
    main()
