# Student Task Manager

A production-ready web application for managing student tasks with real-time updates, built using React, Flask, SQLite, and Python.

## Features

### Core Features
- **Authentication System**: Secure login/logout with JWT tokens and bcrypt password hashing
- **Role-Based Access Control**: Separate dashboards for Teachers and Students
- **Task Management**: Create, update, delete, and assign tasks with deadlines
- **Real-Time Updates**: WebSocket integration for instant task completion notifications
- **Analytics Dashboard**: Comprehensive analytics for task completion rates and student performance
- **Time-Based Logic**: Automatic late task detection based on deadlines

### Teacher Features
- Create and manage tasks
- Assign tasks to multiple students
- View real-time task completion status
- Detailed analytics per task
- Track completion rates and late submissions
- Filter and search functionality

### Student Features
- View assigned tasks
- Mark tasks as completed
- Track task status (Pending/Completed/Late)
- Filter tasks by status
- View submission history

## Tech Stack

### Frontend
- **React 19** with hooks
- **Material-UI (MUI)** for modern UI components
- **React Router** for navigation
- **Axios** for API calls
- **Socket.IO Client** for real-time updates
- **Chart.js** for analytics visualization

### Backend
- **Flask** (Python) REST API
- **Flask-SQLAlchemy** ORM
- **SQLite** database
- **Flask-JWT-Extended** for authentication
- **Flask-SocketIO** for WebSockets
- **bcrypt** for password hashing

## Project Structure

```
task-manager/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── models.py              # Database models
│   ├── routes/
│   │   ├── auth.py           # Authentication routes
│   │   ├── tasks.py          # Task management routes
│   │   └── analytics.py      # Analytics routes
│   ├── requirements.txt       # Python dependencies
│   └── .env                  # Environment variables
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Login.js
│   │   │   ├── Register.js
│   │   │   ├── TeacherDashboard.js
│   │   │   └── StudentDashboard.js
│   │   ├── services/
│   │   │   ├── AuthService.js
│   │   │   ├── TaskService.js
│   │   │   └── AnalyticsService.js
│   │   ├── App.js
│   │   └── index.js
│   ├── package.json
│   └── .env
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- Node.js 14 or higher
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (optional but recommended):
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # macOS/Linux
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables in `.env` file:
```
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-this-in-production
JWT_SECRET_KEY=your-jwt-secret-key-change-this-in-production
SQLALCHEMY_DATABASE_URI=sqlite:///tasks.db
SQLALCHEMY_TRACK_MODIFICATIONS=False
```

5. Run the Flask server:
```bash
python app.py
```

The backend will run on `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment variables in `.env` file:
```
REACT_APP_API_URL=http://localhost:5000/api
```

4. Start the development server:
```bash
npm start
```

The frontend will run on `http://localhost:3000`

## Usage

### Quick Start with Sample Data

1. **Seed the database with sample data** (optional but recommended for testing):
```bash
cd backend
python seed_data.py
```

This creates:
- 1 teacher account
- 5 student accounts
- 4 tasks with various statuses
- Pre-populated assignments

2. **Start the application**:
   - Double-click `start.bat` (Windows)
   - Or manually start backend and frontend as described above

3. **Login with sample credentials**:
   - Teacher: `teacher@example.com` / `password123`
   - Student 1: `student1@example.com` / `password123`
   - Student 2: `student2@example.com` / `password123`
   - (and so on...)

### Registration
1. Navigate to the registration page
2. Fill in your details (name, email, password)
3. Select your role (Teacher or Student)
4. Click Register

### For Teachers
1. Login with your credentials
2. Create new tasks by clicking "Create New Task"
3. Fill in task details (title, description, deadline)
4. Assign tasks to students by clicking on their names
5. View task analytics by clicking the view icon
6. Monitor real-time updates as students complete tasks

### For Students
1. Login with your credentials
2. View all assigned tasks
3. Filter tasks by status (All, Pending, Completed, Late)
4. Click "Mark Complete" to submit a task
5. View task status and submission history

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user
- `GET /api/auth/users/students` - Get all students (Teacher only)

### Tasks
- `POST /api/tasks/create` - Create new task (Teacher only)
- `POST /api/tasks/assign` - Assign students to task (Teacher only)
- `GET /api/tasks/list` - List tasks (based on role)
- `GET /api/tasks/:id` - Get specific task
- `PUT /api/tasks/:id` - Update task (Teacher only)
- `DELETE /api/tasks/:id` - Delete task (Teacher only)
- `POST /api/tasks/:id/complete` - Mark task as complete (Student only)
- `GET /api/tasks/my-assignments` - Get student's assignments

### Analytics
- `GET /api/analytics/task/:id` - Get task analytics (Teacher only)
- `GET /api/analytics/summary` - Get teacher summary

## Database Schema

### Users Table
- id (Primary Key)
- name
- email (Unique)
- password (Hashed)
- role (teacher/student)
- created_at

### Tasks Table
- id (Primary Key)
- title
- description
- deadline
- created_by (Foreign Key to Users)
- created_at

### TaskAssignments Table
- id (Primary Key)
- task_id (Foreign Key to Tasks)
- student_id (Foreign Key to Users)
- status (pending/completed/late)
- completed_at
- submitted_at

## Real-Time Features

The application uses Socket.IO for real-time communication:
- Teachers receive instant notifications when students complete tasks
- Task status updates automatically without page refresh
- Live analytics dashboard updates

## Security Features

- **Password Hashing**: Bcrypt for secure password storage
- **JWT Authentication**: Stateless authentication with access tokens
- **Role-Based Access Control**: Middleware protects teacher-only routes
- **CORS Protection**: Configured for specific origins
- **Input Validation**: Server-side validation for all inputs

## Testing

### Sample Test Data

You can create test data using these steps:

1. Register a teacher account
2. Register 2-3 student accounts
3. As teacher, create tasks and assign to students
4. Login as students and complete tasks
5. View analytics as teacher

## Troubleshooting

### Backend Issues
- Ensure Flask server is running on port 5000
- Check database connection in `.env`
- Verify all dependencies are installed

### Frontend Issues
- Ensure React app is running on port 3000
- Check API URL in `.env` matches backend
- Clear browser cache if experiencing issues

### Socket.IO Issues
- Ensure both frontend and backend are running
- Check WebSocket connection in browser console
- Verify CORS settings allow connections

## Future Enhancements

- Email notifications for task assignments
- File upload support for task submissions
- Advanced analytics with charts
- Task comments/discussions
- Mobile responsive improvements
- Export analytics to CSV/PDF
- Calendar view for deadlines
- Reminder notifications

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please create an issue in the repository or contact the development team.
