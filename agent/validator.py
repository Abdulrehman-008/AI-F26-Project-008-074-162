"""Read-only SQL guardrails. Pure rules, no LLM involved."""
import re

FORBIDDEN = ["DROP", "DELETE", "UPDATE", "INSERT", "PRAGMA", "ALTER", "CREATE", "REPLACE",
             "ATTACH", "DETACH", "VACUUM", "TRUNCATE", "REINDEX", "TRIGGER"]


def _strip(sql):
    sql = re.sub(r"--[^\n]*", " ", sql)
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    return sql.strip()


def _mask_strings(sql):
    """Blank out string literals so keywords inside text values don't trigger rules."""
    return re.sub(r"'(?:[^']|'')*'", "''", sql)


def validate_sql(sql, known_tables):
    """Return (ok, message). Message explains the rejection (fed back to the LLM)."""
    if not sql or not sql.strip():
        return False, "Query is empty."
    clean = _strip(sql)
    body = _mask_strings(clean).rstrip().rstrip(";").strip()

    if ";" in body:
        return False, "Only one SQL statement is allowed."
    if not re.match(r"(?is)^(select|with)\b", body):
        return False, "Only SELECT queries are allowed."
    for kw in FORBIDDEN:
        if re.search(rf"(?i)\b{kw}\b", body):
            return False, f"Forbidden keyword '{kw}' found. Only read-only SELECT is allowed."

    ctes = {m.lower() for m in re.findall(r"(?i)\b(\w+)\s+as\s*\(", body)}
    known = {t.lower() for t in known_tables}
    used = re.findall(r'(?i)\b(?:from|join)\s+(?:"([^"]+)"|`([^`]+)`|\[([^\]]+)\]|(\w+))', body)
    for groups in used:
        name = next(g for g in groups if g).lower()
        if name not in known and name not in ctes:
            return False, (f"Unknown table '{name}'. Available tables: "
                           f"{', '.join(sorted(known_tables))}.")
    return True, "OK"
