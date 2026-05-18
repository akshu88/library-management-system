import datetime
import json
import shutil
from pathlib import Path


class Library:
    base = Path(__file__).parent
    database1 = base / 'books.json'
    database2 = base / 'members.json'
    database3 = base / 'transactions.json'

    def __init__(self):
        self.books = []
        self.members = []
        self.transactions = []
        self._load_data()

    def _load_data(self):
        try:
            if self.database1.exists():
                with open(self.database1) as fs:
                    self.books = json.load(fs)
            if self.database2.exists():
                with open(self.database2) as fs:
                    self.members = json.load(fs)
            if self.database3.exists():
                with open(self.database3) as fs:
                    self.transactions = json.load(fs)
        except Exception as err:
            print(f"An error occurred: {err}")

    def __update(self):
        # Backup before overwriting
        if self.database2.exists():
            shutil.copy(self.database2, str(self.database2) + ".backup")

        with open(self.database1, 'w') as fs:
            json.dump(self.books, fs, indent=2)
        with open(self.database2, 'w') as fs:
            json.dump(self.members, fs, indent=2)
        with open(self.database3, 'w') as fs:
            json.dump(self.transactions, fs, indent=2)

    def add_book(self):
        data = {
            "title": input("Enter the title of the book :- ").strip(),
            "author": input("Enter the name of the author :- ").strip(),
            "genre": input("Enter the genre of the book :- ").strip(),
            "totalCopies": 0,
            "availableCopies": 0
        }

        copies = input("Enter the number of copies :- ").strip()

        if copies.isdigit():
            data["totalCopies"] = int(copies)
            data["availableCopies"] = int(copies)
            self.books.append(data)
            self.__update()
            print("Book added successfully!")
        else:
            print("Total copies must be a number!")

    def remove_book(self):
        title = input("Enter the title of the book you want to remove :- ").strip()

        for book in self.books[:]:
            if book['title'].lower() == title.lower():
                self.books.remove(book)
                self.__update()
                print("Book removed successfully!")
                return

        print("Book not found in the library.")

    def update_book(self):
        title = input("Enter the title of the book you want to update :- ").strip()

        for book in self.books:
            if book['title'].lower() == title.lower():
                field = input("What do you want to update? (title/author/genre/copies): ").strip().lower()

                if field == 'title':
                    book['title'] = input("Enter new title :- ").strip()
                elif field == 'author':
                    book['author'] = input("Enter new author :- ").strip()
                elif field == 'genre':
                    book['genre'] = input("Enter new genre :- ").strip()
                elif field == 'copies':
                    new_copies = input("Enter new total copies :- ").strip()
                    if new_copies.isdigit():
                        # Preserve how many are currently borrowed
                        borrowed = book['totalCopies'] - book['availableCopies']
                        book['totalCopies'] = int(new_copies)
                        book['availableCopies'] = int(new_copies) - borrowed
                    else:
                        print("Copies must be a number!")
                        return
                else:
                    print("Invalid field!")
                    return

                self.__update()
                print("Book updated successfully!")
                return

        print("Book not found!")

    def view(self):
        if not self.books:
            print("No books in the library.")
            return
        print("\nLibrary Books\n")
        for book in self.books:
            print(f"Title : {book['title']}, Total : {book['totalCopies']}, Available : {book['availableCopies']}")

    def add_member(self):
        name = input("Enter your name :- ").strip()
        email = input("Enter your email :- ").strip()

        for member in self.members:
            if member["email"] == email:
                print("A member with this email already exists!")
                return

        data2 = {
            "id": (max(m["id"] for m in self.members) + 1) if self.members else 1,
            "name": name,
            "email": email,
            "borrowedBooks": []
        }

        self.members.append(data2)
        self.__update()
        print(f"Member added! Your ID is {data2['id']}")

    def borrow_book(self):
        try:
            member_id = int(input("Enter your member ID :- "))
        except ValueError:
            print("Invalid ID!")
            return

        title = input("Enter the title of the book you want to borrow :- ").strip().lower()

        member = None
        for m in self.members:
            if m["id"] == member_id:
                member = m
                break

        if member is None:
            print("Member not found!")
            return

        book = None
        for b in self.books:
            if b["title"].strip().lower() == title:
                book = b
                break

        if book is None:
            print("Book not found!")
            return
        if book["availableCopies"] == 0:
            print("No available copies!")
            return
        if book["title"] in member["borrowedBooks"]:
            print("You have already borrowed this book!")
            return

        book["availableCopies"] -= 1
        member["borrowedBooks"].append(book["title"])

        # to record transaction
        self.transactions.append({
            "type" : "borrow",
            "member_id" : member_id,
            "member_name" : member["name"],
            "book_title" : book["title"],
            "date" : str(datetime.date.today()) 
        })
        self.__update()
        print(f"Successfully borrowed '{book['title']}'!")

    def return_book(self):
        try:
            member_id = int(input("Enter your member ID :- "))
        except ValueError:
            print("Invalid ID!")
            return

        member = None
        for m in self.members:
            if m["id"] == member_id:
                member = m
                break

        if member is None:
            print("Member not found!")
            return

        if not member["borrowedBooks"]:
            print("You have no borrowed books!")
            return

        print("\nYour borrowed books:")
        for b in member["borrowedBooks"]:
            print(f"  - {b}")

        title = input("Enter the title of the book you want to return :- ").strip().lower()

        for borrowed in member["borrowedBooks"]:
            if borrowed.strip().lower() == title:
                for book in self.books:
                    if book["title"].strip().lower() == title:
                        book["availableCopies"] += 1
                        break
                member["borrowedBooks"].remove(borrowed)

                # to record transaction
                self.transactions.append({
                    "type" : "return",
                    "member_id" : member_id,
                    "member_name" : member["name"],
                    "book_title" : borrowed,
                    "date" : str(datetime.date.today()) 
                })
                self.__update()
                print(f"Successfully returned '{borrowed}'!")
                return

        print("You haven't borrowed this book!")

    def view_transactions(self):
        if not self.transactions:
            print("No transactions yet!")
            return
        print("\nTransaction History\n")
        for t in self.transactions:
            print(f"[{t['date']}] {t['type'].upper()} - {t['member_name']} → {t['book_title']}")


# ── Main Program ──────────────────────────────────────────────
user = Library()

while True:
    print("\nPress 1 to add a new book")
    print("Press 2 to remove a book")
    print("Press 3 to update book details")
    print("Press 4 to view all the books")
    print("Press 5 to exit!")
    print("Press 6 to add a member")
    print("Press 7 to borrow a book")
    print("Press 8 to return a book")
    print("Press 9 to view transaction history")

    try:
        check = int(input("Enter your choice :- "))
    except ValueError:
        print("Please enter a valid number.")
        continue

    if check == 1:
        user.add_book()
    elif check == 2:
        user.remove_book()
    elif check == 3:
        user.update_book()
    elif check == 4:
        user.view()
    elif check == 5:
        print("Thank you for visiting the library system. BYE!")
        break
    elif check == 6:
        user.add_member()
    elif check == 7:
        user.borrow_book()
    elif check == 8:
        user.return_book()
    elif check == 9:
        user.view_transactions()
    else:
        print("Invalid choice! Please enter a number between 1 and 9.")
        