from flask import Blueprint, request, jsonify
from app import db
from models.workflow import Workflow, WorkflowNode, WorkflowConnection
import uuid
import json

workflow_bp = Blueprint('workflow', __name__)

@workflow_bp.route('/', methods=['GET'])
def get_workflows():
    """Get all workflows (metadata only)"""
    workflows = Workflow.query.all()
    return jsonify([workflow.to_meta_dict() for workflow in workflows])

@workflow_bp.route('/<workflow_id>', methods=['GET'])
def get_workflow(workflow_id):
    """Get workflow details with nodes and connections"""
    workflow = Workflow.query.get(workflow_id)
    if not workflow:
        return jsonify({'error': 'Workflow not found'}), 404
    return jsonify(workflow.to_dict())

@workflow_bp.route('/', methods=['POST'])
def create_workflow():
    """Create a new workflow"""
    data = request.get_json()
    
    workflow = Workflow(
        id=f'wf-{uuid.uuid4().hex[:8]}',
        name=data.get('name', 'New Workflow'),
        description=data.get('description', ''),
        status='draft'
    )
    
    db.session.add(workflow)
    db.session.commit()
    
    return jsonify(workflow.to_meta_dict()), 201

@workflow_bp.route('/<workflow_id>', methods=['PUT'])
def update_workflow(workflow_id):
    """Update workflow metadata"""
    workflow = Workflow.query.get(workflow_id)
    if not workflow:
        return jsonify({'error': 'Workflow not found'}), 404
    
    data = request.get_json()
    workflow.name = data.get('name', workflow.name)
    workflow.description = data.get('description', workflow.description)
    workflow.status = data.get('status', workflow.status)
    
    db.session.commit()
    return jsonify(workflow.to_meta_dict())

@workflow_bp.route('/<workflow_id>', methods=['DELETE'])
def delete_workflow(workflow_id):
    """Delete a workflow"""
    workflow = Workflow.query.get(workflow_id)
    if not workflow:
        return jsonify({'error': 'Workflow not found'}), 404
    
    db.session.delete(workflow)
    db.session.commit()
    return jsonify({'message': 'Workflow deleted'})

@workflow_bp.route('/<workflow_id>/nodes', methods=['POST'])
def add_node(workflow_id):
    """Add a node to workflow"""
    workflow = Workflow.query.get(workflow_id)
    if not workflow:
        return jsonify({'error': 'Workflow not found'}), 404
    
    data = request.get_json()
    node = WorkflowNode(
        id=f'node-{uuid.uuid4().hex[:8]}',
        workflow_id=workflow_id,
        node_type=data['type'],
        label=data.get('label', data['type']),
        x=data.get('x', 0),
        y=data.get('y', 0),
        config=json.dumps(data.get('config', {}))
    )
    
    db.session.add(node)
    db.session.commit()
    return jsonify(node.to_dict()), 201

@workflow_bp.route('/<workflow_id>/nodes/<node_id>', methods=['PUT'])
def update_node(workflow_id, node_id):
    """Update node position and config"""
    node = WorkflowNode.query.filter_by(id=node_id, workflow_id=workflow_id).first()
    if not node:
        return jsonify({'error': 'Node not found'}), 404
    
    data = request.get_json()
    if 'x' in data:
        node.x = data['x']
    if 'y' in data:
        node.y = data['y']
    if 'config' in data:
        node.config = json.dumps(data['config'])
    if 'label' in data:
        node.label = data['label']
    
    db.session.commit()
    return jsonify(node.to_dict())

@workflow_bp.route('/<workflow_id>/nodes/<node_id>', methods=['DELETE'])
def delete_node(workflow_id, node_id):
    """Delete a node from workflow"""
    node = WorkflowNode.query.filter_by(id=node_id, workflow_id=workflow_id).first()
    if not node:
        return jsonify({'error': 'Node not found'}), 404
    
    # Delete connections related to this node
    WorkflowConnection.query.filter(
        (WorkflowConnection.source_id == node_id) | 
        (WorkflowConnection.target_id == node_id)
    ).delete()
    
    db.session.delete(node)
    db.session.commit()
    return jsonify({'message': 'Node deleted'})

@workflow_bp.route('/<workflow_id>/connections', methods=['POST'])
def add_connection(workflow_id):
    """Add a connection between nodes"""
    workflow = Workflow.query.get(workflow_id)
    if not workflow:
        return jsonify({'error': 'Workflow not found'}), 404
    
    data = request.get_json()
    connection = WorkflowConnection(
        id=f'conn-{uuid.uuid4().hex[:8]}',
        workflow_id=workflow_id,
        source_id=data['sourceId'],
        target_id=data['targetId']
    )
    
    db.session.add(connection)
    db.session.commit()
    return jsonify(connection.to_dict()), 201

@workflow_bp.route('/<workflow_id>/connections/<connection_id>', methods=['DELETE'])
def delete_connection(workflow_id, connection_id):
    """Delete a connection"""
    connection = WorkflowConnection.query.filter_by(
        id=connection_id, workflow_id=workflow_id
    ).first()
    
    if not connection:
        return jsonify({'error': 'Connection not found'}), 404
    
    db.session.delete(connection)
    db.session.commit()
    return jsonify({'message': 'Connection deleted'})

@workflow_bp.route('/<workflow_id>/execute', methods=['POST'])
def execute_workflow(workflow_id):
    """Execute workflow (placeholder for actual execution logic)"""
    workflow = Workflow.query.get(workflow_id)
    if not workflow:
        return jsonify({'error': 'Workflow not found'}), 404
    
    # TODO: Implement actual workflow execution logic
    # This would involve processing nodes in order based on connections
    
    return jsonify({
        'message': 'Workflow execution started',
        'workflowId': workflow_id,
        'status': 'running'
    })
