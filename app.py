import sqlite3

DB_PATH = 'bookstore_project.db'

def setup_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Drop tables to ensure a clean start
    cursor.execute('DROP TABLE IF EXISTS Books')
    cursor.execute('DROP TABLE IF EXISTS Genres')
    cursor.execute('DROP TABLE IF EXISTS Conditions')

    # Create the tables
    cursor.execute('''
        CREATE TABLE Genres (
            GenreID INTEGER PRIMARY KEY,
            GenreName TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE Conditions (
            ConditionID INTEGER PRIMARY KEY,
            ConditionLabel TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE Books (
            BookID INTEGER PRIMARY KEY,
            Title TEXT NOT NULL,
            Author TEXT NOT NULL,
            GenreID INTEGER,
            ConditionID INTEGER,
            QuantityInStock INTEGER,
            SellingPrice REAL,
            FOREIGN KEY (GenreID) REFERENCES Genres (GenreID),
            FOREIGN KEY (ConditionID) REFERENCES Conditions (ConditionID)
        )
    ''')

    # Insert sample data
    genres = [('Fantasy',), ('Sci-Fi',), ('Mystery',)]
    cursor.executemany('INSERT INTO Genres (GenreName) VALUES (?)', genres)

    conditions = [('New',), ('Used - Good',), ('Used - Fair',)]
    cursor.executemany('INSERT INTO Conditions (ConditionLabel) VALUES (?)', conditions)

    books = [
        ('The Lord of the Rings', 'J.R.R. Tolkien', 1, 1, 5, 25.50),
        ('A Game of Thrones', 'George R.R. Martin', 1, 2, 2, 15.00),
        ('Dune', 'Frank Herbert', 2, 1, 3, 20.00),
        ('Ender\'s Game', 'Orson Scott Card', 2, 2, 1, 12.00),
        ('The Da Vinci Code', 'Dan Brown', 3, 1, 8, 18.75),
        ('Sherlock Holmes', 'Arthur Conan Doyle', 3, 3, 0, 8.50)
    ]
    cursor.executemany('INSERT INTO Books (Title, Author, GenreID, ConditionID, QuantityInStock, SellingPrice) VALUES (?, ?, ?, ?, ?, ?)', books)

    conn.commit()
    conn.close()
    print("Database 'bookstore_project.db' created and populated successfully.")

if __name__ == '__main__':
    setup_database()