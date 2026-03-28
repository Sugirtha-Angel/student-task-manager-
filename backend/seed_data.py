"""
Sample Data Seeder for Student Task Manager
Run this script to populate the database with sample data for testing.
"""

from app import app
from models import db, User, Task, TaskAssignment
from datetime import datetime, timedelta
import bcrypt


def seed_data():
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        print("Creating sample users...")
        
        # Create teacher
        teacher_password = bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        teacher = User(
            name="Mr. Johnson",
            email="teacher@example.com",
            password=teacher_password,
            role="teacher"
        )
        db.session.add(teacher)
        
        # Create students
        students_data = [
            ("Alice Williams", "student1@example.com"),
            ("Bob Martinez", "student2@example.com"),
            ("Carol Chen", "student3@example.com"),
            ("David Brown", "student4@example.com"),
            ("Eva Garcia", "student5@example.com"),
        ]
        
        students = []
        for name, email in students_data:
            student_password = bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            student = User(
                name=name,
                email=email,
                password=student_password,
                role="student"
            )
            db.session.add(student)
            students.append(student)
        
        db.session.commit()
        print(f"✓ Created {len(students) + 1} users")
        
        # Create tasks
        print("Creating sample tasks...")
        
        tasks_data = [
            {
                "title": "Math Assignment - Chapter 5",
                "description": "Complete exercises 1-20 from Chapter 5 on quadratic equations.",
                "days_until_deadline": 7,
            },
            {
                "title": "Science Project - Solar System",
                "description": "Create a model of the solar system with all planets labeled correctly.",
                "days_until_deadline": 14,
            },
            {
                "title": "English Essay - Shakespeare",
                "description": "Write a 1000-word essay analyzing themes in Hamlet.",
                "days_until_deadline": -2,  # Past deadline
            },
            {
                "title": "History Report - World War II",
                "description": "Research and write about the major causes of World War II.",
                "days_until_deadline": 3,
            },
        ]
        
        tasks = []
        for task_data in tasks_data:
            deadline = datetime.utcnow() + timedelta(days=task_data['days_until_deadline'])
            task = Task(
                title=task_data['title'],
                description=task_data['description'],
                deadline=deadline,
                created_by=teacher.id
            )
            db.session.add(task)
            tasks.append(task)
        
        db.session.commit()
        print(f"✓ Created {len(tasks)} tasks")
        
        # Assign tasks to students
        print("Assigning tasks to students...")
        
        # Assign all students to all tasks
        for task in tasks:
            for i, student in enumerate(students):
                # Determine status based on task deadline
                if task.deadline < datetime.utcnow():
                    # Past deadline - some completed late, some pending
                    if i % 3 == 0:  # Every 3rd student completed late
                        status = 'late'
                        completed_at = task.deadline + timedelta(days=1)
                        submitted_at = completed_at
                    else:
                        status = 'pending'
                        completed_at = None
                        submitted_at = None
                else:
                    # Future deadline - some completed, some pending
                    if i % 2 == 0:  # Half completed
                        status = 'completed'
                        completed_at = datetime.utcnow() - timedelta(hours=i*5)
                        submitted_at = completed_at
                    else:
                        status = 'pending'
                        completed_at = None
                        submitted_at = None
                
                assignment = TaskAssignment(
                    task_id=task.id,
                    student_id=student.id,
                    status=status,
                    completed_at=completed_at,
                    submitted_at=submitted_at
                )
                db.session.add(assignment)
        
        db.session.commit()
        print(f"✓ Created assignments for all tasks")
        
        print("\n" + "="*50)
        print("Sample data created successfully!")
        print("="*50)
        print("\nTest Credentials:")
        print("\nTeacher Account:")
        print("  Email: teacher@example.com")
        print("  Password: password123")
        print("\nStudent Accounts:")
        for i, (name, email) in enumerate(students_data):
            print(f"  {name}:")
            print(f"    Email: {email}")
            print(f"    Password: password123")
        print("\nLogin to test the application!")
        print("="*50)


if __name__ == '__main__':
    seed_data()
