-- Create the database if it doesn't exist
CREATE DATABASE IF NOT EXISTS library_db;

-- Use the newly created database
USE library_db;

-- Table for Library Users (Members and potentially Admins)
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(255) PRIMARY KEY, -- Unique Member ID (e.g., MB123ABC)
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20), -- Optional for admin-added, but required for registration
    password_hash VARCHAR(255) NOT NULL, -- Storing hashed passwords
    membership_type VARCHAR(50) DEFAULT 'Standard', -- e.g., 'Standard', 'Premium', 'Student'
    borrowed_books INT DEFAULT 0, -- Count of books currently borrowed by the member
    address TEXT, -- Optional: for member's physical address
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table for Books
CREATE TABLE IF NOT EXISTS books (
    id VARCHAR(255) PRIMARY KEY, -- Unique Book ID (e.g., BK123456)
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255) NOT NULL,
    isbn VARCHAR(13) UNIQUE NOT NULL, -- ISBN-13 is 13 digits
    category VARCHAR(100), -- e.g., Fiction, Science, History, etc.
    publisher VARCHAR(255),
    publication_year INT,
    copies INT DEFAULT 1, -- Total number of copies of this book
    available_copies INT DEFAULT 1 -- Number of copies currently available for loan
);

-- Table for Transactions (Borrowing and Returning)
CREATE TABLE IF NOT EXISTS transactions (
    id VARCHAR(255) PRIMARY KEY, -- Unique Transaction ID (e.g., TR123456)
    book_id VARCHAR(255) NOT NULL,
    member_id VARCHAR(255) NOT NULL,
    issue_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE, -- Null if not yet returned
    status VARCHAR(50) NOT NULL, -- e.g., 'Borrowed', 'Returned', 'Overdue'
    fine DECIMAL(10, 2) DEFAULT 0.00, -- Fine amount, if any
    
    -- Foreign Key Constraints
    FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (member_id) REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE
    -- Using ON DELETE RESTRICT to prevent deleting books/members with active transactions
    -- Consider ON DELETE CASCADE if you want to automatically delete transactions when book/member is deleted
);

-- Table for Announcements
CREATE TABLE IF NOT EXISTS announcements (
    id VARCHAR(255) PRIMARY KEY, -- Unique Announcement ID (e.g., ANN123ABC)
    message TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Optional: Add an admin user for initial login (for testing purposes, replace in production)
-- The password 'admin123' is hardcoded in the Flask app's /login endpoint for simplicity.
-- This INSERT is primarily for database consistency if you later implement DB-based admin authentication.
INSERT IGNORE INTO users (id, full_name, email, phone, password_hash, membership_type)
VALUES ('ADMIN001', 'Admin User', 'admin@library.com', NULL, 'pbkdf2:sha256:260000$hN4pP2g4$f1b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4', 'Admin');
