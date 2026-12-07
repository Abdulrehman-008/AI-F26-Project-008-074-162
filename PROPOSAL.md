# Text-to-SQL Data Analyst Agent
 
## Team
| Name        | Roll Number        | GitHub                        |
| ----------- | ------------------ | ----------------------------- |
| [Abdul Rehman] | [24014119-008] | [https://github.com/Abdulrehman-008] |
| [Sher Bano] | [24014119-035] | [https://github.com/Bano123-hub] |
| [Areeba Mushtaq] | [24014119-074] | [https://github.com/24014119-074] |
| [Memoona Dar ] | [24014119-162] | [https://github.com/memoonadar2005-dev] |


## Idea

The idea of our project is to develop a Text-to-SQL Data Analyst Agent that allows users to interact with databases using simple natural language instead of writing SQL queries manually.

Users can ask questions in everyday English, and the AI agent will understand their requests and convert them into appropriate SQL queries. The generated queries will be used to retrieve the required information from the database. The agent will then present the results in a clear and understandable format.

This project aims to make database access easier for non-technical users, save time, reduce the need for manual SQL coding, and help users analyze data more efficiently.

## Agent Design
**What it perceives (input):** The user's question typed in the terminal (for example, "Which 5 products earned the most revenue last month?") and the database itself. On start-up the agent reads the schema with SQLite's `PRAGMA` commands: table names, column names and types, foreign keys, and a few sample rows per table.

**How it decides:**
1.It sends the question and the schema to an LLM, which writes a SQL query.
2. A safety validator checks the query with fixed rules: only one statement, it must be `SELECT`, no `DROP`, `DELETE`, `UPDATE`, `INSERT` or `PRAGMA`, and only tables that exist in the schema.
3. If the query is rejected or SQLite returns an error, the agent sends the error back to the LLM and asks for a corrected query, up to 3 attempts.
4. After a successful run, it checks the shape of the result to choose the output: a single number is shown as a sentence, a category and number column becomes a bar chart, and a date and number column becomes a line chart. Everything else is shown as a table.

**What it does (output / action):** It prints the result table and the SQL used, writes a short plain-English summary of the answer, saves the result to a CSV file, saves a chart as a PNG when it fits the data, and appends the question, SQL and outcome to a query log.

### Diagram

```mermaid
flowchart TD
    A["Start: python main.py"] --> B["Connect to SQLite and read schema and sample rows"]
    B --> C["User types a question in English"]
    C --> D["LLM writes a SQL query from the question and schema"]
    D --> E{"Safety check: single SELECT on known tables?"}
    E -- "No" --> F{"Attempts left?"}
    E -- "Yes" --> G["Run query on the database"]
    G --> H{"Query ran without error?"}
    H -- "No" --> F
    F -- "Yes" --> I["Send error to LLM and ask for a corrected query"]
    I --> D
    F -- "No" --> J["Tell user the question could not be answered and show why"]
    H -- "Yes" --> K{"Result shape?"}
    K -- "Single value" --> L["Show answer as a sentence"]
    K -- "Category and number" --> M["Show table and bar chart"]
    K -- "Date and number" --> N["Show table and line chart"]
    K -- "Other" --> O["Show table only"]
    L --> P["LLM writes short summary, save CSV and query log"]
    M --> P
    N --> P
    O --> P
    P --> C
    J --> C
