import sqlite3
import pandas as pd
import os
import re


class ContactBook:
    def __init__(self, db_name="contacts.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                name TEXT PRIMARY KEY,
                phone TEXT,
                email TEXT
            )
        """)
        self.conn.commit()

    def validate_phone(self, phone):
        return re.match(r'^\+\d{1,3}\d{10}$', phone)

    def validate_email(self, email):
        return re.match(r'^[a-zA-Z0-9._%+-]+@gmail\.com$', email)

    def add_contact(self, name, phone, email):
        if not self.validate_phone(phone) or not self.validate_email(email):
            return False

        self.cursor.execute(
            "INSERT OR REPLACE INTO contacts VALUES (?, ?, ?)",
            (name, phone, email)
        )
        self.conn.commit()
        return True

    def view_contacts(self):
        self.cursor.execute("""
            SELECT * FROM contacts
            ORDER BY name COLLATE NOCASE ASC
        """)
        rows = self.cursor.fetchall()

        return {row[0]: {"phone": row[1], "email": row[2]} for row in rows}

    def search_contact(self, query):
        self.cursor.execute("""
            SELECT * FROM contacts
            WHERE LOWER(name) LIKE ?
            ORDER BY name COLLATE NOCASE ASC
        """, ('%' + query.lower() + '%',))

        rows = self.cursor.fetchall()

        if not rows:
            return None

        return {row[0]: {"phone": row[1], "email": row[2]} for row in rows}

    def update_contact(self, name, phone=None, email=None):
        self.cursor.execute("SELECT * FROM contacts WHERE name=?", (name,))
        if not self.cursor.fetchone():
            return False

        if phone:
            if not self.validate_phone(phone):
                return False
            self.cursor.execute("UPDATE contacts SET phone=? WHERE name=?", (phone, name))

        if email:
            if not self.validate_email(email):
                return False
            self.cursor.execute("UPDATE contacts SET email=? WHERE name=?", (email, name))

        self.conn.commit()
        return True

    def delete_contact(self, name):
        self.cursor.execute("DELETE FROM contacts WHERE name=?", (name,))
        self.conn.commit()
        return True

    def export_to_excel(self, filename="contacts.xlsx"):
        self.cursor.execute("""
            SELECT * FROM contacts
            ORDER BY name COLLATE NOCASE ASC
        """)
        rows = self.cursor.fetchall()

        df = pd.DataFrame(rows, columns=["Name", "Phone", "Email"])
        df.to_excel(filename, index=False)

    def import_from_csv(self, csv_file="contacts.csv"):
        if not os.path.exists(csv_file):
            print("CSV not found")
            return False

        df = pd.read_csv(csv_file)

        print("CSV rows:", len(df))

        for _, row in df.iterrows():
            self.cursor.execute(
                "INSERT OR REPLACE INTO contacts VALUES (?, ?, ?)",
                (row["Name"], row["Phone"], row["Email"])
            )

        self.conn.commit()

        self.cursor.execute("SELECT COUNT(*) FROM contacts")
        print("DB rows after import:", self.cursor.fetchone()[0])

        return True

    def count_contacts(self):
        self.cursor.execute("SELECT COUNT(*) FROM contacts")
        return self.cursor.fetchone()[0]