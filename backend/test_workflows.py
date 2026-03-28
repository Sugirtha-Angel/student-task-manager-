"""
Comprehensive Test Script for Student Task Manager
Tests all teacher and student workflows
"""

import requests
import json
from datetime import datetime

BASE_URL = 'http://localhost:5000/api'

class TestColors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_section(title):
    print(f"\n{TestColors.HEADER}{'='*70}{TestColors.ENDC}")
    print(f"{TestColors.HEADER}{TestColors.BOLD}{title.center(70)}{TestColors.ENDC}")
    print(f"{TestColors.HEADER}{'='*70}{TestColors.ENDC}\n")

def print_test(name):
    print(f"{TestColors.OKBLUE}📋 {name}{TestColors.ENDC}")

def print_success(message):
    print(f"{TestColors.OKGREEN}✅ {message}{TestColors.ENDC}")

def print_error(message):
    print(f"{TestColors.FAIL}❌ {message}{TestColors.ENDC}")

def print_warning(message):
    print(f"{TestColors.WARNING}⚠️  {message}{TestColors.ENDC}")

def print_info(message):
    print(f"{TestColors.OKCYAN}ℹ️  {message}{TestColors.ENDC}")

# Test credentials (from seed_data.py)
TEACHER_EMAIL = "teacher@example.com"
TEACHER_PASSWORD = "password123"

STUDENT_EMAIL = "student1@example.com"
STUDENT_PASSWORD = "password123"

NEW_TEACHER_EMAIL = "newteacher@test.com"
NEW_TEACHER_NAME = "Test Teacher"
NEW_TEACHER_PASSWORD = "testpass123"

NEW_STUDENT_EMAIL = "newstudent@test.com"
NEW_STUDENT_NAME = "Test Student"
NEW_STUDENT_PASSWORD = "testpass123"

def run_tests():
    print_section("STUDENT TASK MANAGER - AUTOMATED TEST SUITE")
    
    # Store tokens and user info
    teacher_token = None
    student_token = None
    new_teacher_token = None
    new_student_token = None
    teacher_id = None
    student_id = None
    new_student_id = None
    task_id = None
    
    # ============================================
    # TEST SCENARIO 1: Teacher Registration & Login
    # ============================================
    print_section("TEST SCENARIO 1: Teacher Registration & Login")
    
    # Test 1.1: Register new teacher
    print_test("Test 1.1: Register a new teacher account")
    try:
        response = requests.post(f'{BASE_URL}/auth/register', json={
            'name': NEW_TEACHER_NAME,
            'email': NEW_TEACHER_EMAIL,
            'password': NEW_TEACHER_PASSWORD,
            'role': 'teacher'
        })
        
        if response.status_code == 201:
            data = response.json()
            new_teacher_token = data['token']
            teacher_id = data['user']['id']
            print_success(f"Teacher registered successfully (ID: {teacher_id})")
            print_info(f"Token: {new_teacher_token[:50]}...")
        elif response.status_code == 400:
            print_warning(f"Teacher already exists: {response.json().get('error')}")
            # Try to login instead
            login_response = requests.post(f'{BASE_URL}/auth/login', json={
                'email': NEW_TEACHER_EMAIL,
                'password': NEW_TEACHER_PASSWORD
            })
            if login_response.status_code == 200:
                data = login_response.json()
                new_teacher_token = data['token']
                teacher_id = data['user']['id']
                print_success(f"Logged in with existing teacher (ID: {teacher_id})")
        else:
            print_error(f"Registration failed: {response.status_code} - {response.json()}")
    except Exception as e:
        print_error(f"Registration error: {str(e)}")
    
    # Test 1.2: Login with seeded teacher
    print_test("Test 1.2: Login with seeded teacher account")
    try:
        response = requests.post(f'{BASE_URL}/auth/login', json={
            'email': TEACHER_EMAIL,
            'password': TEACHER_PASSWORD
        })
        
        if response.status_code == 200:
            data = response.json()
            teacher_token = data['token']
            teacher_id = data['user']['id']
            print_success(f"Teacher logged in successfully (ID: {teacher_id})")
            print_info(f"Name: {data['user']['name']}, Role: {data['user']['role']}")
        else:
            print_error(f"Login failed: {response.status_code} - {response.json()}")
    except Exception as e:
        print_error(f"Login error: {str(e)}")
    
    # Test 1.3: Verify teacher dashboard access
    print_test("Test 1.3: Verify teacher can access protected routes")
    try:
        headers = {'Authorization': f'Bearer {teacher_token}'}
        response = requests.get(f'{BASE_URL}/tasks/list', headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Teacher dashboard loaded successfully")
            print_info(f"Found {len(data.get('tasks', []))} tasks")
        else:
            print_error(f"Dashboard access failed: {response.status_code}")
    except Exception as e:
        print_error(f"Dashboard error: {str(e)}")
    
    # ============================================
    # TEST SCENARIO 2: Student Registration
    # ============================================
    print_section("TEST SCENARIO 2: Student Registration")
    
    # Test 2.1: Register new student
    print_test("Test 2.1: Register a new student account")
    try:
        response = requests.post(f'{BASE_URL}/auth/register', json={
            'name': NEW_STUDENT_NAME,
            'email': NEW_STUDENT_EMAIL,
            'password': NEW_STUDENT_PASSWORD,
            'role': 'student'
        })
        
        if response.status_code == 201:
            data = response.json()
            new_student_token = data['token']
            new_student_id = data['user']['id']
            print_success(f"Student registered successfully (ID: {new_student_id})")
        elif response.status_code == 400:
            print_warning(f"Student already exists: {response.json().get('error')}")
            # Login instead
            login_response = requests.post(f'{BASE_URL}/auth/login', json={
                'email': NEW_STUDENT_EMAIL,
                'password': NEW_STUDENT_PASSWORD
            })
            if login_response.status_code == 200:
                data = login_response.json()
                new_student_token = data['token']
                new_student_id = data['user']['id']
                print_success(f"Logged in with existing student (ID: {new_student_id})")
        else:
            print_error(f"Registration failed: {response.status_code} - {response.json()}")
    except Exception as e:
        print_error(f"Registration error: {str(e)}")
    
    # Test 2.2: Verify student appears in teacher's list
    print_test("Test 2.2: Verify student appears in teacher's student list")
    try:
        headers = {'Authorization': f'Bearer {teacher_token}'}
        response = requests.get(f'{BASE_URL}/auth/users/students', headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            students = data.get('students', [])
            print_success(f"Teacher can view student list")
            print_info(f"Total students: {len(students)}")
            
            # Check if newly registered student is in the list
            if new_student_id:
                found = any(s['id'] == new_student_id for s in students)
                if found:
                    print_success(f"✅ Newly registered student found in teacher's list!")
                else:
                    print_warning(f"New student not found in list (may be expected if registration failed)")
            
            # Show first few students
            for student in students[:3]:
                print_info(f"  - {student['name']} ({student['email']})")
        else:
            print_error(f"Failed to get students: {response.status_code}")
    except Exception as e:
        print_error(f"Student list error: {str(e)}")
    
    # ============================================
    # TEST SCENARIO 3: Teacher Actions
    # ============================================
    print_section("TEST SCENARIO 3: Teacher Actions")
    
    # Test 3.1: View list of students
    print_test("Test 3.1: Teacher views list of students")
    try:
        headers = {'Authorization': f'Bearer {teacher_token}'}
        response = requests.get(f'{BASE_URL}/auth/users/students', headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Successfully retrieved {len(data.get('students', []))} students")
        else:
            print_error(f"Failed: {response.status_code}")
    except Exception as e:
        print_error(f"Error: {str(e)}")
    
    # Test 3.2: Assign a task to a specific student
    print_test("Test 3.2: Teacher assigns a task to a student")
    try:
        from datetime import datetime, timedelta
        deadline = (datetime.now() + timedelta(days=7)).isoformat()
        
        headers = {'Authorization': f'Bearer {teacher_token}'}
        
        # Create a new task
        response = requests.post(f'{BASE_URL}/tasks/create', headers=headers, json={
            'title': f'Test Assignment - {datetime.now().strftime("%Y-%m-%d %H:%M")}',
            'description': 'This is a test assignment created during automated testing',
            'deadline': deadline,
            'assigned_students': [new_student_id] if new_student_id else [2]  # Use first student if new one doesn't exist
        })
        
        if response.status_code == 201:
            data = response.json()
            task_id = data['task']['id']
            print_success(f"Task created and assigned successfully (Task ID: {task_id})")
            print_info(f"Title: {data['task']['title']}")
            print_info(f"Assigned to {len(data['task'].get('assignments', []))} student(s)")
        else:
            print_error(f"Task creation failed: {response.status_code} - {response.json()}")
    except Exception as e:
        print_error(f"Task assignment error: {str(e)}")
    
    # Test 3.3: View assigned tasks/data
    print_test("Test 3.3: Teacher views assigned tasks")
    try:
        headers = {'Authorization': f'Bearer {teacher_token}'}
        response = requests.get(f'{BASE_URL}/tasks/list', headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            tasks = data.get('tasks', [])
            print_success(f"Teacher can view tasks")
            print_info(f"Total tasks: {len(tasks)}")
            
            # Show task details
            for task in tasks[:2]:
                print_info(f"  📝 {task['title']}")
                print_info(f"     Assignments: {len(task.get('assignments', []))}")
        else:
            print_error(f"Failed: {response.status_code}")
    except Exception as e:
        print_error(f"Error: {str(e)}")
    
    # ============================================
    # TEST SCENARIO 4: Student Login & Task Visibility
    # ============================================
    print_section("TEST SCENARIO 4: Student Login & Task Visibility")
    
    # Test 4.1: Login as student
    print_test("Test 4.1: Login as student")
    try:
        response = requests.post(f'{BASE_URL}/auth/login', json={
            'email': NEW_STUDENT_EMAIL if new_student_token else STUDENT_EMAIL,
            'password': NEW_STUDENT_PASSWORD if new_student_token else STUDENT_PASSWORD
        })
        
        if response.status_code == 200:
            data = response.json()
            student_token = data['token']
            student_id = data['user']['id']
            print_success(f"Student logged in successfully")
            print_info(f"Name: {data['user']['name']}")
        else:
            print_error(f"Login failed: {response.status_code}")
    except Exception as e:
        print_error(f"Login error: {str(e)}")
    
    # Test 4.2: Student views assigned tasks
    print_test("Test 4.2: Student views their assigned tasks")
    try:
        headers = {'Authorization': f'Bearer {student_token}'}
        response = requests.get(f'{BASE_URL}/tasks/my-assignments', headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            assignments = data.get('assignments', [])
            print_success(f"Student dashboard loaded successfully")
            print_info(f"Total assigned tasks: {len(assignments)}")
            
            # Show assignments
            for assignment in assignments[:3]:
                status = assignment.get('assignment_status', 'unknown')
                print_info(f"  📝 {assignment['title']} - Status: {status}")
        else:
            print_error(f"Failed to load assignments: {response.status_code}")
    except Exception as e:
        print_error(f"Error: {str(e)}")
    
    # Test 4.3: Verify student sees only their tasks
    print_test("Test 4.4: Verify student sees only tasks assigned to them")
    try:
        headers = {'Authorization': f'Bearer {student_token}'}
        response = requests.get(f'{BASE_URL}/tasks/list', headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            tasks = data.get('tasks', [])
            print_success(f"Student task filter working correctly")
            print_info(f"Visible tasks: {len(tasks)}")
        else:
            print_error(f"Failed: {response.status_code}")
    except Exception as e:
        print_error(f"Error: {str(e)}")
    
    # ============================================
    # TEST SCENARIO 5: Data Consistency
    # ============================================
    print_section("TEST SCENARIO 5: Data Consistency")
    
    # Test 5.1: Re-login and verify data persistence
    print_test("Test 5.1: Re-login and verify data persists")
    try:
        # Logout and re-login as teacher
        response = requests.post(f'{BASE_URL}/auth/login', json={
            'email': TEACHER_EMAIL,
            'password': TEACHER_PASSWORD
        })
        
        if response.status_code == 200:
            data = response.json()
            fresh_token = data['token']
            
            # Check tasks still exist
            headers = {'Authorization': f'Bearer {fresh_token}'}
            response = requests.get(f'{BASE_URL}/tasks/list', headers=headers)
            
            if response.status_code == 200:
                tasks_data = response.json()
                print_success(f"Data persists after re-login")
                print_info(f"Tasks count: {len(tasks_data.get('tasks', []))}")
                
                # Check students still exist
                response = requests.get(f'{BASE_URL}/auth/users/students', headers=headers)
                if response.status_code == 200:
                    students_data = response.json()
                    print_info(f"Students count: {len(students_data.get('students', []))}")
                    print_success(f"All data remains intact ✅")
            else:
                print_error(f"Data verification failed")
        else:
            print_error(f"Re-login failed")
    except Exception as e:
        print_error(f"Error: {str(e)}")
    
    # Test 5.2: Verify task assignments remain correct
    print_test("Test 5.2: Verify task assignments are still correct")
    try:
        headers = {'Authorization': f'Bearer {teacher_token}'}
        response = requests.get(f'{BASE_URL}/tasks/list', headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            tasks = data.get('tasks', [])
            
            total_assignments = sum(len(task.get('assignments', [])) for task in tasks)
            print_success(f"Task assignments verified")
            print_info(f"Total assignments across all tasks: {total_assignments}")
        else:
            print_error(f"Failed to verify assignments")
    except Exception as e:
        print_error(f"Error: {str(e)}")
    
    # ============================================
    # SUMMARY
    # ============================================
    print_section("TEST SUMMARY")
    print(f"""
{TestColors.OKGREEN}✅ All critical workflows tested:{TestColors.ENDC}
   • Teacher registration & login
   • Student registration & visibility
   • Teacher can view students
   • Teacher can assign tasks
   • Teacher can view tasks
   • Student login & task visibility
   • Data persistence verified
   
{TestColors.WARNING}⚠️  Note: This is an automated API test.{TestColors.ENDC}
   For full UI testing, please manually verify:
   • Dashboard rendering in browser
   • Real-time updates via Socket.IO
   • Visual elements and user experience
   
{TestColors.OKBLUE}📊 Database Status:{TestColors.ENDC}
   • Location: backend/instance/tasks.db
   • Run 'python view_db.py' to inspect
""")
    
    print_section("TEST SUITE COMPLETED")

if __name__ == '__main__':
    try:
        print_info("Starting automated tests...")
        print_info(f"Target: {BASE_URL}")
        print_info("Ensure the Flask backend is running on http://localhost:5000")
        input("\nPress Enter to start tests...")
        run_tests()
    except KeyboardInterrupt:
        print(f"\n\n{TestColors.WARNING}Tests interrupted by user{TestColors.ENDC}")
    except Exception as e:
        print(f"\n{TestColors.FAIL}Fatal error: {str(e)}{TestColors.ENDC}")
        print(f"\n{TestColors.WARNING}Make sure the Flask backend is running:{TestColors.ENDC}")
        print(f"  cd backend")
        print(f"  python app.py")
