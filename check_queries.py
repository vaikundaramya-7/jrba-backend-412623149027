
import sqlite3

connection = sqlite3.connect("library.db")
connection.row_factory = sqlite3.Row

with open("queries.sql", "r", encoding="utf-8") as file:
    sql_content = file.read()

queries = sql_content.split(";")

for query in queries:
    query = query.strip()

    if not query:
        continue

    # Get the Q number from the comment
    question = "SQL Query"
    for line in query.splitlines():
        if line.strip().startswith("-- Q"):
            question = line.strip()
            break

    print("\n" + "=" * 50)
    print(question)
    print("=" * 50)

    cursor = connection.execute(query)

    for row in cursor.fetchall():
        print(dict(row))

connection.close()
