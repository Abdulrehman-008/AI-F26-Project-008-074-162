"""Schema inspection: reads tables, columns, foreign keys and sample rows via PRAGMA."""
import sqlite3


def read_schema(conn, sample_rows=3):
    schema = {}
    tables = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' "
        "ORDER BY name")]
    for t in tables:
        cols = [{"name": r[1], "type": r[2] or "TEXT", "pk": bool(r[5])}
                for r in conn.execute(f'PRAGMA table_info("{t}")')]
        fks = [{"from": r[3], "table": r[2], "to": r[4]}
               for r in conn.execute(f'PRAGMA foreign_key_list("{t}")')]
        cur = conn.execute(f'SELECT * FROM "{t}" LIMIT {int(sample_rows)}')
        schema[t] = {"columns": cols, "foreign_keys": fks, "sample": cur.fetchall()}
    return schema


def schema_to_text(schema):
    """Compact text form that goes into the LLM prompt."""
    lines = []
    for table, info in schema.items():
        cols = ", ".join(f'{c["name"]} {c["type"]}{" PK" if c["pk"] else ""}'
                         for c in info["columns"])
        lines.append(f"TABLE {table} ({cols})")
        for fk in info["foreign_keys"]:
            lines.append(f'  FOREIGN KEY {table}.{fk["from"]} -> {fk["table"]}.{fk["to"]}')
        for row in info["sample"]:
            lines.append(f"  sample: {row}")
    return "\n".join(lines)
