import os
from flask import Blueprint, request, jsonify
import requests

sheet_bp = Blueprint('sheet', __name__)

# url = "http://localhost:8080/google-sheet/append-rows"
clients_data_authorization = os.getenv('CLIENTS_DATA_AUTHORIZATION')

track_shots_url = os.getenv('TRACK_SHOTS_URL')
append_rows_url = f"{track_shots_url}/google-sheet/append-rows"
track_shots_authorization = os.getenv('TRACK_SHOTS_AUTHORIZATION')

def append_to_row(spreadsheet_id: str, sheet_name: str, values):
   
    headers = {'Authorization': track_shots_authorization}

    data = {
        'spreadsheet_id': spreadsheet_id,
        'sheet_name': sheet_name,
        'values': values
    }

    try:
        # print(')))))))))))))))))))))))))))))))))))))))))))))))))))))', spreadsheet_id)
        # print('----------------------------------------', data)
        response = requests.post(append_rows_url, json=data, headers=headers)

        # print('++++++++++++++++++++++++++++++++++++++', response.json())
        # response.raise_for_status()

        return response.json()

        print("Response Status Code:", response.status_code)
        print("Response JSON:", response.json())
    except requests.exceptions.RequestException as e:
        print(f"Error occurred: {e}")