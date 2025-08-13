# library.py - Comprehensive Flask Backend for Book Hive Library Management System

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import uuid   # For generating unique IDs
from datetime import datetime, date
from decimal import Decimal # Import Decimal to handle database decimal types
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# SMS functionality will be simulated (no external SMS API like Twilio is used)
SMS_SIMULATION_ENABLED = True

app = Flask(__name__, static_folder='.', static_url_path='/')
CORS(app) # Enable CORS for all routes to allow frontend to communicate

# --- Database Configuration ---
# IMPORTANT: Replace these with your actual MySQL database credentials
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',                # Your MySQL username
    'password': '@Mamaclara27',    # Your MySQL password
    'database': 'library_db'
}

def get_db_connection():
    """Establishes and returns a new database connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"Error connecting to database: {err}")
        return None

# --- Email Configuration ---
# IMPORTANT: You MUST replace these with your actual email details.
# If using Gmail, use an App Password for SENDER_PASSWORD.
SENDER_EMAIL = 'philipgrah27@gmail.com'
SENDER_PASSWORD = 'YOUR_EMAIL_APP_PASSWORD' # <--- IMPORTANT: Replace with your actual App Password for philipgrah27@gmail.com
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587

def send_member_id_email(recipient_email, member_id, full_name):
    """
    Sends an email to the registered user with their new Member ID.
    This function is called upon successful user registration.

    Args:
        recipient_email (str): The email address of the new member.
        member_id (str): The newly generated Member ID.
        full_name (str): The full name of the registered member.
    """
    if not SENDER_EMAIL or not SENDER_PASSWORD or SENDER_PASSWORD == 'YOUR_EMAIL_APP_PASSWORD':
        print("Email sender credentials not configured or placeholder used. Skipping email sending.")
        return False

    try:
        msg = MIMEMultipart('alternative')
        msg['From'] = SENDER_EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = 'Welcome to Book Hive Library! Your Member ID'

        text_body = f"""
        Dear {full_name},

        Welcome to Book Hive Library! We are thrilled to have you as a new member.

        Your unique Member ID is: {member_id}

        Please keep this ID safe as you will need it for all library services, including borrowing books and accessing your account.

        We look forward to seeing you soon!

        Best regards,

        The Book Hive Library Team
        """

        html_body = f"""
        <html>
            <body>
                <p>Dear {full_name},</p>
                <p>Welcome to Book Hive Library! We are thrilled to have you as a new member.</p>
                <p>Your unique Member ID is: <strong>{member_id}</strong></p>
                <p>Please keep this ID safe as you will need it for all library services, including borrowing books and accessing your account.</p>
                <p>Best regards,</p>
                <p>The Book Hive Library Team</p>
                <p><small>This is an automated email, please do not reply.</small></p>
            </body>
        </html>
        """

        part1 = MIMEText(text_body, 'plain')
        part2 = MIMEText(html_body, 'html')

        msg.attach(part1)
        msg.attach(part2)

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        
        print(f"Email sent successfully to {recipient_email} with Member ID: {member_id}")
        return True

    except smtplib.SMTPAuthenticationError as e:
        print(f"SMTP Authentication Error: {e}. Check your email and password. For Gmail, use an App Password.")
        return False
    except smtplib.SMTPConnectError as e:
        print(f"SMTP Connection Error: {e}. Check SMTP server and port settings.")
        return False
    except Exception as e:
        print(f"An unexpected error occurred while sending email: {e}")
        return False

# --- SMS Simulation Function ---
def send_sms_message(to_number, message_body):
    """
    Simulates sending an SMS message by printing to the console.
    No external SMS API is used.

    Args:
        to_number (str): The recipient's phone number.
        message_body (str): The content of the SMS message.
    """
    if SMS_SIMULATION_ENABLED:
        print(f"SMS SIMULATION: Sent '{message_body}' to {to_number}")
        return True # Always return True for simulation success
    else:
        print("SMS simulation is disabled.")
        return False

# --- Static File Serving Routes ---
@app.route('/')
def serve_homepage():
    return send_from_directory('.', 'homepage.html')

@app.route('/index.html')
def serve_admin_login():
    return send_from_directory('.', 'index.html')

@app.route('/registration.html')
def serve_registration_page():
    return send_from_directory('.', 'registration.html')

@app.route('/admin-dashboard.html')
def serve_admin_dashboard():
    return send_from_directory('.', 'admin-dashboard.html')

@app.route('/terms-and-conditions.html')
def serve_terms_and_conditions():
    return send_from_directory('.', 'terms-and-conditions.html')

@app.route('/homepage.css')
def serve_homepage_css():
    return send_from_directory('.', 'homepage.css')

# --- API Endpoints ---

@app.route('/register', methods=['POST'])
def register_user():
    """
    Handles new user registration.
    Generates a unique Member ID, hashes the password, stores user in DB,
    and sends the Member ID via email.
    """
    data = request.json
    full_name = data.get('full_name')
    email = data.get('email')
    phone = data.get('phone') # Get phone number
    password = data.get('password')

    # Phone number is now required
    if not all([full_name, email, phone, password]):
        return jsonify({"message": "All fields (Full Name, Email, Phone, Password) are required."}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({"message": "Database connection failed."}), 500

    cursor = conn.cursor(dictionary=True) # Use dictionary=True to get results as dicts

    try:
        # Check if email already exists
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return jsonify({"message": "Email already registered."}), 409

        # Generate a unique Member ID (e.g., MB + first 6 chars of UUID)
        new_member_id = "MB" + str(uuid.uuid4().hex)[:6].upper()

        # Hash the password - REMOVED .decode('utf-8')
        hashed_password = generate_password_hash(password) 

        # Insert new user into the database, including phone number
        cursor.execute(
            "INSERT INTO users (id, full_name, email, phone, password_hash, membership_type, borrowed_books) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (new_member_id, full_name, email, phone, hashed_password, 'Standard', 0)
        )
        conn.commit()

        # Send Member ID via email
        email_sent = send_member_id_email(email, new_member_id, full_name)
        
        if email_sent:
            return jsonify({"message": "Registration successful! Your Member ID has been sent to your email.", "member_id": new_member_id}), 201
        else:
            print(f"Warning: Failed to send Member ID email to {email} for {new_member_id}")
            return jsonify({"message": "Registration successful, but failed to send Member ID email. Please note your ID.", "member_id": new_member_id}), 201

    except mysql.connector.Error as err:
        conn.rollback() # Rollback changes if an error occurs
        print(f"Database error during registration: {err}")
        return jsonify({"message": "Database error during registration.", "error": str(err)}), 500
    except Exception as e:
        conn.rollback()
        print(f"An unexpected error occurred during registration: {e}")
        return jsonify({"message": "An unexpected server error occurred.", "error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/login', methods=['POST'])
def login_admin():
    """
    Handles admin login.
    Expects JSON: {'email', 'password'}
    Checks credentials against a hardcoded admin (for simplicity, replace with DB check in production).
    """
    data = request.json
    email = data.get('email')
    password = data.get('password')

    # IMPORTANT: In a real application, you would fetch admin credentials from a database
    # and use check_password_hash to verify. This is a placeholder for simplicity.
    if email == 'admin@library.com' and password == 'admin123':
        return jsonify({'message': 'Login successful', 'authenticated': True}), 200
    else:
        return jsonify({'message': 'Invalid credentials', 'authenticated': False}), 401

@app.route('/members', methods=['GET'])
def get_members():
    """
    Fetches all registered members from the database.
    Includes phone number.
    """
    conn = get_db_connection()
    if conn is None:
        return jsonify({"message": "Database connection failed."}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, full_name, email, phone, membership_type, borrowed_books, registration_date FROM users")
        members = cursor.fetchall()
        # Ensure registration_date is stringified for JSON compatibility
        for member in members:
            if member['registration_date']:
                member['registration_date'] = member['registration_date'].isoformat()
        return jsonify(members), 200
    except mysql.connector.Error as err:
        print(f"Database error fetching members: {err}")
        return jsonify({"message": "Database error fetching members.", "error": str(err)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/members', methods=['POST'])
def add_member():
    """
    Adds a new member via the admin dashboard.
    Expects JSON: {'full_name', 'email', 'phone', 'address', 'membership_type'}
    """
    data = request.json
    full_name = data.get('full_name')
    email = data.get('email')
    phone = data.get('phone', '') # Phone is optional when adding from admin
    address = data.get('address', '')
    membership_type = data.get('membership_type', 'Standard')

    if not all([full_name, email]):
        return jsonify({'message': 'Missing required fields (Full Name, Email)'}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor()
    try:
        # Check if email already exists
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return jsonify({'message': 'Email already exists for another member'}), 409

        # Generate a unique 10-character member ID for admin-added members
        member_id = 'MB' + str(uuid.uuid4().hex)[:8].upper()
        
        # For members added by admin, we don't necessarily need a password,
        # or we could set a default/temporary one.
        # Using a random hash for password_hash to satisfy NOT NULL constraint.
        # REMOVED .decode('utf-8')
        password_hash = generate_password_hash(str(uuid.uuid4()))

        sql = """
            INSERT INTO users (id, full_name, email, password_hash, membership_type, phone, address, borrowed_books)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (member_id, full_name, email, password_hash, membership_type, phone, address, 0))
        conn.commit()
        return jsonify({'message': 'Member added successfully', 'member_id': member_id}), 201
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error adding member: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/members/<member_id>', methods=['PUT'])
def update_member(member_id):
    """
    Updates an existing member's details.
    Expects JSON: {'full_name', 'email', 'phone', 'address', 'membership_type'}
    """
    data = request.json
    full_name = data.get('full_name')
    email = data.get('email')
    phone = data.get('phone', '')
    address = data.get('address', '') # Added address for update
    membership_type = data.get('membership_type')

    if not all([full_name, email, membership_type]):
        return jsonify({'message': 'Missing required fields'}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor()
    try:
        # Check if new email conflicts with another user (excluding the current one)
        cursor.execute("SELECT id FROM users WHERE email = %s AND id != %s", (email, member_id))
        if cursor.fetchone():
            return jsonify({'message': 'Email already exists for another member'}), 409

        sql = """
            UPDATE users SET
            full_name = %s,
            email = %s,
            phone = %s,
            address = %s,
            membership_type = %s
            WHERE id = %s
        """
        cursor.execute(sql, (full_name, email, phone, address, membership_type, member_id))
        conn.commit()

        if cursor.rowcount == 0:
            return jsonify({'message': 'Member not found'}), 404
        return jsonify({'message': 'Member updated successfully'}), 200
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error updating member: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/members/<member_id>', methods=['DELETE'])
def delete_member(member_id):
    """
    Deletes a member from the database.
    """
    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor()
    try:
        # Before deleting a member, consider handling their active transactions/borrowed books.
        # For simplicity, we'll allow deletion, but in a real system, you might:
        # 1. Prevent deletion if they have borrowed books.
        # 2. Automatically return/mark as lost their borrowed books.
        
        cursor.execute("DELETE FROM users WHERE id = %s", (member_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({'message': 'Member not found'}), 404
        return jsonify({'message': 'Member deleted successfully'}), 200
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Database error deleting member: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

# --- Book Endpoints ---
@app.route('/books', methods=['GET'])
def get_books():
    """
    Fetches all books from the database.
    """
    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, title, author, isbn, category, publisher, publication_year, copies, available_copies FROM books")
        books = cursor.fetchall()
        return jsonify(books), 200
    except mysql.connector.Error as err:
        print(f"Error fetching books: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/books', methods=['POST'])
def add_book():
    """
    Adds a new book.
    Expects JSON: {'title', 'author', 'isbn', 'category', 'publisher', 'year', 'copies'}
    """
    data = request.json
    title = data.get('title')
    author = data.get('author')
    isbn = data.get('isbn')
    category = data.get('category')
    publisher = data.get('publisher', '')
    year = data.get('year')
    copies = data.get('copies', 1)

    if not all([title, author, isbn, category, year]):
        return jsonify({'message': 'Missing required fields (Title, Author, ISBN, Category, Publication Year)'}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor()
    try:
        # Check if ISBN already exists
        cursor.execute("SELECT id FROM books WHERE isbn = %s", (isbn,))
        if cursor.fetchone():
            return jsonify({'message': 'Book with this ISBN already exists'}), 409

        book_id = 'BK' + str(uuid.uuid4().hex)[:6].upper()
        sql = """
            INSERT INTO books (id, title, author, isbn, category, publisher, publication_year, copies, available_copies)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (book_id, title, author, isbn, category, publisher, year, copies, copies))
        conn.commit()
        return jsonify({'message': 'Book added successfully', 'book_id': book_id}), 201
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error adding book: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/books/<book_id>', methods=['PUT'])
def update_book(book_id):
    """
    Updates an existing book's details.
    Expects JSON: {'title', 'author', 'isbn', 'category', 'publisher', 'year', 'copies', 'available_copies'}
    """
    data = request.json
    title = data.get('title')
    author = data.get('author')
    isbn = data.get('isbn')
    category = data.get('category')
    publisher = data.get('publisher', '')
    year = data.get('year')
    copies = data.get('copies')
    available_copies = data.get('available_copies')

    if not all([title, author, isbn, category, copies is not None, available_copies is not None]):
        return jsonify({'message': 'Missing required fields'}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor()
    try:
        # Check if new ISBN conflicts with another book (excluding the current one)
        cursor.execute("SELECT id FROM books WHERE isbn = %s AND id != %s", (isbn, book_id))
        if cursor.fetchone():
            return jsonify({'message': 'ISBN already exists for another book'}), 409

        sql = """
            UPDATE books SET
            title = %s,
            author = %s,
            isbn = %s,
            category = %s,
            publisher = %s,
            publication_year = %s,
            copies = %s,
            available_copies = %s
            WHERE id = %s
        """
        cursor.execute(sql, (title, author, isbn, category, publisher, year, copies, available_copies, book_id))
        conn.commit()

        if cursor.rowcount == 0:
            return jsonify({'message': 'Book not found'}), 404
        return jsonify({'message': 'Book updated successfully'}), 200
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error updating book: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/books/<book_id>', methods=['DELETE'])
def delete_book(book_id):
    """
    Deletes a book from the database.
    """
    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor()
    try:
        # Before deleting a book, consider handling associated transactions.
        # For simplicity, we'll allow deletion, but in a real system, you might:
        # 1. Prevent deletion if there are active loans for this book.
        # 2. Delete associated transactions (CASCADE DELETE if configured in DB).
        cursor.execute("DELETE FROM books WHERE id = %s", (book_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({'message': 'Book not found'}), 404
        return jsonify({'message': 'Book deleted successfully'}), 200
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error deleting book: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

# --- Transaction Endpoints ---
@app.route('/transactions', methods=['GET'])
def get_transactions():
    """
    Fetches all transactions from the database.
    Includes book title and member name for display.
    Dynamically calculates and updates fines for overdue books.
    """
    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        sql = """
            SELECT
                t.id AS transaction_id,
                t.book_id,
                b.title AS book_title,
                t.member_id,
                u.full_name AS member_name,
                t.issue_date,
                t.due_date,
                t.return_date,
                t.status,
                t.fine
            FROM transactions t
            JOIN books b ON t.book_id = b.id
            JOIN users u ON t.member_id = u.id
        """
        cursor.execute(sql)
        transactions = cursor.fetchall()

        today = date.today()
        transactions_to_update = []

        for t in transactions:
            # Ensure fine is float for frontend compatibility
            if isinstance(t['fine'], Decimal):
                t['fine'] = float(t['fine'])
            
            # Check for overdue status and calculate fine if applicable
            if t['status'] == 'Borrowed' and t['due_date'] and t['due_date'] < today:
                days_overdue = (today - t['due_date']).days
                calculated_fine = float(days_overdue * 1.00) # GHS 1.00 per day
                
                # Only update if the fine has changed or status needs to be set to Overdue
                if t['fine'] != calculated_fine or t['status'] != 'Overdue':
                    t['fine'] = calculated_fine
                    t['status'] = 'Overdue'
                    transactions_to_update.append((t['status'], t['fine'], t['transaction_id']))

            # Format dates to string for JSON serialization
            t['issue_date'] = t['issue_date'].isoformat() if t['issue_date'] else None
            t['due_date'] = t['due_date'].isoformat() if t['due_date'] else None
            t['return_date'] = t['return_date'].isoformat() if t['return_date'] else None
        
        # Batch update overdue transactions in the database
        if transactions_to_update:
            update_cursor = conn.cursor()
            update_sql = "UPDATE transactions SET status = %s, fine = %s WHERE id = %s"
            update_cursor.executemany(update_sql, transactions_to_update)
            conn.commit()
            update_cursor.close()

        return jsonify(transactions), 200
    except mysql.connector.Error as err:
        print(f"Error fetching transactions: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/transactions', methods=['POST'])
def issue_book():
    """
    Issues a book to a member.
    Expects JSON: {'book_id', 'member_id', 'issue_date', 'due_date'}
    Decrements available_copies for the book and increments borrowed_books for the member.
    """
    data = request.json
    book_id = data.get('book_id')
    member_id = data.get('member_id')
    issue_date_str = data.get('issue_date')
    due_date_str = data.get('due_date')

    if not all([book_id, member_id, issue_date_str, due_date_str]):
        return jsonify({'message': 'Missing required fields'}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor()
    try:
        # Convert date strings to date objects for comparison/storage
        issue_date = date.fromisoformat(issue_date_str)
        due_date = date.fromisoformat(due_date_str)

        # Check book availability and update
        cursor.execute("SELECT available_copies FROM books WHERE id = %s FOR UPDATE", (book_id,))
        book_info = cursor.fetchone()
        if not book_info or book_info[0] <= 0:
            return jsonify({'message': 'Book not available or not found'}), 400

        # Check if member exists
        cursor.execute("SELECT id FROM users WHERE id = %s", (member_id,))
        if not cursor.fetchone():
            return jsonify({'message': 'Member not found'}), 404

        # Decrement available copies
        cursor.execute("UPDATE books SET available_copies = available_copies - 1 WHERE id = %s", (book_id,))

        # Update member's borrowed count
        cursor.execute("UPDATE users SET borrowed_books = borrowed_books + 1 WHERE id = %s", (member_id,))

        # Create transaction
        transaction_id = 'TR' + str(uuid.uuid4().hex)[:6].upper()
        sql = """
            INSERT INTO transactions (id, book_id, member_id, issue_date, due_date, status, fine)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (transaction_id, book_id, member_id, issue_date, due_date, 'Borrowed', 0.00))
        conn.commit()
        return jsonify({'message': 'Book issued successfully', 'transaction_id': transaction_id}), 201
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error issuing book: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    except ValueError:
        conn.rollback()
        return jsonify({'message': 'Invalid date format. Use YYYY-MM-DD.'}), 400
    except Exception as e:
        conn.rollback()
        print(f"An unexpected error occurred during book issue: {e}")
        return jsonify({'message': "An unexpected server error occurred.", 'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/transactions/<transaction_id>/return', methods=['PUT'])
def return_book(transaction_id):
    """
    Handles book return.
    Expects JSON: {'return_date'}
    Updates transaction status, increments available_copies, decrements borrowed_books.
    Calculates fine if overdue.
    """
    data = request.json
    return_date_str = data.get('return_date')
    if not return_date_str:
        return jsonify({'message': 'Return date is required'}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        # Get transaction details
        cursor.execute("SELECT book_id, member_id, due_date, status FROM transactions WHERE id = %s FOR UPDATE", (transaction_id,))
        transaction = cursor.fetchone()
        if not transaction:
            return jsonify({'message': 'Transaction not found'}), 404

        if transaction['status'] == 'Returned':
            return jsonify({'message': 'Book already returned for this transaction.'}), 400

        book_id = transaction['book_id']
        member_id = transaction['member_id']
        due_date = transaction['due_date']
        current_status = transaction['status'] # Get current status before update

        return_date = date.fromisoformat(return_date_str)

        fine = 0.00
        if return_date > due_date:
            # Calculate fine (e.g., GHS 1 per day overdue)
            days_overdue = (return_date - due_date).days
            fine = float(days_overdue * 1.00) # GHS 1 per day

        # Update transaction
        sql = """
            UPDATE transactions SET
            return_date = %s,
            status = %s,
            fine = %s
            WHERE id = %s
        """
        cursor.execute(sql, (return_date, 'Returned', fine, transaction_id))

        # Only update book and member counts if the book was previously 'Borrowed' or 'Overdue'
        # This prevents double counting if return is called multiple times
        if current_status in ['Borrowed', 'Overdue']:
            # Update book available copies
            cursor.execute("UPDATE books SET available_copies = available_copies + 1 WHERE id = %s", (book_id,))

            # Update member's borrowed count (ensure it doesn't go below zero)
            cursor.execute("UPDATE users SET borrowed_books = GREATEST(0, borrowed_books - 1) WHERE id = %s", (member_id,))

        conn.commit()
        return jsonify({'message': 'Book returned successfully', 'fine': fine}), 200
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error returning book: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    except ValueError:
        return jsonify({'message': 'Invalid date format. Use YYYY-MM-DD.'}), 400
    finally:
        cursor.close()
        conn.close()

@app.route('/transactions/<transaction_id>/pay_fine', methods=['PUT'])
def pay_fine(transaction_id):
    """
    Handles fine payment for a transaction.
    Sets fine to 0 and updates status if it was 'Overdue'.
    """
    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor()
    try:
        # Get current fine and status
        cursor.execute("SELECT fine, status FROM transactions WHERE id = %s FOR UPDATE", (transaction_id,))
        transaction_info = cursor.fetchone()
        if not transaction_info:
            return jsonify({'message': 'Transaction not found'}), 404

        current_fine, current_status = transaction_info
        if current_fine <= 0:
            return jsonify({'message': 'No fine to pay for this transaction'}), 400

        # Update fine to 0 and status (if still overdue, set to 'Returned' if not already)
        new_status = 'Returned' if current_status == 'Overdue' else current_status
        sql = "UPDATE transactions SET fine = 0.00, status = %s WHERE id = %s"
        cursor.execute(sql, (new_status, transaction_id))
        conn.commit()
        return jsonify({'message': 'Fine paid successfully'}), 200
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error paying fine: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

# --- Announcement Endpoints ---
@app.route('/announcements', methods=['POST'])
def add_announcement():
    """
    Adds a new announcement to the database.
    Expects JSON: {'message'}
    """
    data = request.json
    message = data.get('message')

    if not message:
        return jsonify({'message': 'Announcement message is required'}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor()
    try:
        announcement_id = 'ANN' + str(uuid.uuid4().hex)[:7].upper() # e.g., ANN123ABC
        sql = "INSERT INTO announcements (id, message, timestamp) VALUES (%s, %s, NOW())"
        cursor.execute(sql, (announcement_id, message))
        conn.commit()
        return jsonify({'message': 'Announcement posted successfully', 'id': announcement_id}), 201
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error adding announcement: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/announcements', methods=['GET'])
def get_announcements():
    """
    Fetches all announcements from the database.
    """
    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        # Order by timestamp descending to get newest first
        cursor.execute("SELECT id, message, timestamp FROM announcements ORDER BY timestamp DESC")
        announcements = cursor.fetchall()
        # Format timestamp for JSON serialization
        for ann in announcements:
            if ann['timestamp']:
                ann['timestamp'] = ann['timestamp'].isoformat()
        return jsonify(announcements), 200
    except mysql.connector.Error as err:
        print(f"Error fetching announcements: {err}")
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

# --- SMS Sending Endpoint (Simulated) ---
@app.route('/send_sms', methods=['POST'])
def send_sms_to_members_endpoint():
    """
    Sends an SMS message to all members who have a phone number.
    This is a simulated function and will print to the console.
    Expects JSON: {'message'}
    """
    data = request.json
    message_body = data.get('message')

    if not message_body:
        return jsonify({'message': 'SMS message is required'}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection failed'}), 500

    cursor = conn.cursor(dictionary=True)
    sent_count = 0
    failed_numbers = []

    try:
        # Fetch all members with a phone number
        cursor.execute("SELECT full_name, phone FROM users WHERE phone IS NOT NULL AND phone != ''")
        members = cursor.fetchall()

        if not members:
            return jsonify({'message': 'No members with phone numbers found to send SMS.'}), 200

        for member in members:
            phone_number = member['phone']
            # In a real scenario, you'd validate phone_number format here
            # For simulation, we'll just print
            if send_sms_message(phone_number, message_body): # Call the simulated function
                sent_count += 1
            else:
                # In simulation, this path is unlikely unless SMS_SIMULATION_ENABLED is False
                failed_numbers.append(phone_number)
        
        response_message = f"SMS simulated to {sent_count} members."
        if failed_numbers:
            response_message += f" Failed for numbers: {', '.join(failed_numbers)}."
            return jsonify({"message": response_message, "sent_count": sent_count, "failed_numbers": failed_numbers}), 202 # Accepted but with issues
        
        return jsonify({"message": response_message, "sent_count": sent_count}), 200

    except mysql.connector.Error as err:
        print(f"Database error fetching members for SMS simulation: {err}")
        return jsonify({"message": "Database error fetching members for SMS simulation.", "error": str(err)}), 500
    except Exception as e:
        print(f"An unexpected error occurred during SMS simulation: {e}")
        return jsonify({"message": "An unexpected server error occurred during SMS simulation.", "error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# Run the Flask app
if __name__ == '__main__':
    # Ensure the database connection can be established on startup
    print("Attempting to connect to the database...")
    test_conn = get_db_connection()
    if test_conn:
        print("Database connection successful!")
        test_conn.close()
    else:
        print("Failed to connect to the database. Please check your DB_CONFIG and MySQL server.")
        print("Exiting...")
        exit(1) # Exit if database connection fails on startup

    app.run(debug=True, port=5000) # Run on port 5000 as configured in frontend JS
