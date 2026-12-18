"""Text-to-SQL Data Analyst Agent - interactive terminal."""
import os
import sys

from agent import output
from agent.core import DataAnalystAgent
from agent.db_setup import create_database

DB = "sales.db"
HELP = """Commands:  schema | help | exit
Examples:
  Which 5 products earned the most revenue?
  Show monthly revenue
  How many customers do we have in each city?
  What is the total revenue?"""


def main():
    if "--reset-db" in sys.argv or not os.path.exists(DB):
        create_database(DB)
        print(f"[setup] created sample database {DB}")
    agent = DataAnalystAgent(DB)
    if agent.llm:
        print(f"[ready] LLM mode ({agent.llm.model})")
    else:
        print(f"[ready] OFFLINE fallback mode - {agent.llm_error}")
        print("        Only built-in demo questions will work.")
    print(f"[schema] tables: {', '.join(agent.tables)}")
    print(HELP)

    while True:
        try:
            q = input("\nAsk> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not q:
            continue
        if q.lower() in ("exit", "quit"):
            break
        if q.lower() == "help":
            print(HELP)
            continue
        if q.lower() == "schema":
            print(agent.schema_text)
            continue

        res = agent.ask(q)
        if not res["ok"]:
            print(f"\nSorry, I could not answer that.\nReason: {res['error']}")
            if res.get("sql"):
                print(f"Last SQL tried:\n{res['sql']}")
            continue
        print(f"\nSQL used ({res['source']}, attempt {res['attempts']}):\n{res['sql']}\n")
        if res["shape"] == "empty":
            print(res["answer"])
            continue
        if res["shape"] == "single":
            print(res["answer"])
        else:
            output.show_table(res["df"])
        print(f"\nSummary: {res['summary']}")
        print(f"Saved CSV: {res['csv']}")
        if res["chart"]:
            print(f"Saved chart: {res['chart']}")


if __name__ == "__main__":
    main()
