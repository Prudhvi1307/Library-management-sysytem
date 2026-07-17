"""
models.py
----------
This file defines the database models (tables) for the Library Management
System using SQLAlchemy ORM.

There are two models:
1. Book        -> stores information about every book in the library
2. IssuedBook  -> stores information about books issued to students
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

# Single shared SQLAlchemy instance used across the whole app
db = SQLAlchemy()


class Book(db.Model):
    """Represents a single book entry in the library."""

    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True)              # Auto ID
    title = db.Column(db.String(150), nullable=False)          # Book Name
    author = db.Column(db.String(100), nullable=False)         # Author
    category = db.Column(db.String(100), nullable=False)       # Category
    isbn = db.Column(db.String(50), nullable=False, unique=True)  # ISBN
    publisher = db.Column(db.String(100), nullable=False)      # Publisher
    quantity = db.Column(db.Integer, nullable=False, default=1)     # Total copies
    available = db.Column(db.Integer, nullable=False, default=1)    # Available copies
    shelf = db.Column(db.String(50), nullable=False)            # Shelf Number
    date_added = db.Column(db.DateTime, default=datetime.utcnow)  # Date Added

    # Relationship: one book can have many issue records.
    # cascade="all, delete-orphan" ensures that if a book is deleted,
    # its related issue/return history is deleted too (avoids FK errors).
    issues = db.relationship("IssuedBook", backref="book", lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Book {self.title}>"


class IssuedBook(db.Model):
    """Represents an issue/return transaction for a book."""

    __tablename__ = "issued_books"

    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(100), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)
    issue_date = db.Column(db.Date, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date, nullable=True)
    # status can be: "Issued" or "Returned"
    status = db.Column(db.String(20), nullable=False, default="Issued")

    def __repr__(self):
        return f"<IssuedBook {self.student_name} - Book#{self.book_id}>"
