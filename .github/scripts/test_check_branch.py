import unittest

from check_branch import find_problem

STUDENTS = {"Ali-Dev": "ali", "vali99": "vali"}


class CheckBranchTest(unittest.TestCase):
    def test_own_branch_is_accepted(self):
        self.assertIsNone(find_problem("feature/ali/player-movement", "Ali-Dev", STUDENTS))

    def test_login_letter_case_does_not_matter(self):
        self.assertIsNone(find_problem("feature/ali/player-movement", "ali-dev", STUDENTS))

    def test_other_students_branch_is_rejected(self):
        self.assertIn("boshqa odamning", find_problem("feature/ali/car", "vali99", STUDENTS))

    def test_unknown_author_is_rejected(self):
        self.assertIn("ro'yxatida yo'q", find_problem("feature/ali/car", "begona", STUDENTS))

    def test_wrong_names_are_rejected(self):
        wrong_names = (
            "main",
            "ali/car",
            "feature/ali",
            "feature/ali/",
            "feature/ali/car/wheel",
            "feature/Ali/car",
            "feature/ali/car_1",
            "feature/ali/$(whoami)",
            "feature/ali/car\n",
            "xfeature/ali/car",
        )
        for branch in wrong_names:
            with self.subTest(branch=branch):
                self.assertIn("noto'g'ri", find_problem(branch, "Ali-Dev", STUDENTS))


if __name__ == "__main__":
    unittest.main()
