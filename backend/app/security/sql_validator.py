import re

BLOCKED = {
    "DELETE",
    "UPDATE",
    "INSERT",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "MERGE",
    "CREATE",
    "REPLACE",
    "GRANT",
    "REVOKE",
    "COMMIT",
    "ROLLBACK",
    "EXEC",
    "EXECUTE",
    "CALL",
}
READ_ONLY_ROOTS = {"SELECT", "WITH"}


class SQLValidationError(ValueError):
    pass


def validate_read_only_oracle_sql(sql: str) -> str:
    normalized = sql.strip().rstrip(";")

    if not normalized:
        raise SQLValidationError("SQL is empty")
    if ";" in normalized:
        raise SQLValidationError("Only a single SQL statement is allowed")
    if re.search(r"--|/\*|\*/", normalized):
        raise SQLValidationError("SQL comments are not allowed")
    if not _has_balanced_parentheses(normalized):
        raise SQLValidationError("SQL has unbalanced parentheses")

    tokens = [token.upper() for token in re.findall(r"\b[A-Za-z_]+\b", normalized)]
    blocked = sorted(set(tokens) & BLOCKED)
    if blocked:
        raise SQLValidationError(f"Blocked SQL keyword(s): {', '.join(blocked)}")
    if not tokens or tokens[0] not in READ_ONLY_ROOTS:
        raise SQLValidationError("Only SELECT or WITH queries are allowed")
    if tokens[0] == "WITH" and "SELECT" not in tokens:
        raise SQLValidationError("CTE queries must include a SELECT statement")

    return normalized


def _has_balanced_parentheses(sql: str) -> bool:
    depth = 0
    in_single_quote = False
    index = 0

    while index < len(sql):
        char = sql[index]
        next_char = sql[index + 1] if index + 1 < len(sql) else ""

        if char == "'":
            if in_single_quote and next_char == "'":
                index += 2
                continue
            in_single_quote = not in_single_quote
        elif not in_single_quote and char == "(":
            depth += 1
        elif not in_single_quote and char == ")":
            depth -= 1
            if depth < 0:
                return False

        index += 1

    return depth == 0 and not in_single_quote
