"""PR branch'i muallifning o'ziniki ekanini tekshiradi: feature/<ism>/<vazifa>.

Ishlatish: BRANCH=... PR_AUTHOR=... python3 check_branch.py <students.json yo'li>
"""

import json
import os
import re
import sys
from pathlib import Path

BRANCH_PATTERN = re.compile(r"feature/([a-z0-9-]+)/[a-z0-9-]+")


def find_problem(branch, author, students):
    """Xato bo'lsa sababini, hammasi joyida bo'lsa None qaytaradi."""
    # GitHub login'ida katta-kichik harf farq qilmaydi.
    names = {login.lower(): name for login, name in students.items()}
    name = names.get(author.lower())
    if name is None:
        return f"{author} o'quvchilar ro'yxatida yo'q. Mentorga ayting, u ro'yxatga qo'shadi."

    match = BRANCH_PATTERN.fullmatch(branch)
    if match is None:
        return (
            f"Branch nomi «{branch}» noto'g'ri. Kerakli ko'rinish: feature/{name}/vazifa-nomi "
            "(kichik lotin harflari, raqam va chiziqcha)."
        )
    if match.group(1) != name:
        return f"«{branch}» boshqa odamning branch'i. Siz feature/{name}/... da ishlaysiz."
    return None


def main():
    students = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    problem = find_problem(os.environ["BRANCH"], os.environ["PR_AUTHOR"], students)
    if problem:
        print(f"XATO: {problem}")
        sys.exit(1)
    print("Branch nomi to'g'ri va muallifning o'ziniki.")


if __name__ == "__main__":
    main()
