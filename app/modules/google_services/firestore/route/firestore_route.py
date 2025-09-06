from flask import Blueprint, request, jsonify
from app.modules.openai.assistant.service import assistant_service
from openai import OpenAI

from app.modules.openai.assistant.schema.assistant_schema import Assistant
from app.modules.google_services.firestore.service import firestore_service

client = OpenAI()
firestore_route = Blueprint('firestore_route', __name__, template_folder='templates')

@firestore_route.route('', methods=['POST'])
def create_document_auto_id():
    collection_name = request.json.get('collection_name')
    data = request.json.get('data')

    collection = firestore_service.create_document_auto_id(collection_name, data)
    if collection:
        return jsonify({'Message': 'Collection created successfully', 'ID': collection})
    return jsonify({'Error': 'Error in creating collection'})

@firestore_route.route('/update', methods=['POST'])
def update_document():
    collection_name = request.json.get('collection_name')
    document_id = request.json.get('document_id')
    data = request.json.get('data')

    collection = firestore_service.update_document(collection_name, document_id, data)
    if collection:
        return jsonify({'Message': 'Collection updated successfully'})
    return jsonify({'Error': 'Error in updating collection'})

@firestore_route.route('', methods=['GET'])
def get_document():
    collection_name = request.json.get('collection_name')
    document_id = request.json.get('document_id')
    
    document_data = firestore_service.get_document(collection_name, document_id)
    if document_data:
        return jsonify({'Document': document_data})
    return jsonify({'Error': 'Document not found'})

@firestore_route.route('/documents', methods=['GET'])
def get_all_documents():
    collection_name = request.json.get('collection_name')

    documents = firestore_service.get_documents(collection_name)
    return jsonify({'Documents': documents})

@firestore_route.route('', methods=['DELETE'])
def delete_document():
    collection_name = request.json.get('collection_name')
    document_id = request.json.get('document_id')

    result = firestore_service.delete_document(collection_name, document_id)
    if result['status'] == 'success':
        return jsonify({'Message': 'Document deleted successfully'})
    return jsonify({'Error': f"Error in deleting document: {result['error_message']}"})

@firestore_route.route('/update_relation', methods=['POST'])
def update_document_relation():
    relation_collection_name = request.json.get('relation_collection_name')
    relation_document_id = request.json.get('relation_document_id')
    relation_field = request.json.get('relation_field')
    updated_item = request.json.get('updated_item')

    result = firestore_service.update_document_relation(relation_collection_name, relation_document_id, relation_field, updated_item)
    
    if result:
        return jsonify({'Message': 'Relation collection updated successfully'})
    return jsonify({'Error': 'Error in Relation collection update'})

@firestore_route.route('/query', methods=['POST'])
def get_documents_by_query():
    collection_name = request.json.get('collection_name')
    filters = request.json.get('filters', [])
    order_by = request.json.get('order_by', [])

    print(collection_name, filters)
    documents = firestore_service.get_documents_by_query(collection_name, filters, order_by)

    return jsonify({'Documents': documents})


# @firestore_route.route('/query_sort', methods=['POST'])
# def get_documents_from_firestore():
#     collection_name = request.json.get('collection_name')
#     filters = request.json.get('filters', [])
#     sort_field = request.json.get('sort_field')
#     sort_order = request.json.get('sort_order')
#     page_size = request.json.get('page_size')
#     page_token = request.json.get('page_token')

#     print('----------------', collection_name, filters, sort_field, sort_order, page_size, page_token)
#     documents = firestore_service.get_documents_from_firestore(collection_name, filters, sort_field=sort_field, sort_order=sort_order, page_size=page_size, page_token=page_token)

#     return jsonify({'Documents': documents})