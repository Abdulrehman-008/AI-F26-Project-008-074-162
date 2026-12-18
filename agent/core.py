"""The agent loop: perceive -> decide (LLM + validator + retry) -> act."""
import sqlite3
from datetime import date

import pandas as pd

from . import output
from .fallback import fallback_sql
from .llm import LLM, LLMUnavailable
from .schema import read_schema, schema_to_text
from .validator import validate_sql

MAX_ATTEMPTS = 3


class DataAnalystAgent:
    def __init__(self, db_path="sales.db", llm=None, use_llm=True):
        # Read-only connection is a second safety layer behind the validator.
        self.conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        self.schema = read_schema(self.conn)
        self.schema_text = schema_to_text(self.schema)
        self.tables = list(self.schema)
        self.llm = llm
        self.llm_error = None
        if llm is None and use_llm:
            try:
                self.llm = LLM()
            except LLMUnavailable as e:
                self.llm_error = str(e)

    # ---- decide ----
    def _next_sql(self, question, history):
        if self.llm:
            try:
                return self.llm.generate_sql(question, self.schema_text,
                                             date.today().isoformat(), history), "llm"
            except LLMUnavailable as e:
                self.llm_error = str(e)
        sql = fallback_sql(question)
        return sql, "fallback"

    def ask(self, question):
        history, sql, source = [], None, None
        for attempt in range(1, MAX_ATTEMPTS + 1):
            sql, source = self._next_sql(question, history)
            if not sql:
                msg = ("No LLM available and the question didn't match a built-in demo question."
                       f" ({self.llm_error})" if self.llm_error else
                       "Could not produce a query for that question.")
                output.log_query(question, None, f"failed: {msg}")
                return {"ok": False, "error": msg}
            ok, why = validate_sql(sql, self.tables)
            if ok:
                try:
                    df = pd.read_sql_query(sql, self.conn)
                    return self._act(question, sql, df, source, attempt)
                except Exception as e:
                    why = f"SQLite error: {e}"
            history.append((sql, why))
            if source == "fallback":
                break  # a fixed query can't be 'corrected' by retrying
        error = history[-1][1] if history else "unknown error"
        output.log_query(question, sql, f"failed after {len(history)} attempt(s): {error}")
        return {"ok": False, "sql": sql, "error": error, "attempts": len(history)}

    # ---- act ----
    def _act(self, question, sql, df, source, attempt):
        shape = output.result_shape(df) if len(df) else "empty"
        res = {"ok": True, "sql": sql, "df": df, "shape": shape, "source": source,
               "attempts": attempt, "answer": None, "csv": None, "chart": None}
        if shape == "empty":
            res["answer"] = "The query ran but returned no rows."
        else:
            res["csv"] = output.save_csv(df)
            if shape == "single":
                res["answer"] = f"{df.columns[0].replace('_', ' ')}: {df.iat[0, 0]}"
            elif shape in ("category_number", "date_number"):
                res["chart"] = output.save_chart(df, shape, question)
            res["summary"] = self._summary(question, sql, df)
        output.log_query(question, sql, f"ok via {source}, attempt {attempt}", len(df))
        return res

    def _summary(self, question, sql, df):
        if self.llm:
            try:
                return self.llm.summarize(question, sql, df)
            except LLMUnavailable:
                pass
        return f"Query returned {len(df)} row(s) and {df.shape[1]} column(s)."
