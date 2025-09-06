from firebase_admin import firestore
from flask import abort

from app.modules.google_services.firebase.firebase_auth import initialize_firebase
from typing import Optional, List
from google.cloud.firestore_v1 import CollectionReference, Query, DocumentSnapshot

initialize_firebase()
db = firestore.client()

class FirestoreError(Exception):
    pass

def create_document_auto_id(collection_name: str, data: any):
    try:
        for key, value in data.items():
            if value is None:
                data[key] = None
        doc_ref = db.collection(collection_name).add(data)
        return doc_ref[1].id
    except Exception as e:
        raise FirestoreError(f"Error creating document in {collection_name}: {str(e)}")
    
def create_document_with_id(collection_name: str, document_id: str, data: any):
    try:
        for key, value in data.items():
            if value is None:
                data[key] = None
        doc_ref = db.collection(collection_name).document(document_id).set(data)
        print('Document created with ID:', document_id)
        return document_id
    except Exception as e:
        raise FirestoreError(f"Error creating document with ID {document_id} in {collection_name}: {str(e)}")

def update_document(collection_name: str, document_id: str, data: any):
    print('data', data)
    try:
        document = get_document(collection_name, document_id)
        if document:
            res = db.collection(collection_name).document(document_id).update(data)
            print('res', res)
        else:
            raise FirestoreError(f"Document not found")
        return True
    except Exception as e:
        raise FirestoreError(f"Error updating document in {collection_name}: {str(e)}")

def get_document(collection_name: str, document_id: str):
    try:
        doc_ref = db.collection(collection_name).document(document_id)
        document_data = doc_ref.get().to_dict()
        if not document_data:
            abort(404, description='This doc not found')
        # print (collection_name, document_id, document_data)
        return document_data
    except Exception as e:
        raise FirestoreError(f"Error retrieving document from {collection_name}: {str(e)}")

def get_documents(collection_name: str):
    try:
        collection_ref = db.collection(collection_name)
        all_documents = [doc.to_dict() for doc in collection_ref.stream()]
        return all_documents
    except Exception as e:
        raise FirestoreError(f"Error retrieving documents from {collection_name}: {str(e)}") 

def delete_document(collection_name: str, document_id: str):
    try:
        db.collection(collection_name).document(document_id).delete()
        return {'status': 'success'}
    except Exception as e:
        raise FirestoreError(f"Error deleting document from {collection_name}: {str(e)}")
    
def update_document_relation(relation_collection_name: str, relation_document_id: str, relation_field: str,
                                  updated_item: str, action: str = 'add', is_many_items: bool = True,
                                  additional_updated_data: dict = {}):
    try:
        if is_many_items:
            document_ref = db.collection(relation_collection_name).document(relation_document_id)
            document_snapshot = document_ref.get()
            document_data = document_snapshot.to_dict()

            if relation_field in document_data:
                document_data[relation_field] = [r for r in document_data[relation_field] if r.split('__')[0] != updated_item.split('__')[0]]
            else:
                document_data[relation_field] = []

            if action == 'add':
                document_data[relation_field].append(updated_item)
            elif action == 'remove':
                document_data[relation_field].remove(updated_item)

            relation_items = document_data[relation_field]
        else:
            if action == 'add':
                relation_items = updated_item
            elif action == 'remove':
                relation_items = None

        updated_document = additional_updated_data.copy()
        updated_document[relation_field] = relation_items
        
        print('data', relation_collection_name, relation_document_id, update_document)
        update_document(relation_collection_name, relation_document_id, updated_document)
        
    except Exception as e:
        raise FirestoreError(f"Error updating document relation in {relation_collection_name}: {str(e)}")
    
# def get_documents_by_query(collection_name, filters: Optional[List[dict]] = None):
#     print(collection_name,filters )
#     query = db.collection(collection_name)
#     documents_with_ids = []

#     if filters:
#         for filter_data in filters:
#             field = filter_data['field']
#             operator = filter_data['operator']
#             value = filter_data['value']
#             firestore_operator = map_filter_operator_to_firestore_operator(operator)
#             print('query', query, field, firestore_operator, value)
#             query = query.where(field, firestore_operator, value)
#             print('query', query)
#         query_snapshot = query.stream()
#         print('-------------------------')

#     for doc in query_snapshot:
#         doc_data = doc.to_dict()
#         doc_data['id'] = doc.id
#         print('=====', doc_data)
#         documents_with_ids.append(doc_data)

#     print(documents_with_ids)
#     return documents_with_ids

def get_documents_by_query(collection_name, filters: Optional[List[dict]] = None, order_by: Optional[dict] = None):
    try:
        print(collection_name, filters)
        # print('---------', order_by['field'])
        query = db.collection(collection_name)
        documents_with_ids = []

        if filters:
            for filter_data in filters:
                field = filter_data['field']
                operator = filter_data['operator']
                value = filter_data['value']
                firestore_operator = map_filter_operator_to_firestore_operator(operator)
                print('query', query, field, firestore_operator, value)
                query = query.where(field, firestore_operator, value)
                print('query', query)

        if order_by:
            sort_field = order_by['field']
            print('[[[]]]', sort_field)
            direction = order_by.get('direction', 'ASC').upper()
            print(direction, '======')
            if direction == 'ASC':
                query = query.order_by(sort_field)
            elif direction == 'DESC':
                query = query.order_by(sort_field, direction='DESCENDING')

        query_snapshot = query.stream()

        for doc in query_snapshot:
            doc_data = doc.to_dict()
            doc_data['id'] = doc.id
            documents_with_ids.append(doc_data)

        print(documents_with_ids)
        return documents_with_ids
    except Exception as e:
        raise FirestoreError(f"Error retrieving documents by query from {collection_name}: {str(e)}")
    

def map_filter_operator_to_firestore_operator(operator: str):
    if operator == 'LESS_THAN':
        return '<'
    elif operator == 'LESS_THAN_OR_EQUAL':
        return '<='
    elif operator == 'EQUAL':
        return '=='
    elif operator == 'NOT_EQUAL':
        return '!='
    elif operator == 'GREATER_THAN_OR_EQUAL':
        return '>='
    elif operator == 'GREATER_THAN':
        return '>'
    elif operator == 'IN':
        return 'in'
    elif operator == 'NOT_IN':
        return 'not-in'
    elif operator == 'ARRAY_CONTAINS':
        return 'array_contains'
    elif operator == 'ARRAY_CONTAINS_ANY':
        return 'array_contains_any'
    else:
        return '=='