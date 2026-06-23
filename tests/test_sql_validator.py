import unittest

from backend.app.security.sql_validator import (
    SQLValidationError,
    validate_read_only_oracle_sql,
)


class SQLValidatorTests(unittest.TestCase):
    def test_allows_select(self):
        self.assertEqual(
            validate_read_only_oracle_sql("SELECT * FROM employees"),
            "SELECT * FROM employees",
        )

    def test_allows_with_select(self):
        sql = "WITH totals AS (SELECT department_id FROM employees) SELECT * FROM totals"
        self.assertEqual(validate_read_only_oracle_sql(sql), sql)

    def test_blocks_delete(self):
        with self.assertRaises(SQLValidationError):
            validate_read_only_oracle_sql("DELETE FROM employees")

    def test_blocks_multiple_statements(self):
        with self.assertRaises(SQLValidationError):
            validate_read_only_oracle_sql("SELECT * FROM employees; DROP TABLE employees")

    def test_blocks_comments(self):
        with self.assertRaises(SQLValidationError):
            validate_read_only_oracle_sql("SELECT * FROM employees -- bypass")

    def test_blocks_unbalanced_parentheses(self):
        with self.assertRaises(SQLValidationError):
            validate_read_only_oracle_sql("SELECT (salary FROM employees")


if __name__ == "__main__":
    unittest.main()
