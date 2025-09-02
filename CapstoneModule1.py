import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import mysql.connector as mysql
import os
from tabulate import tabulate

config = {
  'user': 'root',
  'password': 'Vincentsql123',
  'host': 'localhost',
  'port': 3306,
  'database': 'Library',
  'raise_on_warnings': True,
  'autocommit': False
}

cnx = mysql.connect(**config)
cursor = cnx.cursor()

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def view_books():
    clear_screen()

    query = """
        SELECT
            B.BookID,
            B.Title,
            B.ISBN,
            GROUP_CONCAT(A.Name SEPARATOR ', ') AS Author,
            C.Name AS Category,
            P.Name AS Publisher,
            B.PublicationYear AS 'Publication Year',
            B.NumPages AS 'Total Pages',
            (SELECT COUNT(CopyID) FROM BookCopies WHERE BookCopies.BookID = B.BookID AND BookCopies.Status = 'Available') AS 'Available Copies'
        FROM Books AS B
        LEFT JOIN BookAuthors AS BA ON B.BookID = BA.BookID
        LEFT JOIN Authors AS A ON BA.AuthorID = A.AuthorID
        LEFT JOIN Categories AS C ON B.CategoryID = C.CategoryID
        LEFT JOIN Publishers AS P ON B.PublisherID = P.PublisherID
        GROUP BY B.BookID
        ORDER BY B.Title;
    """
    
    cursor.execute(query)
    results = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    df = pd.DataFrame(results, columns=columns)
    
    print(tabulate(df.drop(columns=['BookID']), headers='keys', tablefmt='psql', showindex=False))
    print("\n")

    while True:
        print("1. Filter Books")
        print("2. Sort Books")
        print("3. View Book's Description")
        print("4. Return to Manage Books Menu")
        
        try:
            menu = int(input("> "))
        except ValueError:
            print("Invalid input, please enter a number.")
            continue

        if menu == 1:
            filter_options = ["Title", "Author", "Category", "Publisher", "Publication Year"]
            filter_by = input(f"Filter by ({'/'.join(filter_options)}): ").title()
            if filter_by not in filter_options:
                print("Invalid filter option.\n")
                continue

            filter_value = input(f"Enter {filter_by}: ")
            filtered_df = df[df[filter_by].astype(str).str.contains(filter_value, case=False, na=False)]
            
            clear_screen()
            if filtered_df.empty:
                print("No book matches the filter.\n")
            else:
                print(tabulate(filtered_df.drop(columns=['BookID']), headers='keys', tablefmt='psql', showindex=False))
            input("\nPress Enter to continue...")
            view_books() 
            break
        
        elif menu == 2:
            sort_options = ['Publication Year', 'Total Pages', 'Available Copies', 'Title']
            sort_by = input(f"Sort by ({'/'.join(sort_options)}): ").title()
            if sort_by not in sort_options:
                print("Invalid sort option.\n")
                continue

            sort_value = input("Sort order (asc/desc): ").lower()
            if sort_value not in ['asc', 'desc']:
                print("Invalid sort. Pick between asc and desc.\n")
                continue
            
            ascending = True if sort_value == 'asc' else False
            sorted_df = df.sort_values(by=sort_by, ascending=ascending)
            
            clear_screen()
            print(tabulate(sorted_df.drop(columns=['BookID']), headers='keys', tablefmt='psql', showindex=False))
            input("\nPress Enter to continue...")
            view_books()
            break

        elif menu == 3:
            selected_book = input("Enter the title of the book to view its description: ")
            description_query = "SELECT Description FROM Books WHERE Title = %s"
            cursor.execute(description_query, (selected_book,))
            description_result = cursor.fetchone()

            if description_result and description_result[0]:
                print(f"\nDescription of '{selected_book}':\n{description_result[0]}\n")
            else:
                print("Book not found or has no description.\n")
            input("Press Enter to continue...")
            view_books()
            break
        
        elif menu == 4:
            break
        else:
            print("Invalid menu. Please enter a number between 1 and 4.\n")

def add_book():
    clear_screen()
    print("Add New Book\n")

    title = input("Title: ")
    isbn = input("ISBN: ")
    authors_input = input("Author(s) (separate with a comma if more than one): ")
    category_name = input("Category: ")
    publisher_name = input("Publisher: ")
    publication_year = input("Publication Year: ")
    num_pages = input("Number of Pages: ")
    book_copies = input("Number of Copies: ")
    description = input("Description: ")

    try:
        if cnx.in_transaction:
            cnx.rollback()
        
        cnx.start_transaction()

        category_name = category_name.strip().title()
        cursor.execute("SELECT CategoryID FROM Categories WHERE Name = %s", (category_name,))
        result = cursor.fetchone()
        if result:
            category_id = result[0]
        else:
            cursor.execute("INSERT INTO Categories (Name) VALUES (%s)", (category_name,))
            category_id = cursor.lastrowid

        publisher_name = publisher_name.strip().title()
        cursor.execute("SELECT PublisherID FROM Publishers WHERE Name = %s", (publisher_name,))
        result = cursor.fetchone()
        if result:
            publisher_id = result[0]
        else:
            cursor.execute("INSERT INTO Publishers (Name) VALUES (%s)", (publisher_name,))
            publisher_id = cursor.lastrowid

        insert_book_query = """
            INSERT INTO Books(Title, ISBN, CategoryID, PublisherID, PublicationYear, NumPages, Description) 
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(insert_book_query, (title, isbn, category_id, publisher_id, publication_year, num_pages, description))
        book_id = cursor.lastrowid

        authors_list = [author.strip() for author in authors_input.split(',')]
        for author_name in authors_list:
            author_name = author_name.strip().title()
            cursor.execute("SELECT AuthorID FROM Authors WHERE Name = %s", (author_name,))
            result = cursor.fetchone()
            if result:
                author_id = result[0]
            else:
                cursor.execute("INSERT INTO Authors (Name) VALUES (%s)", (author_name,))
                author_id = cursor.lastrowid
            cursor.execute("INSERT INTO BookAuthors(BookID, AuthorID) VALUES (%s, %s)", (book_id, author_id))

        for _ in range(int(book_copies)):
            cursor.execute("INSERT INTO BookCopies(BookID, Status) VALUES (%s, 'Available')", (book_id,))
        
        cnx.commit()
        print("\nBook added successfully!")

    except (mysql.Error, ValueError) as err:
        if cnx.in_transaction:
            cnx.rollback()
        print(f"\nError: Failed to add book. {err}")
    
    input("Press Enter to return...")

def update_book():
    clear_screen()

    query = """
        SELECT
            B.BookID,
            B.Title,
            B.ISBN,
            GROUP_CONCAT(A.Name SEPARATOR ', ') AS Author,
            C.Name AS Category,
            P.Name AS Publisher,
            B.PublicationYear AS 'Publication Year',
            B.NumPages AS 'Total Pages'
        FROM Books AS B
        LEFT JOIN BookAuthors AS BA ON B.BookID = BA.BookID
        LEFT JOIN Authors AS A ON BA.AuthorID = A.AuthorID
        LEFT JOIN Categories AS C ON B.CategoryID = C.CategoryID
        LEFT JOIN Publishers AS P ON B.PublisherID = P.PublisherID
        GROUP BY B.BookID
        ORDER BY B.Title;
    """
    
    df = pd.read_sql(query, cnx)
    print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))
    
    try:
        book_id = int(input("\nEnter the ID of the book you want to update: "))
        if book_id not in df['BookID'].values:
            print("Book ID not found.")
            input("Press Enter...")
            return
    except ValueError:
        print("Invalid ID input.")
        input("Press Enter...")
        return
    
    print("\nWhat would you like to update?")
    print("1. Title")
    print("2. ISBN")
    print("3. Author")
    print("4. Category")
    print("5. Publisher")
    print("6. Publication Year")
    print("7. Total Pages")
    
    try:
        choice = int(input("\nSelect option (1-8): "))
    except ValueError:
        print("Invalid choice.")
        input("Press Enter...")
        return

    update_options = {
        1: ("Title", "Title"),
        2: ("ISBN", "ISBN"),
        3: ("Author", "Author"),
        4: ("Category", "Category"),
        5: ("Publisher", "Publisher"),
        6: ("Publication Year", "PublicationYear"),
        7: ("Total Pages", "NumPages"),
    }

    if choice not in update_options:
        print("Invalid choice.")
        input("Press Enter...")
        return

    field_name, db_field = update_options[choice]
    new_value = input(f"Enter new {field_name}: ")

    try:
        if cnx.in_transaction:
            cnx.rollback()
            
        cnx.start_transaction()

        if choice == 3:  
            cursor.execute("DELETE FROM BookAuthors WHERE BookID = %s", (book_id,))
            
            authors_list = [author.strip() for author in new_value.split(',')]
            for author_name in authors_list:
                author_name = author_name.strip().title()
                cursor.execute("SELECT AuthorID FROM Authors WHERE Name = %s", (author_name,))
                res = cursor.fetchone()
                if res:
                    author_id = res[0]
                else:
                    cursor.execute("INSERT INTO Authors (Name) VALUES (%s)", (author_name,))
                    author_id = cursor.lastrowid
                
                cursor.execute("INSERT INTO BookAuthors(BookID, AuthorID) VALUES (%s, %s)", (book_id, author_id))
                
        elif choice == 4:  
            category_name = new_value.strip().title()
            cursor.execute("SELECT CategoryID FROM Categories WHERE Name = %s", (category_name,))
            result = cursor.fetchone()
            if result:
                category_id = result[0]
            else:
                cursor.execute("INSERT INTO Categories (Name) VALUES (%s)", (category_name,))
                category_id = cursor.lastrowid
            cursor.execute("UPDATE Books SET CategoryID = %s WHERE BookID = %s", (category_id, book_id))
            
        elif choice == 5:  
            publisher_name = new_value.strip().title()
            cursor.execute("SELECT PublisherID FROM Publishers WHERE Name = %s", (publisher_name,))
            result = cursor.fetchone()
            if result:
                publisher_id = result[0]
            else:
                cursor.execute("INSERT INTO Publishers (Name) VALUES (%s)", (publisher_name,))
                publisher_id = cursor.lastrowid
            cursor.execute("UPDATE Books SET PublisherID = %s WHERE BookID = %s", (publisher_id, book_id))
            
        else:  
            cursor.execute(f"UPDATE Books SET {db_field} = %s WHERE BookID = %s", (new_value, book_id))

        cnx.commit()
        print(f"\n{field_name} updated successfully!")

    except (mysql.Error, ValueError) as err:
        if cnx.in_transaction:
            cnx.rollback()
        print(f"\nError: Update failed. {err}")
    
    input("Press Enter to return...")


def delete_book():
    clear_screen()
    query = "SELECT BookID, Title, ISBN, (SELECT GROUP_CONCAT(Name SEPARATOR ', ') FROM Authors A JOIN BookAuthors BA ON A.AuthorID = BA.AuthorID WHERE BA.BookID = B.BookID) AS Author FROM Books B ORDER BY Title;"
    df = pd.read_sql(query, cnx)
    print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))

    try:
        book_id_to_delete = int(input("\nEnter the ID of the book you want to delete: "))
        if book_id_to_delete not in df['BookID'].values:
            print("Book ID not found.")
            input("Press Enter...")
            return
        
        title = df[df['BookID'] == book_id_to_delete]['Title'].iloc[0]
        confirm = input(f"Are you sure you want to delete '{title}'? (y/n): ").lower()
        if confirm == 'y':
            cursor.execute("DELETE FROM Books WHERE BookID = %s", (book_id_to_delete,))
            cnx.commit()
            print("\nBook deleted successfully.")
        else:
            print("\nDeletion cancelled.")

    except (ValueError, mysql.Error) as err:
        cnx.rollback()
        print(f"\nError: {err}")
    
    input("Press Enter to return...")

def view_book_analytics():
    clear_screen()

    print("Top 5 Most Popular Books\n")

    query = """
            SELECT B.Title, COUNT(L.LoanID) AS LoanCount
            FROM Loans AS L
            JOIN BookCopies AS BC ON L.CopyID = BC.CopyID
            JOIN Books AS B ON BC.BookID = B.BookID
            GROUP BY B.Title
            ORDER BY LoanCount DESC
            LIMIT 5;
    """

    df = pd.read_sql(query, cnx)

    if df.empty:
        print("No loan data available for analysis.")
    else:
        plt.figure(figsize=(10, 6))
        sns.barplot(x='LoanCount', y='Title', data=df, palette='viridis')
        plt.title('Top 5 Most Borrowed Books', fontsize=16)
        plt.xlabel('Number of Loans')
        plt.ylabel('Book Title')
        plt.tight_layout()
        plt.show()

    input("\nPress Enter to return...")

def blacklist_user():
    clear_screen()
    df = pd.read_sql("SELECT UserID, Username, Email FROM Users WHERE RoleID=2", cnx)
    print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))
    
    try:
        user_id = int(input("\nEnter the user ID to blacklist: "))
        confirm = input(f"Are you sure you want to blacklist the user with ID {user_id}? (y/n): ").lower()
        if confirm == 'y':
            cursor.execute("DELETE FROM Users WHERE UserID = %s AND RoleID = 2", (user_id,))
            cnx.commit()
            if cursor.rowcount > 0:
                print("User blacklisted successfully.")
            else:
                print("User not found.")
        else:
            print("Blacklist cancelled.")
    except (ValueError, mysql.Error) as err:
        cnx.rollback()
        print(f"Error: {err}")
    
    input("\nPress Enter to return...")

def view_users():
    clear_screen()
    print("Users")

    query = """
        SELECT 
            UserID, 
            Username, 
            Email, 
            PhoneNumber AS 'Phone Number', 
            RegistrationDate AS 'Registration Date' 
        FROM Users 
        WHERE RoleID = 2 
        ORDER BY Username;
    """

    try:
        df = pd.read_sql(query, cnx)
        if df.empty:
            print("No user found!\n")
            return
    except Exception as e:
        print(f"Error: {e}")
        input("\nPress Enter to return...")
        return

    while True:
        clear_screen()

        print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))
        print("\n")
        
        print("1. Filter Users\n")
        print("2. Sort Users\n")
        print("3. Return to Manage Users Menu\n")
        
        try:
            menu = int(input("> "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            continue

        if menu == 1:
            filter_options = ["Username", "Email"]
            filter_by = input(f"Filter by ({'/'.join(filter_options)}): ").title()
            if filter_by not in filter_options:
                print("Invalid filter option.\n")
                input("Press Enter to continue...")
                continue

            filter_value = input(f"Enter search for {filter_by}: ")
            filtered_df = df[df[filter_by].astype(str).str.contains(filter_value, case=False, na=False)]
            
            clear_screen()
            print(f"Filtered Results for '{filter_value}' in {filter_by}\n")
            if filtered_df.empty:
                print("No user matches the filter.\n")
            else:
                print(tabulate(filtered_df, headers='keys', tablefmt='psql', showindex=False))
            input("\nPress Enter to return to the full list...")

        elif menu == 2:
            sort_options = ['UserID', 'Username', 'Email', 'Registration Date']
            sort_by_input = input(f"Sort by ({'/'.join(sort_options)}): ").title()
            
            sort_by_col = None
            if sort_by_input == 'Registration Date':
                sort_by_col = 'Registration Date'
            elif sort_by_input in sort_options:
                sort_by_col = sort_by_input

            if not sort_by_col:
                print("Invalid sort option.\n")
                input("Press Enter to continue...")
                continue

            sort_value = input("Sort order (asc/desc): ").lower()
            if sort_value not in ['asc', 'desc']:
                print("Invalid sort order.\n")
                input("Press Enter to continue...")
                continue
            
            ascending = True if sort_value == 'asc' else False
            sorted_df = df.sort_values(by=sort_by_col, ascending=ascending)
            print(tabulate(sorted_df, headers='keys', tablefmt='psql', showindex=False))
            input("\nPress Enter to return to the full list...")

        elif menu == 3:
            break
        else:
            print("Invalid menu. Please enter a number between 1 and 3.\n")



def update_users():
    clear_screen()
    print("Update User\n")

    query = """
        SELECT 
            UserID, 
            Username, 
            Password,
            Email, 
            PhoneNumber,
            RegistrationDate
        FROM Users 
        WHERE RoleID = 2 
        ORDER BY Username;
    """
    
    df = pd.read_sql(query, cnx)
    print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))
    
    try:
        user_id = int(input("\nEnter the ID of the user you want to update: "))
        if user_id not in df['UserID'].values:
            print("User ID not found.")
            input("Press Enter...")
            return
    except ValueError:
        print("Invalid ID input.")
        input("Press Enter...")
        return
    
    print("\nWhat would you like to update?")
    print("1. Username")
    print("2. Password")
    print("3. Email")
    print("4. Phone Number")
    print("5. Registration Date")
    
    try:
        choice = int(input("\nSelect option (1-5): "))
    except ValueError:
        print("Invalid choice.")
        input("Press Enter...")
        return

    update_options = {
        1: ("Username", "Username"),
        2: ("Password", "Password"),
        3: ("Email", "Email"),
        4: ("Phone Number", "PhoneNumber"),
        5: ("Registration Date", "RegistrationDate")
    }

    if choice not in update_options:
        print("Invalid choice.")
        input("Press Enter...")
        return

    field_name, db_field = update_options[choice]
    new_value = input(f"Enter new {field_name}: ")

    try:
        cursor.execute(f"UPDATE Users SET {db_field} = %s WHERE UserID = %s", (new_value, user_id))
        cnx.commit()
        print(f"\n{field_name} updated successfully!")

    except mysql.Error as err:
        cnx.rollback()
        print(f"\nError: Update failed. {err}")
    
    input("Press Enter to return...")

def view_book_statistics():
    clear_screen()
    print("Statistical Data of Books\n")

    query = """
        SELECT
            B.PublicationYear AS 'Publication Year',
            B.NumPages AS 'Total Pages',
            (SELECT COUNT(CopyID) FROM BookCopies WHERE BookCopies.BookID = B.BookID AND BookCopies.Status = 'Available') AS 'Available Copies'
        FROM Books AS B
        LEFT JOIN BookAuthors AS BA ON B.BookID = BA.BookID
        LEFT JOIN Authors AS A ON BA.AuthorID = A.AuthorID
        LEFT JOIN Categories AS C ON B.CategoryID = C.CategoryID
        LEFT JOIN Publishers AS P ON B.PublisherID = P.PublisherID
        GROUP BY B.BookID
        ORDER BY B.Title;
    """
    
    cursor.execute(query)
    results = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    df = pd.DataFrame(results, columns=columns)

    
    if df.empty:
        print("No data available to calculate statistics.")
        return

    mode_publication_year = df['Publication Year'].mode().iloc[0]
    avg_total_pages = df['Total Pages'].mean()
    max_total_pages = df['Total Pages'].max()
    min_total_pages = df['Total Pages'].min()
    max_book_copies = df['Available Copies'].max()
    min_book_copies = df['Available Copies'].min()

    print(f"Mode of Publication Year: {mode_publication_year}")
    print(f"Average Number of Pages: {avg_total_pages:.2f}")
    print("=" * 25)
    print(f"Maximum Number of Pages: {max_total_pages}")
    print(f"Minimum Number of Pages: {min_total_pages}")
    print("=" * 25)
    print(f"Maximum Available Copies: {max_book_copies}")
    print(f"Minimum Available Copies: {min_book_copies}")

    input("\nPress Enter to return...") 


def view_loan_statistics():
    clear_screen()
    print("Statistical Data of Loans\n")

    query = """
        SELECT
            U.Username,
            L.Status,
            L.LoanDate,
            L.ReturnDate
        FROM Loans AS L
        JOIN Users AS U ON L.UserID = U.UserID;
    """

    cursor.execute(query)
    results = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    df = pd.DataFrame(results, columns=columns)


    if df.empty:
        print("No loan data available to calculate statistics.")
        return

    total_loans = len(df)
    unique_borrowers = df['Username'].nunique()
    mode_user = df['Username'].mode().iloc[0]

    status_counts = df['Status'].value_counts()
    status_percentages = (status_counts / total_loans) * 100

    returned_df = df[df['Status'] == 'Returned'].copy()
    returned_df['LoanDate'] = pd.to_datetime(returned_df['LoanDate'], errors='coerce')
    returned_df['ReturnDate'] = pd.to_datetime(returned_df['ReturnDate'], errors='coerce')
    returned_df.dropna(subset=['LoanDate', 'ReturnDate'], inplace=True)
    
    avg_duration_str = "N/A"
    if not returned_df.empty:
        returned_df['Duration'] = returned_df['ReturnDate'] - returned_df['LoanDate']
        avg_duration = returned_df['Duration'].mean()
        days = avg_duration.days
        hours, remainder = divmod(avg_duration.seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        avg_duration_str = f"{days} days, {hours} hours"


    print("===================== Loan Overview =========================")
    print(f"Total Loans Recorded: {total_loans}")
    print(f"Total Unique Borrowers: {unique_borrowers}")
    print(f"Most Frequent Borrower: {mode_user}")
    print(f"Average Loan Duration (Returned): {avg_duration_str}")

    print("\n=================== Loan Status Breakdown ========================")
    for status, percentage in status_percentages.items():
        count = status_counts[status]
        print(f"{status}: {percentage:.2f}% ({count} loans)")

    input("\nPress Enter to return...") 


def view_reservation_analytics():
    print("Statistical Data of Reservations\n")

    query = """
        SELECT
            B.Title AS 'Book Title',
            U.Username,
            R.Status,
            R.RequestDate
        FROM Reservations AS R
        JOIN Books AS B ON R.BookID = B.BookID
        JOIN Users AS U ON R.UserID = U.UserID;
    """

    cursor.execute(query)
    results = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    df = pd.DataFrame(results, columns=columns)

    if df.empty:
        print("No reservation data available to calculate analytics.")
        return

    total_reservations = len(df)
    most_reserved_book = df['Book Title'].mode().iloc[0]
    most_active_user = df['Username'].mode().iloc[0]

    status_counts = df['Status'].value_counts()
    status_percentages = (status_counts / total_reservations) * 100
    
    df['RequestDay'] = pd.to_datetime(df['RequestDate']).dt.date
    busiest_day = df['RequestDay'].mode().iloc[0]

    print("=================== Reservation Overview ======================")
    print(f"Total Reservations: {total_reservations}")
    print(f"Most Reserved Book: '{most_reserved_book}'")
    print(f"User with Most Reservations: {most_active_user}")
    print(f"Busiest Day for Reservations: {busiest_day.strftime('%Y-%m-%d')}")

    print("\n================== Reservation Status Breakdown ======================")
    for status, percentage in status_percentages.items():
        count = status_counts[status]
        print(f"{status}: {percentage:.2f}% ({count} reservations)")

def view_fines_statistics():
    clear_screen()
    print("Statistical Data of Fines\n")

    query = """
        SELECT
            U.Username,
            F.Amount,
            F.Status
        FROM Fines AS F
        JOIN Users AS U ON F.UserID = U.UserID;
    """

    cursor.execute(query)
    results = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    df = pd.DataFrame(results, columns=columns)

    if df.empty:
        print("No fine data available to calculate statistics.")
        return

    total_fine_amount = df['Amount'].sum()
    avg_fine_amount = df['Amount'].mean()
    
    total_paid = df[df['Status'] == 'Paid']['Amount'].sum()
    total_unpaid = df[df['Status'] == 'Unpaid']['Amount'].sum()
    
    payment_rate = (total_paid / total_fine_amount * 100) if total_fine_amount > 0 else 0

    user_total_fines = df.groupby('Username')['Amount'].sum()
    user_with_highest_fines = user_total_fines.idxmax()
    highest_fine_amount = user_total_fines.max()



    print("\n================= Financial Overview ===================")
    print(f"Total Fines Issued: Rp{total_fine_amount:,.2f}")
    print(f"Total Fines Paid: Rp{total_paid:,.2f}")
    print(f"Total Outstanding Fines: Rp{total_unpaid:,.2f}")
    print(f"Average Fine Amount: Rp{avg_fine_amount:,.2f}")
    print(f"Payment Rate: {payment_rate:.2f}%")
    print("-" * 28)

    print("\n================ User Leaderboard ===================")
    print(f"User with Highest Fines: {user_with_highest_fines} (Rp{highest_fine_amount:,.2f})")

    input("\nPress Enter to return...") 




def manage_books():
    while True:
        clear_screen()

        print("1. View Books\n")
        print("2. Add Book\n")
        print("3. Update Book\n")
        print("4. Delete Book\n")
        print("5. View Analytics (Visualized)\n")
        print("6. View Statistical Analytics\n")
        print("7. Return to Main Menu\n")
        
        try:
            menu = int(input("Select an option (1-7): "))
        except ValueError:
            print("Invalid input.")
            continue
            
        if menu == 1:
            view_books()
        elif menu == 2:
            add_book()
        elif menu == 3:
            update_book()
        elif menu == 4:
            delete_book()
        elif menu == 5:
            view_book_analytics()
        elif menu == 6:
            view_book_statistics()
        elif menu == 7:
            break

def manage_users():
    while True:
        clear_screen()  

        print("1. View All Users\n")
        print("2. Update Users\n")
        print("3. Blacklist User\n")
        print("4. Return to Main Menu\n")
        
        try:
            menu = int(input("Select an option (1-4): "))
        except ValueError:
            print("Invalid input.")
            continue
        if menu == 1:
            view_users()
        elif menu == 2:
            update_users()
        elif menu == 3:
            blacklist_user()
        elif menu == 4:
            break

def view_loans():
    clear_screen()
    print("View Loans Records\n")
    
    try:
        query = """
            SELECT L.LoanID AS 'Loan ID', U.Username, B.Title AS 'Book Title', 
                   L.CopyID AS 'Copy ID', L.LoanDate AS 'Loan Date', L.DueDate AS 'Due Date', 
                   L.ReturnDate AS 'Return Date', L.Status
            FROM Loans L
            JOIN Users U ON L.UserID = U.UserID
            JOIN BookCopies BC ON L.CopyID = BC.CopyID
            JOIN Books B ON BC.BookID = B.BookID
            ORDER BY L.LoanDate DESC;
        """
        df = pd.read_sql(query, cnx)
        if df.empty:
            print("No loan records found.")
            input("\nPress Enter to return...")
            return
    except Exception as e:
        print(f"An error occurred: {e}")
        input("\nPress Enter to return...")
        return

    while True:
        clear_screen()
        print("All Loan Records\n")
        print("\n")

        print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))
        print("1. Sort Loans\n")
        print("2. Return to Manage Loans Menu\n")
        
        try:
            menu = int(input("> "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            continue

        if menu == 1:
            sort_options = ['Loan Date', 'Due Date', 'Return Date', 'Status']
            sort_by = input(f"Sort by ({'/'.join(sort_options)}): ").title()
            
            if sort_by not in df.columns:
                print("Invalid sort option.")
                input("Press Enter to continue...")
                continue
            
            sort_order = input("Sort order (asc/desc): ").lower()
            if sort_order not in ['asc', 'desc']:
                print("Invalid sort order.")
                input("Press Enter to continue...")
                continue

            ascending = True if sort_order == 'asc' else False
            df = df.sort_values(by=sort_by, ascending=ascending)
            print("\nLoans sorted successfully.")
            input("Press Enter to see the updated list...")

        elif menu == 2:
            break
        else:
            print("Invalid option. Please choose 1 or 2.")

def update_loan_status():
    clear_screen()
    print("Update Loan\n")
    
    view_query = """
        SELECT 
            L.LoanID,
            U.Username,
            B.Title AS 'Book Title',
            L.CopyID,
            L.LoanDate,
            L.DueDate,
            L.ReturnDate,
            L.Status
        FROM Loans L
        JOIN Users U ON L.UserID = U.UserID
        JOIN BookCopies BC ON L.CopyID = BC.CopyID
        JOIN Books B ON BC.BookID = B.BookID
        ORDER BY L.LoanDate DESC;
    """
    df = pd.read_sql(view_query, cnx)
    if df.empty:
        print("No loans to update.")
        input("\nPress Enter to return...")
        return
        
    print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))
    
    try:
        loan_id = int(input("\nEnter the Loan ID to update: "))
        if loan_id not in df['LoanID'].values:
            print("Invalid Loan ID.")
            input("Press Enter to continue...")
            return
    except ValueError:
        print("Invalid input. Please enter a number.")
        input("Press Enter to continue...")
        return

    print("\nWhat would you like to update?")
    print("1. Loan Date")
    print("2. Due Date")
    print("3. Return Date")
    print("4. Status")
    
    try:
        choice = int(input("\nSelect option (1-4): "))
    except ValueError:
        print("Invalid choice.")
        input("Press Enter...")
        return

    update_options = {
        1: ("Loan Date", "LoanDate"),
        2: ("Due Date", "DueDate"),
        3: ("Return Date", "ReturnDate"),
        4: ("Status", "Status")
    }

    if choice not in update_options:
        print("Invalid choice.")
        input("Press Enter...")
        return

    field_name, db_field = update_options[choice]
    
    if choice == 4: 
        print("Available status options: On Loan, Returned, Overdue")
        new_value = input(f"Enter new {field_name}: ")
        if new_value not in ['On Loan', 'Returned', 'Overdue']:
            print("Invalid status option.")
            input("Press Enter...")
            return
    else:
        new_value = input(f"Enter new {field_name} (YYYY-MM-DD format): ")
    
    try:
        if cnx.in_transaction:
            cnx.rollback()
            
        cnx.start_transaction()
        cursor.execute(f"UPDATE Loans SET {db_field} = %s WHERE LoanID = %s", (new_value, loan_id))

        if choice == 4 and new_value == 'Returned':
            cursor.execute("SELECT CopyID FROM Loans WHERE LoanID = %s", (loan_id,))
            copy_id_result = cursor.fetchone()
            if copy_id_result:
                copy_id = copy_id_result[0]
                cursor.execute("UPDATE BookCopies SET Status = 'Available' WHERE CopyID = %s", (copy_id,))
        
        cnx.commit()
        print(f"\n{field_name} updated successfully!")
    except (mysql.Error, ValueError) as err:
        if cnx.in_transaction:
            cnx.rollback()
        print(f"\nAn error occurred. Update failed. Details: {err}")
    
    input("Press Enter to return...")

def manage_loans():
    while True:
        clear_screen()

        print("Manage Loans Menu\n")
        print("1. View All Loans\n")
        print("2. Update Loan Status\n")
        print("3. View Statistical Analysis\n")
        print("4. Return to Main Menu\n")

        try:
            menu = int(input("Select an option (1-4): "))
        except ValueError:
            print("Invalid input.")
            continue
            
        if menu == 1:
            view_loans()
        elif menu == 2:
            update_loan_status()
        elif menu == 3:
            view_loan_statistics()
        elif menu == 4:
            break

def view_reservations():
    while True:
        clear_screen()

        print("All Reservation Records\n")
        query = "SELECT R.ReservationID AS 'Reservation ID', U.Username, B.Title AS 'Book Title', R.RequestDate AS 'Request Date', R.Status FROM Reservations R JOIN Users U ON R.UserID = U.UserID JOIN Books B ON R.BookID = B.BookID ORDER BY R.RequestDate DESC;"
        df = pd.read_sql(query, cnx)
        if df.empty:
            print("No reservation records found.")
            input("\nPress Enter to return...")
            return
        
        print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))
        print("1. Sort Reservations\n")
        print("2. View Statistical Analysis\n")
        print("3. Return to Manage Reservations Menu\n")
        
        try:
            menu = int(input("> "))
        except ValueError:
            print("Invalid input.")
            continue
        
        if menu == 1:
            df = df.sort_values(by='Request Date', ascending=False)
            print("\nReservations sorted by most recent.")
            input("Press Enter to see the updated list...")
        elif menu == 2:
            view_reservation_analytics()
        elif menu == 3:
            break

def update_reservation_status():
    clear_screen()
    print("Update Reservation\n")

    query = """
        SELECT 
            R.ReservationID,
            U.Username,
            B.Title AS 'Book Title',
            R.RequestDate,
            R.Status
        FROM Reservations R
        JOIN Users U ON R.UserID = U.UserID
        JOIN Books B ON R.BookID = B.BookID
        ORDER BY R.RequestDate DESC;
    """
    df = pd.read_sql(query, cnx)

    if df.empty:
        print("No reservations to update.")
        input("\nPress Enter to return...")
        return
        
    print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))

    try:
        res_id = int(input("\nEnter the Reservation ID to update: "))
        if res_id not in df['ReservationID'].values:
            print("Invalid Reservation ID.")
            input("Press Enter to continue...")
            return
    except ValueError:
        print("Invalid ID.")
        input("Press Enter to continue...")
        return

    print("\nWhat would you like to update?")
    print("1. Request Date")
    print("2. Status")
    
    try:
        choice = int(input("\nSelect option (1-2): "))
    except ValueError:
        print("Invalid choice.")
        input("Press Enter...")
        return

    if choice == 1:
        new_value = input("Enter new Request Date (YYYY-MM-DD format): ")
        db_field = "RequestDate"
        field_name = "Request Date"
    elif choice == 2:
        print("Available status options: Pending, Approved, Cancelled")
        new_value = input("Enter new Status: ")
        if new_value not in ['Pending', 'Approved', 'Cancelled']:
            print("Invalid status option.")
            input("Press Enter...")
            return
        db_field = "Status"
        field_name = "Status"
    else:
        print("Invalid choice.")
        input("Press Enter...")
        return
    
    try:
        cursor.execute(f"UPDATE Reservations SET {db_field} = %s WHERE ReservationID = %s", (new_value, res_id))
        cnx.commit()
        print(f"\n{field_name} updated successfully!")
    except mysql.Error as err:
        cnx.rollback()
        print(f"\nUpdate failed: {err}")
        
    input("Press Enter to return...")

def manage_reservations():
    while True:
        clear_screen()
        print("Manage Reservations Menu\n")
        print("\n")
        print("1. View All Reservations\n")
        print("2. Update Reservation Status\n")
        print("3. Return to Main Menu\n")

        try:
            menu = int(input("Select an option (1-3): "))
        except ValueError:
            print("Invalid input.")
            continue
            
        if menu == 1:
            view_reservations()
        elif menu == 2:
            update_reservation_status()
        elif menu == 3:
            break

def view_fines():
    while True:
        clear_screen()
        print("All Fine Records\n")
        print("\n")
        query = "SELECT F.FineID AS 'Fine ID', U.Username, F.LoanID AS 'Loan ID', F.Amount, F.Reason, F.Status FROM Fines F JOIN Users U ON F.UserID = U.UserID ORDER BY F.Status ASC, F.Amount DESC;"
        df = pd.read_sql(query, cnx)
        
        if df.empty:
            print("No fine records found.")
            input("\nPress Enter to return...")
            return
            
        print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))
        print("1. Sort by Amount\n")
        print("2. Return to Manage Fines Menu\n")
        
        try:
            menu = int(input("> "))
        except ValueError:
            print("Invalid input.")
            continue
            
        if menu == 1:
            df = df.sort_values(by='Amount', ascending=False)
            print("\nFines sorted by largest amount.")
            input("Press Enter to see the updated list...")
        elif menu == 2:
            break

def update_fine_status():
    clear_screen()
    print("Update Fine Status\n")
    print("\n")

    query = "SELECT FineID AS 'Fine ID', Username, Amount, Reason FROM Fines JOIN Users ON Fines.UserID = Users.UserID WHERE Status = 'Unpaid';"
    df = pd.read_sql(query, cnx)
    
    if df.empty:
        print("No unpaid fines to update.")
        input("\nPress Enter to return...")
        return
        
    print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))

    try:
        fine_id = int(input("\nEnter the Fine ID to update: "))
        if fine_id not in df['Fine ID'].values:
            print("Invalid Fine ID.")
            input("Press Enter to continue...")
            return
    except ValueError:
        print("Invalid ID.")
        input("Press Enter to continue...")
        return

    new_status = input("Enter new status (Paid/Unpaid): ").title()
    if new_status not in ['Paid', 'Unpaid']:
        print("Invalid status option.")
        return

    try:
        cursor.execute("UPDATE Fines SET Status = %s WHERE FineID = %s", (new_status, fine_id))
        cnx.commit()
        print("\nFine status updated successfully!")
    except mysql.Error as err:
        cnx.rollback()
        print(f"\nUpdate failed: {err}")
        
    input("Press Enter to return...")

def manage_fines():
    while True:
        clear_screen()
        print("Manage Fines\n")
        print("1. View All Fines\n")
        print("2. Update Fine Status\n")
        print("3. View Statistical Analysis\n")
        print("4. Return to Main Menu\n")

        try:
            menu = int(input("Select an option (1-4): "))
        except ValueError:
            print("Invalid input.")
            continue

        if menu == 1:
            view_fines()
        elif menu == 2:
            update_fine_status()
        elif menu == 3:
            view_fines_statistics()
        elif menu == 4:
            break

def main_menu_admin():
    while True:
        clear_screen()
        print("Select a menu\n")
        print("1. Manage Books\n")
        print("2. Manage Users\n")
        print("3. Manage Loans\n")
        print("4. Manage Reservations\n")
        print("5. Manage Fines\n")
        print("6. Exit\n")

        try:
            menu = int(input("Select a menu (1-6): "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            continue

        if menu == 1:
            manage_books()
        elif menu == 2:
            manage_users()
        elif menu == 3:
            manage_loans()
        elif menu == 4:
            manage_reservations()
        elif menu == 5:
            manage_fines()
        elif menu == 6:
            print("Exiting program...")
            cnx.close()
            exit()
        else:
            print("Invalid menu. Please enter a number between 1 and 6.\n")
            input("Press Enter to continue...")

def authentication_admin():
    while True:
        username = input("Enter username: ")
        password = input("Enter password: ")

        cursor.execute("SELECT UserID, Username FROM Users WHERE Username = %s AND Password = %s AND RoleID = %s", (username, password, 1))
        result = cursor.fetchone()
        
        if result:
            user_id, fetched_username = result
            print("Login successful!\n")
            print(f"Welcome {fetched_username}!\n")
            return user_id, fetched_username
        else:
            print("Invalid username or password. Please try again.\n")

def authentication_user():
    while True:
        username = input("Enter username: ")
        password = input("Enter password: ")

        cursor.execute("SELECT UserID, Username FROM Users WHERE Username = %s AND Password = %s AND RoleID = %s", (username, password, 2))
        result = cursor.fetchone()
        
        if result:
            user_id, fetched_username = result
            print("Login successful!\n")
            print(f"Welcome {fetched_username}!\n")
            return user_id, fetched_username
        else:
            print("Invalid username or password. Please try again.\n")

def view_books_user():
    clear_screen()

    query = """
        SELECT
            B.BookID,
            B.Title,
            B.ISBN,
            GROUP_CONCAT(A.Name SEPARATOR ', ') AS Author,
            C.Name AS Category,
            P.Name AS Publisher,
            B.PublicationYear AS 'Publication Year',
            B.NumPages AS 'Total Pages',
            (SELECT COUNT(CopyID) FROM BookCopies WHERE BookCopies.BookID = B.BookID AND BookCopies.Status = 'Available') AS 'Available Copies'
        FROM Books AS B
        LEFT JOIN BookAuthors AS BA ON B.BookID = BA.BookID
        LEFT JOIN Authors AS A ON BA.AuthorID = A.AuthorID
        LEFT JOIN Categories AS C ON B.CategoryID = C.CategoryID
        LEFT JOIN Publishers AS P ON B.PublisherID = P.PublisherID
        GROUP BY B.BookID
        ORDER BY B.Title;
    """
    
    cursor.execute(query)
    results = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    df = pd.DataFrame(results, columns=columns)
    
    print(tabulate(df.drop(columns=['BookID']), headers='keys', tablefmt='psql', showindex=False))
    print("\n")

    while True:
        print("1. Filter Books")
        print("2. Sort Books")
        print("3. View Book's Description")
        print("4. Return to Main Menu")
        
        try:
            menu = int(input("> "))
        except ValueError:
            print("Invalid input, please enter a number.")
            continue

        if menu == 1:
            filter_options = ["Title", "Author", "Category", "Publisher", "Publication Year"]
            filter_by = input(f"Filter by ({'/'.join(filter_options)}): ").title()
            if filter_by not in filter_options:
                print("Invalid filter option.\n")
                continue

            filter_value = input(f"Enter {filter_by}: ")
            filtered_df = df[df[filter_by].astype(str).str.contains(filter_value, case=False, na=False)]
            
            clear_screen()
            if filtered_df.empty:
                print("No book matches the filter.\n")
            else:
                print(tabulate(filtered_df.drop(columns=['BookID']), headers='keys', tablefmt='psql', showindex=False))
            input("\nPress Enter to continue...")
            view_books_user() 
            break
        
        elif menu == 2:
            sort_options = ['Publication Year', 'Total Pages', 'Available Copies', 'Title']
            sort_by = input(f"Sort by ({'/'.join(sort_options)}): ").title()
            if sort_by not in sort_options:
                print("Invalid sort option.\n")
                continue

            sort_value = input("Sort order (asc/desc): ").lower()
            if sort_value not in ['asc', 'desc']:
                print("Invalid sort. Pick between asc and desc.\n")
                continue
            
            ascending = True if sort_value == 'asc' else False
            sorted_df = df.sort_values(by=sort_by, ascending=ascending)
            
            clear_screen()
            print(tabulate(sorted_df.drop(columns=['BookID']), headers='keys', tablefmt='psql', showindex=False))
            input("\nPress Enter to continue...")
            view_books_user()
            break

        elif menu == 3:
            selected_book = input("Enter the title of the book to view its description: ")
            description_query = "SELECT Description FROM Books WHERE Title = %s"
            cursor.execute(description_query, (selected_book,))
            description_result = cursor.fetchone()

            if description_result and description_result[0]:
                print(f"\nDescription of '{selected_book}':\n{description_result[0]}\n")
            else:
                print("Book not found or has no description.\n")
            input("Press Enter to continue...")
            view_books_user()
            break
        
        elif menu == 4:
            break
        else:
            print("Invalid menu. Please enter a number between 1 and 4.\n")

def borrow_book(user_id):
    clear_screen()
    print("Borrow a Book\n")

    query = """
        SELECT 
            B.BookID,
            B.Title,
            (SELECT COUNT(CopyID) FROM BookCopies BC WHERE BC.BookID = B.BookID AND BC.Status = 'Available') AS 'Available'
        FROM Books B
        ORDER BY B.Title;
    """
    df = pd.read_sql(query, cnx)
    print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))

    try:
        book_id_to_borrow = int(input("\nEnter the ID of the book you wish to borrow: "))
        if book_id_to_borrow not in df['BookID'].values:
            print("Book ID not found.")
            input("\nPress Enter...")
            return

        cursor.execute("SELECT CopyID FROM BookCopies WHERE BookID = %s AND Status = 'Available' LIMIT 1", (book_id_to_borrow,))
        available_copy = cursor.fetchone()

        if available_copy:
            copy_id = available_copy[0]
            confirm = input(f"Book is available. Do you want to borrow it? (y/n): ").lower()
            if confirm == 'y':
                try:
                    from datetime import date, timedelta
                    loan_date = date.today()
                    due_date = loan_date + timedelta(days=14)
                    
                    insert_loan_query = "INSERT INTO Loans (UserID, CopyID, LoanDate, DueDate, Status) VALUES (%s, %s, %s, %s, 'On Loan')"
                    cursor.execute(insert_loan_query, (user_id, copy_id, loan_date, due_date))
                    
                    update_copy_query = "UPDATE BookCopies SET Status = 'On Loan' WHERE CopyID = %s"
                    cursor.execute(update_copy_query, (copy_id,))
                    
                    cnx.commit()
                    print(f"\nBook borrowed successfully! Please return it by {due_date.strftime('%Y-%m-%d')}.")
                except mysql.Error as err:
                    cnx.rollback()
                    print(f"\nAn error occurred: {err}")
            else:
                print("\nBorrowing cancelled.")
        else:
            print("\nSorry, no copies of this book are currently available.")
            reserve = input("Would you like to reserve this book? (y/n): ").lower()
            if reserve == 'y':
                try:
                    from datetime import datetime
                    request_date = datetime.now()
                    
                    insert_reservation_query = "INSERT INTO Reservations (BookID, UserID, RequestDate, Status) VALUES (%s, %s, %s, 'Pending')"
                    cursor.execute(insert_reservation_query, (book_id_to_borrow, user_id, request_date))
                    cnx.commit()
                    print("\nBook reserved successfully! You will be notified when it becomes available.")
                except mysql.Error as err:
                    cnx.rollback()
                    print(f"\nFailed to reserve the book: {err}")
            else:
                print("\nReservation cancelled.")

    except (ValueError, mysql.Error) as err:
        print(f"\nAn error occurred: {err}")
    
    input("Press Enter to return...")

def pay_fine(user_id):
    clear_screen()
    print("Pay Your Fines\n")

    query = "SELECT FineID, LoanID, Amount, Reason, Status FROM Fines WHERE UserID = %s AND Status = 'Unpaid'"
    df = pd.read_sql(query, cnx, params=(user_id,))

    if df.empty:
        print("You have no outstanding fines. Well done!")
        input("\nPress Enter to return...")
        return

    print("Your Unpaid Fines:\n")
    print(tabulate(df, headers='keys', tablefmt='psql', showindex=False))

    try:
        fine_id_to_pay = int(input("\nEnter the ID of the fine you wish to pay: "))
        if fine_id_to_pay not in df['FineID'].values:
            print("Fine ID not found in your records.")
            input("\nPress Enter...")
            return

        amount = df[df['FineID'] == fine_id_to_pay]['Amount'].iloc[0]
        confirm = input(f"Are you sure you want to pay Rp{amount:,.2f}? (y/n): ").lower()

        if confirm == 'y':
            try:
                update_query = "UPDATE Fines SET Status = 'Paid' WHERE FineID = %s AND UserID = %s"
                cursor.execute(update_query, (fine_id_to_pay, user_id))
                cnx.commit()
                print("\nThank you for your payment. The fine has been marked as Paid.")
            except mysql.Error as err:
                cnx.rollback()
                print(f"\nAn error occurred during payment: {err}")
        else:
            print("\nPayment cancelled.")

    except (ValueError, mysql.Error) as err:
        print(f"\nAn error occurred: {err}")
    
    input("Press Enter to return...")


def return_book(user_id):
    clear_screen()
    print("Return a Book\n")

    query = """
        SELECT
            L.LoanID,
            B.Title,
            L.CopyID,
            L.LoanDate,
            L.DueDate
        FROM Loans L
        JOIN BookCopies BC ON L.CopyID = BC.CopyID
        JOIN Books B ON BC.BookID = B.BookID
        WHERE L.UserID = %s AND L.Status IN ('On Loan', 'Overdue')
    """
    
    df = pd.read_sql(query, cnx, params=(user_id,))

    if df.empty:
        print("You have no books to return.")
        input("\nPress Enter to return...")
        return

    print("Your Borrowed Books:\n")
    print(tabulate(df.drop(columns=['CopyID']), headers='keys', tablefmt='psql', showindex=False))

    try:
        loan_id_to_return = int(input("\nEnter the Loan ID of the book you want to return: "))
        if loan_id_to_return not in df['LoanID'].values:
            print("Invalid Loan ID.")
            input("\nPress Enter...")
            return

        loan_details = df[df['LoanID'] == loan_id_to_return].iloc[0]
        copy_id = int(loan_details['CopyID'])
        due_date = pd.to_datetime(loan_details['DueDate'])

        confirm = input(f"Are you sure you want to return '{loan_details['Title']}'? (y/n): ").lower()
        if confirm != 'y':
            print("\nReturn cancelled.")
            input("Press Enter to return...")
            return

        from datetime import datetime
        return_date = datetime.now()

        if cnx.in_transaction:
            cnx.rollback()
        
        cnx.start_transaction()

        update_loan_query = "UPDATE Loans SET ReturnDate = %s, Status = 'Returned' WHERE LoanID = %s"
        cursor.execute(update_loan_query, (return_date, loan_id_to_return))

        update_copy_query = "UPDATE BookCopies SET Status = 'Available' WHERE CopyID = %s"
        cursor.execute(update_copy_query, (copy_id,))

        fine_issued = False
        if return_date > due_date:
            overdue_days = (return_date - due_date).days
            if overdue_days > 0:
                fine_amount = overdue_days * 1000
                reason = f"Keterlambatan pengembalian {overdue_days} hari"
                insert_fine_query = "INSERT INTO Fines (LoanID, UserID, Amount, Reason, Status) VALUES (%s, %s, %s, %s, 'Unpaid')"
                cursor.execute(insert_fine_query, (loan_id_to_return, user_id, fine_amount, reason))
                fine_issued = True

        cnx.commit()
        print("\nBook returned successfully!")
        if fine_issued:
            print(f"A fine of Rp{fine_amount:,.2f} has been issued for the late return.")

    except (ValueError, mysql.Error) as err:
        if cnx.in_transaction:
            cnx.rollback()
        print(f"\nAn error occurred: {err}")
    
    input("Press Enter to return...")


def main_menu_user(user_id, username):
    while True:
        clear_screen()
        print(f"Welcome, {username}!\n")
        print("Select a menu\n")
        print("1. View Books\n")
        print("2. Borrow a book\n")
        print("3. Pay Fine\n")
        print("4. Return Book\n")
        print("5. Exit\n")

        try:
            menu = int(input("Select a menu (1-5): "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            continue

        if menu == 1:
            view_books_user()
        elif menu == 2:
            borrow_book(user_id)
        elif menu == 3:
            pay_fine(user_id)
        elif menu == 4:
            return_book(user_id)
        elif menu == 5:
            print("Exiting program...")
            cnx.close()
            exit()
        else:
            print("Invalid menu. Please enter a number between 1 and 4.\n")
            input("Press Enter to continue...")

def main():
    while True:
        clear_screen()
        print("Welcome to Alpha Library!\n")

        while True:
            role = input("Select your role (Admin/User): ")
            if role.lower() == "admin":
                clear_screen()
                authentication_admin()
                print("Enter a key to enter main menu")
                input("")
                clear_screen()
                main_menu_admin()
                break
            elif role.lower() == "user":
                clear_screen()
                user_data = authentication_user()
                if user_data:
                    user_id, username = user_data
                    print("Enter a key to enter main menu")
                    input("")
                    main_menu_user(user_id, username)
                break
            else:
                print("Invalid role. Please enter 'Admin' or 'User'")
                continue

if __name__ == "__main__":
    main()