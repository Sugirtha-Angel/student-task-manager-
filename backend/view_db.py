"""
Script to view the SQLite database contents
Run this when Flask backend is NOT running
"""
import sqlite3
from datetime import datetime

# Connect to database
conn = sqlite3.connect('instance/tasks.db')
cursor = conn.cursor()

print("=" * 60)
print("STUDENT TASK MANAGER - DATABASE VIEWER")
print("=" * 60)

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print(f"\n📊 Tables found: {[t[0] for t in tables]}")

# USERS TABLE
print("\n" + "=" * 60)
print("👥 USERS TABLE")
print("=" * 60)
try:
    cursor.execute('SELECT id, name, email, role, created_at FROM users ORDER BY id')
    users = cursor.fetchall()
    print(f"Total Users: {len(users)}\n")
    for u in users:
        print(f"ID: {u[0]}")
        print(f"  Name:  {u[1]}")
        print(f"  Email: {u[2]}")
        print(f"  Role:  {u[3]}")
        if u[4]:
            print(f"  Created: {u[4]}")
        print()
except Exception as e:
    print(f"Error: {e}")

# TASKS TABLE
print("=" * 60)
print("📝 TASKS TABLE")
print("=" * 60)
try:
    cursor.execute('SELECT id, title, description, deadline, created_by, created_at FROM tasks ORDER BY id')
    tasks = cursor.fetchall()
    print(f"Total Tasks: {len(tasks)}\n")
    for t in tasks:
        print(f"Task ID: {t[0]}")
        print(f"  Title:       {t[1]}")
        print(f"  Description: {t[2][:50] + '...' if t[2] and len(t[2]) > 50 else t[2]}")
        print(f"  Deadline:    {t[3]}")
        print(f"  Created By:  Teacher ID {t[4]}")
        print()
except Exception as e:
    print(f"Error: {e}")

# TASK ASSIGNMENTS TABLE
print("=" * 60)
print("✅ TASK ASSIGNMENTS TABLE")
print("=" * 60)
try:
    cursor.execute('SELECT id, task_id, student_id, status, completed_at, submitted_at FROM task_assignments ORDER BY id LIMIT 20')
    assignments = cursor.fetchall()
    print(f"Total Assignments: {len(assignments)} (showing first 20)\n")
    for a in assignments:
        print(f"Assignment ID: {a[0]}")
        print(f"  Task ID:     {a[1]}")
        print(f"  Student ID:  {a[2]}")
        print(f"  Status:      {a[3]}")
        if a[4]:
            print(f"  Completed:   {a[4]}")
        if a[5]:
            print(f"  Submitted:   {a[5]}")
        print()
except Exception as e:
    print(f"Error: {e}")

conn.close()
print("=" * 60)
print("Database file: tasks.db")
print("=" * 60)
