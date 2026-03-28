from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models import db, Task, TaskAssignment, User
from datetime import datetime
from dateutil import parser

tasks_bp = Blueprint('tasks', __name__)


@tasks_bp.route('/create', methods=['POST'])
@jwt_required()
def create_task():
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized. Only teachers can create tasks'}), 403
    
    data = request.json
    
    # Validate input
    if not data.get('title') or not data.get('deadline'):
        return jsonify({'error': 'Title and deadline are required'}), 400
    
    try:
        # Parse deadline
        deadline = parser.parse(data['deadline'])
        
        # Create task
        new_task = Task(
            title=data['title'],
            description=data.get('description', ''),
            deadline=deadline,
            created_by=user_id
        )
        
        db.session.add(new_task)
        db.session.commit()
        
        # Assign students if provided
        if data.get('assigned_students'):
            for student_id in data['assigned_students']:
                assignment = TaskAssignment(
                    task_id=new_task.id,
                    student_id=student_id,
                    status='pending'
                )
                db.session.add(assignment)
            
            db.session.commit()
        
        return jsonify({
            'message': 'Task created successfully',
            'task': new_task.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/assign', methods=['POST'])
@jwt_required()
def assign_task():
    claims = get_jwt()
    
    if claims['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.json
    task_id = data.get('task_id')
    student_ids = data.get('student_ids')
    
    if not task_id or not student_ids:
        return jsonify({'error': 'Task ID and student IDs are required'}), 400
    
    try:
        # Check if task exists
        task = Task.query.get(task_id)
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        # Assign students
        for student_id in student_ids:
            # Check if already assigned
            existing = TaskAssignment.query.filter_by(
                task_id=task_id, 
                student_id=student_id
            ).first()
            
            if not existing:
                assignment = TaskAssignment(
                    task_id=task_id,
                    student_id=student_id,
                    status='pending'
                )
                db.session.add(assignment)
        
        db.session.commit()
        
        return jsonify({'message': 'Students assigned successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/list', methods=['GET'])
@jwt_required()
def list_tasks():
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims['role'] == 'teacher':
        # Teacher sees all tasks they created
        tasks = Task.query.filter_by(created_by=user_id).all()
    else:
        # Student sees tasks assigned to them
        assignments = TaskAssignment.query.filter_by(student_id=user_id).all()
        task_ids = [a.task_id for a in assignments]
        tasks = Task.query.filter(Task.id.in_(task_ids)).all()
    
    return jsonify({'tasks': [task.to_dict() for task in tasks]}), 200


@tasks_bp.route('/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    # Check authorization
    if claims['role'] == 'student':
        assignment = TaskAssignment.query.filter_by(
            task_id=task_id,
            student_id=user_id
        ).first()
        if not assignment:
            return jsonify({'error': 'Unauthorized'}), 403
    
    return jsonify({'task': task.to_dict()}), 200


@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    if task.created_by != user_id:
        return jsonify({'error': 'Unauthorized. You can only edit your own tasks'}), 403
    
    data = request.json
    
    try:
        if data.get('title'):
            task.title = data['title']
        if data.get('description') is not None:
            task.description = data['description']
        if data.get('deadline'):
            task.deadline = parser.parse(data['deadline'])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Task updated successfully',
            'task': task.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    if task.created_by != user_id:
        return jsonify({'error': 'Unauthorized. You can only delete your own tasks'}), 403
    
    try:
        db.session.delete(task)
        db.session.commit()
        
        return jsonify({'message': 'Task deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/<int:task_id>/complete', methods=['POST'])
@jwt_required()
def complete_task(task_id):
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims['role'] != 'student':
        return jsonify({'error': 'Only students can mark tasks as completed'}), 403
    
    # Find assignment
    assignment = TaskAssignment.query.filter_by(
        task_id=task_id,
        student_id=user_id
    ).first()
    
    if not assignment:
        return jsonify({'error': 'Task not assigned to you'}), 404
    
    if assignment.status == 'completed':
        return jsonify({'message': 'Task already completed'}), 200
    
    try:
        task = Task.query.get(task_id)
        now = datetime.utcnow()
        
        # Determine if late
        if now > task.deadline:
            assignment.status = 'late'
        else:
            assignment.status = 'completed'
        
        assignment.completed_at = now
        assignment.submitted_at = now
        
        db.session.commit()
        
        # Emit socket event for real-time update
        from app import socketio
        socketio.emit('task_completed', {
            'task_id': task_id,
            'student_id': user_id,
            'student_name': claims.get('name', 'Unknown'),
            'status': assignment.status,
            'submitted_at': now.isoformat()
        }, room=f'teacher_{task.created_by}')
        
        return jsonify({
            'message': 'Task marked as completed',
            'assignment': assignment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@tasks_bp.route('/my-assignments', methods=['GET'])
@jwt_required()
def get_my_assignments():
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims['role'] != 'student':
        return jsonify({'error': 'Unauthorized'}), 403
    
    assignments = TaskAssignment.query.filter_by(student_id=user_id).all()
    
    result = []
    for assignment in assignments:
        task = Task.query.get(assignment.task_id)
        if task:
            task_data = task.to_dict()
            task_data['assignment_status'] = assignment.status
            task_data['assignment_completed_at'] = assignment.completed_at.isoformat() if assignment.completed_at else None
            result.append(task_data)
    
    return jsonify({'assignments': result}), 200
