from api.extensions import db


class Author(db.Model):
    __tablename__ = 'authors'                                  # CREATE TABLE authors
    id = db.Column(db.Integer, primary_key=True)               # id INT AUTO_INCREMENT PRIMARY KEY
    name = db.Column(db.String(100), nullable=False)           # name VARCHAR(100) NOT NULL
    country = db.Column(db.String(60))                         # country VARCHAR(60)  (NULL allowed)
    books = db.relationship('Book', back_populates='author')   # not a column: lets author.books work

    def to_dict(self) -> dict:
        return {'id': self.id, 'name': self.name, 'country': self.country}

