"""LLM access through OpenRouter using the openai SDK."""
import os
import re

from dotenv import load_dotenv

load_dotenv()

SQL_SYSTEM = """You are an expert SQLite analyst. Convert the user's question into ONE SQLite SELECT query.
Rules:
- Use only the tables and columns in the schema below.
- Output only the SQL inside a ```sql code block. No explanation.
- Only SELECT (or WITH ... SELECT). Never modify data.
- Dates are stored as ISO text (YYYY-MM-DD); use date()/strftime(). Today is {today}.
- Revenue = SUM(order_items.quantity * order_items.unit_price). Exclude status 'cancelled' orders for revenue questions unless asked otherwise.
- Give columns readable aliases. Add LIMIT when the user asks for a top-N.

SCHEMA:
{schema}
"""


class LLMUnavailable(Exception):
    pass


class LLM:
    def __init__(self):
        key = os.getenv("OPENROUTER_API_KEY", "").strip()
        if not key or key == "your_key_here":
            raise LLMUnavailable("OPENROUTER_API_KEY is not set in .env")
        from openai import OpenAI
        self.client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key)
        self.model = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.3-70b-instruct:free")

    def _chat(self, messages, temperature=0.0):
        try:
            r = self.client.chat.completions.create(
                model=self.model, messages=messages, temperature=temperature, timeout=60)
            return r.choices[0].message.content or ""
        except Exception as e:
            raise LLMUnavailable(f"LLM request failed: {e}")

    @staticmethod
    def extract_sql(text):
        m = re.search(r"```(?:sql)?\s*(.*?)```", text, flags=re.S | re.I)
        return (m.group(1) if m else text).strip()

    def generate_sql(self, question, schema_text, today, history=None):
        """history: list of (sql, error) from failed attempts, used to ask for a fix."""
        msgs = [{"role": "system", "content": SQL_SYSTEM.format(schema=schema_text, today=today)},
                {"role": "user", "content": question}]
        for bad_sql, error in (history or []):
            msgs.append({"role": "assistant", "content": f"```sql\n{bad_sql}\n```"})
            msgs.append({"role": "user", "content":
                         f"That query failed: {error}\nReturn a corrected SQLite query."})
        return self.extract_sql(self._chat(msgs))

    def summarize(self, question, sql, df):
        preview = df.head(15).to_string(index=False)
        prompt = (f"Question: {question}\nSQL used: {sql}\nResult ({len(df)} rows):\n{preview}\n\n"
                  "Write a 1-3 sentence plain-English answer for a non-technical person. "
                  "Use only numbers shown in the result.")
        return self._chat([{"role": "user", "content": prompt}], temperature=0.2).strip()
