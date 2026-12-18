"""Chooses an output format from the result shape and writes CSV / PNG / log."""
import json
import os
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from tabulate import tabulate

OUT_DIR = "outputs"
LOG_FILE = "query_log.jsonl"


def result_shape(df):
    if df.shape == (1, 1):
        return "single"
    if df.shape[1] == 2 and len(df) > 1 and pd.api.types.is_numeric_dtype(df.iloc[:, 1]):
        first = df.iloc[:, 0].astype(str)
        if first.str.match(r"^\d{4}-\d{2}(-\d{2})?$").all():
            return "date_number"
        return "category_number"
    return "table"


def show_table(df, max_rows=25):
    shown = df.head(max_rows)
    print(tabulate(shown, headers="keys", tablefmt="psql", showindex=False))
    if len(df) > max_rows:
        print(f"... {len(df) - max_rows} more rows (full result saved to CSV)")


def save_csv(df):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"result_{datetime.now():%Y%m%d_%H%M%S_%f}.csv")
    df.to_csv(path, index=False)
    return path


def save_chart(df, shape, title):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"chart_{datetime.now():%Y%m%d_%H%M%S_%f}.png")
    x, y = df.columns[0], df.columns[1]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    if shape == "date_number":
        ax.plot(df[x].astype(str), df[y], marker="o")
    else:
        d = df.head(20)
        ax.bar(d[x].astype(str), d[y])
    ax.set_title(title[:80])
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def log_query(question, sql, outcome, rows=None):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps({"time": datetime.now().isoformat(timespec="seconds"),
                            "question": question, "sql": sql, "outcome": outcome,
                            "rows": rows}) + "\n")
