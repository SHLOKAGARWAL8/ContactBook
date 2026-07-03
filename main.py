from contact_book import ContactBook
import re


def menu():
    print("\n==============================")
    print("      CONTACT BOOK")
    print("==============================")
    print("1. Add Contact")
    print("2. View Contacts")
    print("3. Search Contact")
    print("4. Update Contact")
    print("5. Delete Contact")
    print("6. Exit")
    print("===============================")


def get_phone():
    while True:
        phone = input("Phone (+countrycodeXXXXXXXXXX): ")
        if re.match(r'^\+\d{1,3}\d{10}$', phone):
            return phone
        print("Invalid phone format")


def get_email():
    while True:
        email = input("Email (@gmail.com): ")
        if re.match(r'^[a-zA-Z0-9._%+-]+@gmail\.com$', email):
            return email
        print("Invalid email format")


def print_contact(name, info):
    print("\nName:", name)
    print("Phone:", info["phone"])
    print("Email:", info["email"])
    print("-------------------")


def main():
    book = ContactBook()

    # 🔥 FIX: AUTO IMPORT (THIS FIXES YOUR EMPTY DB ISSUE)
    book.import_from_csv("contacts.csv")

    print("Total contacts loaded:", book.count_contacts())

    while True:
        menu()
        choice = input("Enter choice: ")

        if choice == "1":
            name = input("Name: ")
            phone = get_phone()
            email = get_email()

            print("Added" if book.add_contact(name, phone, email) else "Failed")

        elif choice == "2":
            data = book.view_contacts()

            if not data:
                print("No contacts found")
            else:
                for n, i in data.items():
                    print_contact(n, i)

        elif choice == "3":
            q = input("Search name: ")
            res = book.search_contact(q)

            if res:
                for n, i in res.items():
                    print_contact(n, i)
            else:
                print("No results")

        elif choice == "4":
            name = input("Name: ")
            phone = input("New phone (blank skip): ")
            email = input("New email (blank skip): ")

            ok = book.update_contact(
                name,
                phone if phone else None,
                email if email else None
            )

            print("Updated" if ok else "Failed")

        elif choice == "5":
            name = input("Name: ")
            print("Deleted" if book.delete_contact(name) else "Not found")

        elif choice == "6":
            book.export_to_excel()
            print("Exported")

        elif choice == "7":
            break

        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()