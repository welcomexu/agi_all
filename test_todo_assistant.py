import unittest
from datetime import date

from todo_assistant import TodoParser


class TodoParserTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = TodoParser(base_date=date(2026, 1, 15))

    def test_parse_tomorrow_afternoon(self):
        item = self.parser.parse("明天下午3点开项目周会")
        self.assertEqual(item.due_date, "2026-01-16")
        self.assertEqual(item.due_time, "15:00")
        self.assertIn("开项目周会", item.title)

    def test_parse_next_week(self):
        item = self.parser.parse("下周一上午10点提交周报")
        self.assertEqual(item.due_date, "2026-01-26")
        self.assertEqual(item.due_time, "10:00")

    def test_priority(self):
        item = self.parser.parse("今天必须交发票")
        self.assertEqual(item.priority, "high")


if __name__ == "__main__":
    unittest.main()
