-- Copyright © Devin B. Royal. All Rights Reserved.
-- Digital Document Approval Platform Initial Migration
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, role TEXT DEFAULT 'reviewer', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS documents (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT, status TEXT DEFAULT 'draft', owner_id INTEGER REFERENCES users(id), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS approval_steps (id INTEGER PRIMARY KEY AUTOINCREMENT, document_id INTEGER REFERENCES documents(id), step_order INTEGER NOT NULL DEFAULT 1, approver_id INTEGER REFERENCES users(id), status TEXT DEFAULT 'pending');
CREATE TABLE IF NOT EXISTS approvals (id INTEGER PRIMARY KEY AUTOINCREMENT, document_id INTEGER REFERENCES documents(id), approver_id INTEGER REFERENCES users(id), decision TEXT, decided_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS comments (id INTEGER PRIMARY KEY AUTOINCREMENT, document_id INTEGER REFERENCES documents(id), author_id INTEGER REFERENCES users(id), body TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
-- Copyright © Devin B. Royal. All Rights Reserved.
