# Architecture Overview - Student Task Manager

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                      (React Frontend)                           │
│                     http://localhost:3000                       │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │    Login     │  │   Teacher    │  │   Student    │         │
│  │    Page      │  │  Dashboard   │  │  Dashboard   │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                 │
│  ┌──────────────────────────────────────────────────┐          │
│  │        Material-UI Components & Styling          │          │
│  └──────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              ↕ HTTP/HTTPS (Axios)
┌─────────────────────────────────────────────────────────────────┐
│                        API LAYER                                │
│                     (Flask Backend)                             │
│                   http://localhost:5000                         │
│                                                                 │
│  ┌──────────────────────────────────────────────────┐          │
│  │              Authentication Routes               │          │
│  │         /api/auth/register, /login, /me          │          │
│  └──────────────────────────────────────────────────┘          │
│                                                                 │
│  ┌──────────────────────────────────────────────────┐          │
│  │                Task Routes                       │          │
│  │    /api/tasks/create, /list, /complete, ...      │          │
│  └──────────────────────────────────────────────────┘          │
│                                                                 │
│  ┌──────────────────────────────────────────────────┐          │
│  │             Analytics Routes                     │          │
│  │        /api/analytics/task/:id, /summary          │          │
│  └──────────────────────────────────────────────────┘          │
│                                                                 │
│  ┌──────────────────────────────────────────────────┐          │
│  │           JWT Middleware & Auth                  │          │
│  └──────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                    ↕ SQLAlchemy ORM                 ↕ WebSocket
┌──────────────────────┐              ┌──────────────────────────┐
│    Database Layer    │              │   Real-Time Layer        │
│      (SQLite)        │              │    (Socket.IO)           │
│                      │              │                          │
│  ┌────────────────┐  │              │  ┌────────────────────┐  │
│  │    Users       │  │              │  │  WebSocket Server  │  │
│  │  - id          │  │              │  │  - Connect/Disconnect│
│  │  - name        │  │              │  │  - Join Rooms      │
│  │  - email       │  │              │  │  - Emit Events     │
│  │  - password    │  │              │  └────────────────────┘  │
│  │  - role        │  │              │            ↕             │
│  └────────────────┘  │              │  ┌────────────────────┐  │
│                      │              │  │  Real-Time Events  │  │
│  ┌────────────────┐  │              │  │  - task_completed  │  │
│  │    Tasks       │  │              │  │  - Status updates  │  │
│  │  - id          │  │              │  └────────────────────┘  │
│  │  - title       │  │              │
│  │  - description │  │              │
│  │  - deadline    │  │              │
│  └────────────────┘  │              │
│                      │              │
│  ┌────────────────┐  │              │
│  │TaskAssignments │  │              │
│  │  - id          │  │              │
│  │  - task_id     │  │              │
│  │  - student_id  │  │              │
│  │  - status      │  │              │
│  │  - timestamps  │  │              │
│  └────────────────┘  │              │
└──────────────────────┘              └──────────────────────────┘
```

---

## Application Flow

### User Registration Flow
```
1. User visits /register
2. Fills registration form (name, email, password, role)
3. Frontend sends POST to /api/auth/register
4. Backend validates input
5. Hashes password with bcrypt
6. Creates user in database
7. Generates JWT token
8. Returns user data + token
9. Frontend stores token in localStorage
10. Redirects to appropriate dashboard
```

### User Login Flow
```
1. User visits /login
2. Enters credentials (email, password)
3. Frontend sends POST to /api/auth/login
4. Backend finds user by email
5. Verifies password with bcrypt
6. Generates JWT token
7. Returns user data + token
8. Frontend stores token
9. Redirects based on role
```

### Teacher Creates Task Flow
```
1. Teacher clicks "Create New Task"
2. Fills form (title, description, deadline, students)
3. Frontend sends POST to /api/tasks/create
4. Backend verifies teacher role
5. Validates task data
6. Creates task in database
7. Creates task assignments for selected students
8. Returns created task
9. Updates dashboard UI
```

### Student Completes Task Flow
```
1. Student views assigned tasks
2. Clicks "Mark Complete" on a task
3. Confirms completion
4. Frontend sends POST to /api/tasks/:id/complete
5. Backend verifies student role
6. Checks if task is assigned to student
7. Determines if late (compares to deadline)
8. Updates assignment status
9. Records completion timestamp
10. Emits SocketIO event: 'task_completed'
11. Teacher dashboard receives update in real-time
12. UI updates automatically
```

### Real-Time Update Flow
```
1. Teacher logs in
2. Frontend establishes SocketIO connection
3. Emits 'join_teacher_room' with teacher ID
4. Server adds teacher to room: 'teacher_{id}'
5. Student completes task
6. Backend emits 'task_completed' event
7. SocketIO broadcasts to teacher's room
8. Teacher dashboard listens for event
9. On receive, refreshes task data
10. UI updates without page reload
```

---

## Component Hierarchy

### Frontend Structure
```
App.js
├── ThemeProvider (Material-UI)
├── Router
│   ├── Login Page
│   │   └── LoginForm
│   ├── Register Page
│   │   └── RegistrationForm
│   ├── Teacher Dashboard
│   │   ├── Header (user info, logout)
│   │   ├── CreateTaskButton
│   │   ├── TaskList
│   │   │   └── TaskCard (multiple)
│   │   │       ├── TaskDetails
│   │   │       ├── AssignmentStatus
│   │   │       └── ActionButtons
│   │   └── AnalyticsDialog
│   │       └── StatisticsCharts
│   └── Student Dashboard
│       ├── Header (user info, logout)
│       ├── FilterChips
│       └── AssignmentList
│           └── AssignmentCard (multiple)
│               ├── TaskInfo
│               ├── DeadlineWarning
│               └── CompleteButton
```

### Backend Structure
```
app.py (Flask Application)
├── Configuration
├── Extensions Initialization
├── Database Models
├── Blueprints
│   ├── auth.py
│   │   ├── /register
│   │   ├── /login
│   │   ├── /me
│   │   └── /users/students
│   ├── tasks.py
│   │   ├── /create
│   │   ├── /assign
│   │   ├── /list
│   │   ├── /:id (GET, PUT, DELETE)
│   │   ├── /:id/complete
│   │   └── /my-assignments
│   └── analytics.py
│       ├── /task/:id
│       └── /summary
├── SocketIO Handlers
│   ├── connect
│   ├── disconnect
│   └── join_teacher_room
└── Error Handlers
```

---

## Data Flow Diagram

```
┌──────────┐
│  Student │
└────┬─────┘
     │ 1. Completes Task
     ↓
┌─────────────────┐
│  Frontend API   │
│  (Axios Call)   │
└────┬────────────┘
     │ 2. POST /tasks/:id/complete
     │    Headers: Authorization: Bearer <token>
     ↓
┌─────────────────┐
│  Flask Route    │
│  tasks.py       │
└────┬────────────┘
     │ 3. Verify JWT Token
     │ 4. Check Authorization
     ↓
┌─────────────────┐
│  Business Logic │
│  - Check deadline│
│  - Set status   │
│  - Record time  │
└────┬────────────┘
     │ 5. Update Database
     ↓
┌─────────────────┐
│  SQLAlchemy ORM │
└────┬────────────┘
     │ 6. UPDATE task_assignments ...
     ↓
┌─────────────────┐
│   SQLite DB     │
└────┬────────────┘
     │ 7. Emit Socket Event
     ↓
┌─────────────────┐
│  SocketIO Server│
└────┬────────────┘
     │ 8. Broadcast to room
     ↓
┌─────────────────┐
│  Teacher Room   │
└────┬────────────┘
     │ 9. Receive event
     ↓
┌─────────────────┐
│ Teacher Dashboard│
│  Auto-refresh   │
└────┬────────────┘
     │ 10. GET /tasks/list
     ↓
┌─────────────────┐
│  Updated UI     │
└─────────────────┘
```

---

## Security Layers

```
┌─────────────────────────────────────┐
│     Layer 1: Transport Security     │
│         (HTTPS/TLS in prod)         │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│     Layer 2: CORS Protection        │
│    (Allowed origins configured)     │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│     Layer 3: JWT Authentication     │
│   (Token validation middleware)     │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│     Layer 4: Role Authorization     │
│   (Role-based access control)       │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│     Layer 5: Input Validation       │
│   (Server-side validation)          │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│     Layer 6: Password Hashing       │
│        (bcrypt algorithm)           │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│     Layer 7: SQL Injection          │
│      (ORM parameterization)         │
└─────────────────────────────────────┘
```

---

## Technology Stack Details

### Frontend Dependencies
```json
{
  "react": "^19.2.4",
  "react-dom": "^19.2.4",
  "react-router-dom": "latest",
  "axios": "latest",
  "@mui/material": "latest",
  "@emotion/react": "latest",
  "@emotion/styled": "latest",
  "socket.io-client": "latest",
  "chart.js": "latest",
  "react-chartjs-2": "latest"
}
```

### Backend Dependencies
```txt
Flask==3.0.0
Flask-CORS==4.0.0
Flask-SQLAlchemy==3.1.1
Flask-SocketIO==5.3.6
Flask-JWT-Extended==4.6.0
bcrypt==4.1.2
python-dotenv==1.0.0
eventlet==0.34.2
python-dateutil==2.8.2
```

---

## Deployment Architecture

### Development
```
┌──────────────┐    ┌──────────────┐
│   React Dev  │───▶│  Flask Dev   │
│   Server     │◀───│  Server      │
│   (Port 3000)│    │  (Port 5000) │
└──────────────┘    └──────┬───────┘
                           │
                    ┌──────▼───────┐
                    │   SQLite     │
                    │   Database   │
                    └──────────────┘
```

### Production
```
┌──────────────────────────────────────────┐
│              CDN (Cloudflare)            │
│         Static Assets Caching            │
└───────────────┬──────────────────────────┘
                ↓
┌──────────────────────────────────────────┐
│          Load Balancer (Nginx)           │
│         SSL Termination                  │
└───────────────┬──────────────────────────┘
                ↓
        ┌───────┴───────┐
        ↓               ↓
┌──────────────┐  ┌──────────────┐
│  Frontend    │  │   Backend    │
│  (S3/Netlify)│  │  (EC2/Heroku)│
└──────────────┘  └──────┬───────┘
                         ↓
                  ┌──────────────┐
                  │  PostgreSQL  │
                  │  (RDS)       │
                  └──────────────┘
                         ↓
                  ┌──────────────┐
                  │    Redis     │
                  │  (Cache)     │
                  └──────────────┘
```

---

## API Request Lifecycle

```
Client Request
     ↓
┌─────────────────┐
│  CORS Check     │ → Reject or Allow
└────────┬────────┘
         ↓
┌─────────────────┐
│  JWT Validate   │ → 401 Unauthorized
└────────┬────────┘
         ↓
┌─────────────────┐
│  Role Check     │ → 403 Forbidden
└────────┬────────┘
         ↓
┌─────────────────┐
│  Input Validate │ → 400 Bad Request
└────────┬────────┘
         ↓
┌─────────────────┐
│  Business Logic │
└────────┬────────┘
         ↓
┌─────────────────┐
│  Database Op    │ → 500 Error
└────────┬────────┘
         ↓
┌─────────────────┐
│  Response       │ → 200/201 Success
└─────────────────┘
```

---

This architecture ensures:
✅ Scalability
✅ Security
✅ Maintainability
✅ Performance
✅ Reliability
✅ User Experience
