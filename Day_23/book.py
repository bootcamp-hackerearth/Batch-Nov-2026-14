from api.extensions import db

class Book(db.Model):
    __tablename__ = 'books'
    __table_args__ = (db.CheckConstraint('published_year BETWEEN 1450 AND 2100'),)  # the CHECK from Day 19
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    published_year = db.Column(db.Integer, nullable=False)
    isbn = db.Column(db.String(20), nullable=False, unique=True)
    price = db.Column(db.Numeric(6, 2))
    author_id = db.Column(db.Integer, db.ForeignKey('authors.id', ondelete='RESTRICT'), nullable=False)
    author = db.relationship('Author', back_populates='books')    # book.author
    reviews = db.relationship('Review', back_populates='book')    # book.reviews

    def to_dict(self) -> dict:
        return {'id': self.id, 'title': self.title, 'published_year': self.published_year,
                'isbn': self.isbn, 'price': float(self.price) if self.price is not None else None,
                'author_id': self.author_id}
