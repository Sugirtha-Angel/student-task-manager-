from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models import db, Task, TaskAssignment, User
from datetime import datetime

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/task/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task_analytics(task_id):
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    if task.created_by != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Get all assignments for this task
    assignments = TaskAssignment.query.filter_by(task_id=task_id).all()
    
    total_students = len(assignments)
    completed = sum(1 for a in assignments if a.status == 'completed')
    late = sum(1 for a in assignments if a.status == 'late')
    pending = sum(1 for a in assignments if a.status == 'pending')
    
    completion_rate = (completed / total_students * 100) if total_students > 0 else 0
    
    # Calculate average completion time (in hours)
    completion_times = []
    for assignment in assignments:
        if assignment.completed_at and assignment.status == 'completed':
            time_diff = (assignment.completed_at - task.created_at).total_seconds() / 3600
            completion_times.append(time_diff)
    
    avg_completion_time = sum(completion_times) / len(completion_times) if completion_times else 0
    
    # Get list of late students
    late_students = []
    for assignment in assignments:
        if assignment.status == 'late':
            student = User.query.get(assignment.student_id)
            if student:
                late_students.append({
                    'id': student.id,
                    'name': student.name,
                    'email': student.email,
                    'submitted_at': assignment.submitted_at.isoformat() if assignment.submitted_at else None
                })
    
    # Get list of completed students
    completed_students = []
    for assignment in assignments:
        if assignment.status == 'completed':
            student = User.query.get(assignment.student_id)
            if student:
                completed_students.append({
                    'id': student.id,
                    'name': student.name,
                    'email': student.email,
                    'completed_at': assignment.completed_at.isoformat() if assignment.completed_at else None
                })
    
    # Get pending students
    pending_students = []
    for assignment in assignments:
        if assignment.status == 'pending':
            student = User.query.get(assignment.student_id)
            if student:
                pending_students.append({
                    'id': student.id,
                    'name': student.name,
                    'email': student.email
                })
    
    return jsonify({
        'task': {
            'id': task.id,
            'title': task.title,
            'deadline': task.deadline.isoformat() if task.deadline else None
        },
        'statistics': {
            'total_students': total_students,
            'completed': completed,
            'late': late,
            'pending': pending,
            'completion_rate': round(completion_rate, 2),
            'avg_completion_time_hours': round(avg_completion_time, 2)
        },
        'students': {
            'completed': completed_students,
            'late': late_students,
            'pending': pending_students
        }
    }), 200


@analytics_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_teacher_summary():
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Get all tasks created by teacher
    tasks = Task.query.filter_by(created_by=user_id).all()
    
    now = datetime.utcnow()
    
    summary = {
        'total_tasks': len(tasks),
        'active_tasks': 0,
        'expired_tasks': 0,
        'overall_completion_rate': 0,
        'tasks': []
    }
    
    total_assignments = 0
    total_completed = 0
    
    for task in tasks:
        assignments = TaskAssignment.query.filter_by(task_id=task.id).all()
        completed = sum(1 for a in assignments if a.status in ['completed', 'late'])
        
        task_data = {
            'id': task.id,
            'title': task.title,
            'deadline': task.deadline.isoformat() if task.deadline else None,
            'total_students': len(assignments),
            'completed': completed,
            'pending': len(assignments) - completed,
            'is_expired': task.deadline < now if task.deadline else False
        }
        
        summary['tasks'].append(task_data)
        
        if task.deadline and task.deadline < now:
            summary['expired_tasks'] += 1
        else:
            summary['active_tasks'] += 1
        
        total_assignments += len(assignments)
        total_completed += completed
    
    if total_assignments > 0:
        summary['overall_completion_rate'] = round((total_completed / total_assignments) * 100, 2)
    
    return jsonify(summary), 200
