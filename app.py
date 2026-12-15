import os
import sqlite3
from datetime import date
from flask import Flask, jsonify, request
import loans as loan_rules
app = Flask(__name__)

def validate_book(data):
    errors = {}

    if not isinstance(data, dict):
        return {"body": "Request body must be a JSON object"}

    title = data.get("title")
    author = data.get("author")
    category = data.get("category")
    copies = data.get("copies")

    if not isinstance(title, str) or not title.strip():
        errors["title"] = "Title is required"
    elif len(title.strip()) > 200:
        errors["title"] = "Title must not exceed 200 characters"

    if not isinstance(author, str) or not author.strip():
        errors["author"] = "Author is required"
    elif len(author.strip()) > 200:
        errors["author"] = "Author must not exceed 200 characters"

    if category not in ["Tamil", "Fiction", "Biography", "Science"]:
        errors["category"] = "Invalid category"

    if type(copies) is not int or not 0 <= copies <= 50:
        errors["copies"] = "Copies must be a whole number between 0 and 50"

    return errors

# Database path
DB_PATH = os.environ.get("LIBRARY_DB", "library.db")


# Connect to SQLite database
def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# Initialize database
def init_db():
    if not os.path.exists(DB_PATH):
        connection = get_db()

        try:
            with open("schema.sql", "r", encoding="utf-8") as file:
                connection.executescript(file.read())

            with open("seed.sql", "r", encoding="utf-8") as file:
                connection.executescript(file.read())

            connection.commit()
            print("Database created and sample data inserted!")

        finally:
            connection.close()


# Convert database row into dictionary
def book_to_dict(row):
    return dict(row)


# GET /health
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


# GET /books
@app.route("/books", methods=["GET"])
def get_books():
    category = request.args.get("category")
    search = request.args.get("search")

    query = """
        SELECT
            books.id,
            books.title,
            books.author,
            books.category,
            books.copies,
            books.copies - COUNT(loans.id) AS available
        FROM books
        LEFT JOIN loans
            ON books.id = loans.book_id
            AND loans.returned_on IS NULL
    """

    conditions = []
    parameters = []

    if category:
        conditions.append("books.category = ? COLLATE NOCASE")
        parameters.append(category)

    if search:
        conditions.append("books.title LIKE ? COLLATE NOCASE")
        parameters.append("%" + search + "%")

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += """
        GROUP BY books.id
        ORDER BY books.id
    """

    connection = get_db()

    try:
        rows = connection.execute(query, parameters).fetchall()

        books = [book_to_dict(row) for row in rows]

        return jsonify({
            "count": len(books),
            "books": books
        }), 200

    finally:
        connection.close()


# GET /books/<id>
@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    connection = get_db()

    try:
        book = connection.execute("""
            SELECT
                books.id,
                books.title,
                books.author,
                books.category,
                books.copies,
                books.copies - COUNT(loans.id) AS available
            FROM books
            LEFT JOIN loans
                ON books.id = loans.book_id
                AND loans.returned_on IS NULL
            WHERE books.id = ?
            GROUP BY books.id
        """, (book_id,)).fetchone()

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        return jsonify(book_to_dict(book)), 200

    finally:
        connection.close()

# POST /books
@app.route("/books", methods=["POST"])
def create_book():
    expected_key = os.environ.get("LIBRARY_API_KEY", "kalvi-dev-key")

    if request.headers.get("X-API-Key") != expected_key:
        return jsonify({"error": "Invalid or missing API key"}), 401

    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json(silent=True)
    errors = validate_book(data)

    if errors:
        return jsonify({
            "error": "Validation failed",
            "details": errors
        }), 400

    title = data["title"].strip()
    author = data["author"].strip()
    category = data["category"]
    copies = data["copies"]

    connection = get_db()

    try:
        cursor = connection.execute("""
            INSERT INTO books (title, author, category, copies)
            VALUES (?, ?, ?, ?)
        """, (title, author, category, copies))

        connection.commit()
        book_id = cursor.lastrowid

        book = connection.execute("""
            SELECT books.*,
            books.copies - COUNT(
                CASE WHEN loans.returned_on IS NULL THEN 1 END
            ) AS available
            FROM books
            LEFT JOIN loans ON books.id = loans.book_id
            WHERE books.id = ?
            GROUP BY books.id
        """, (book_id,)).fetchone()

        return jsonify(dict(book)), 201

    finally:
        connection.close()


# PUT /books/<id>
@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    expected_key = os.environ.get("LIBRARY_API_KEY", "kalvi-dev-key")

    if request.headers.get("X-API-Key") != expected_key:
        return jsonify({"error": "Invalid or missing API key"}), 401

    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json(silent=True)
    errors = validate_book(data)

    if errors:
        return jsonify({
            "error": "Validation failed",
            "details": errors
        }), 400

    connection = get_db()

    try:
        existing = connection.execute(
            "SELECT id FROM books WHERE id = ?", (book_id,)
        ).fetchone()

        if existing is None:
            return jsonify({"error": "Book not found"}), 404

        connection.execute("""
            UPDATE books
            SET title = ?, author = ?, category = ?, copies = ?
            WHERE id = ?
        """, (
            data["title"].strip(),
            data["author"].strip(),
            data["category"],
            data["copies"],
            book_id
        ))

        connection.commit()

        book = connection.execute("""
            SELECT books.*,
            books.copies - COUNT(
                CASE WHEN loans.returned_on IS NULL THEN 1 END
            ) AS available
            FROM books
            LEFT JOIN loans ON books.id = loans.book_id
            WHERE books.id = ?
            GROUP BY books.id
        """, (book_id,)).fetchone()

        return jsonify(dict(book)), 200

    finally:
        connection.close()

# DELETE /books/<id>
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    expected_key = os.environ.get("LIBRARY_API_KEY", "kalvi-dev-key")
    provided_key = request.headers.get("X-API-Key")

    if provided_key != expected_key:
        return jsonify({"error": "Invalid or missing API key"}), 401

    connection = get_db()

    try:
        book = connection.execute(
            "SELECT id FROM books WHERE id = ?", (book_id,)
        ).fetchone()

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        loan = connection.execute(
            "SELECT id FROM loans WHERE book_id = ?", (book_id,)
        ).fetchone()

        if loan is not None:
            return jsonify({
                "error": "Book cannot be deleted because it has loans"
            }), 409

        connection.execute(
            "DELETE FROM books WHERE id = ?", (book_id,)
        )
        connection.commit()

        return "", 204

    finally:
        connection.close()

# JSON error handlers

# POST /loans - Borrow a book
@app.route("/loans", methods=["POST"])
def create_loan():
    expected_key = os.environ.get("LIBRARY_API_KEY", "kalvi-dev-key")

    if request.headers.get("X-API-Key") != expected_key:
        return jsonify({"error": "Invalid or missing API key"}), 401

    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    book_id = data.get("book_id")
    member_id = data.get("member_id")
    borrowed_on = data.get("borrowed_on", date.today().isoformat())

    if type(book_id) is not int or type(member_id) is not int:
        return jsonify({"error": "Valid book_id and member_id are required"}), 400

    if not isinstance(borrowed_on, str):
        return jsonify({"error": "Invalid borrowed_on date"}), 400

    try:
        date.fromisoformat(borrowed_on)
    except ValueError:
        return jsonify({"error": "Invalid borrowed_on date"}), 400

    connection = get_db()

    try:
        book = connection.execute(
            "SELECT * FROM books WHERE id = ?", (book_id,)
        ).fetchone()

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        member = connection.execute(
            "SELECT * FROM members WHERE id = ?", (member_id,)
        ).fetchone()

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        active_count = connection.execute(
            """
            SELECT COUNT(*) FROM loans
            WHERE member_id = ? AND returned_on IS NULL
            """,
            (member_id,)
        ).fetchone()[0]

        if not loan_rules.can_borrow(active_count):
            return jsonify({"error": "Member has reached the maximum of 3 active loans"}), 409

        active_book_loans = connection.execute(
            """
            SELECT COUNT(*) FROM loans
            WHERE book_id = ? AND returned_on IS NULL
            """,
            (book_id,)
        ).fetchone()[0]

        if book["copies"] - active_book_loans <= 0:
            return jsonify({"error": "No copies available"}), 409

        due_on = loan_rules.due_date(borrowed_on)

        cursor = connection.execute(
            """
            INSERT INTO loans (book_id, member_id, borrowed_on, due_on)
            VALUES (?, ?, ?, ?)
            """,
            (book_id, member_id, borrowed_on, due_on)
        )

        connection.commit()

        return jsonify({
            "id": cursor.lastrowid,
            "book_id": book_id,
            "member_id": member_id,
            "borrowed_on": borrowed_on,
            "due_on": due_on,
            "returned_on": None,
            "fine": 0
        }), 201

    finally:
        connection.close()


# POST /loans/<id>/return - Return a borrowed book
@app.route("/loans/<int:loan_id>/return", methods=["POST"])
def return_loan(loan_id):
    expected_key = os.environ.get("LIBRARY_API_KEY", "kalvi-dev-key")

    if request.headers.get("X-API-Key") != expected_key:
        return jsonify({"error": "Invalid or missing API key"}), 401

    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    returned_on = data.get("returned_on", date.today().isoformat())

    if not isinstance(returned_on, str):
        return jsonify({"error": "Invalid returned_on date"}), 400

    try:
        date.fromisoformat(returned_on)
    except ValueError:
        return jsonify({"error": "Invalid returned_on date"}), 400

    connection = get_db()

    try:
        loan = connection.execute(
            "SELECT * FROM loans WHERE id = ?", (loan_id,)
        ).fetchone()

        if loan is None:
            return jsonify({"error": "Loan not found"}), 404

        if loan["returned_on"] is not None:
            return jsonify({"error": "Loan has already been returned"}), 409

        fine = loan_rules.calculate_fine(loan["due_on"], returned_on)

        connection.execute(
            """
            UPDATE loans
            SET returned_on = ?, fine = ?
            WHERE id = ?
            """,
            (returned_on, fine, loan_id)
        )

        connection.commit()

        return jsonify({
            "id": loan_id,
            "book_id": loan["book_id"],
            "member_id": loan["member_id"],
            "borrowed_on": loan["borrowed_on"],
            "due_on": loan["due_on"],
            "returned_on": returned_on,
            "fine": fine
        }), 200

    finally:
        connection.close()


# GET /members/<id>/summary - View member loan summary
@app.route("/members/<int:member_id>/summary", methods=["GET"])
def get_member_summary(member_id):
    today = request.args.get("today", date.today().isoformat())

    try:
        date.fromisoformat(today)
    except ValueError:
        return jsonify({"error": "Invalid today date"}), 400

    connection = get_db()

    try:
        member = connection.execute(
            "SELECT id, name FROM members WHERE id = ?",
            (member_id,)
        ).fetchone()

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        member_loans = connection.execute(
            """
            SELECT due_on, returned_on, fine
            FROM loans
            WHERE member_id = ?
            """,
            (member_id,)
        ).fetchall()

        summary = loan_rules.member_summary(
            [dict(row) for row in member_loans],
            today
        )

        return jsonify({
            "member_id": member["id"],
            "name": member["name"],
            **summary
        }), 200

    finally:
        connection.close()

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405


@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)
