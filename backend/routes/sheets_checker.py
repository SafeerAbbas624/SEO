from flask import Blueprint, request, jsonify, session
# Temporarily commented out due to Python 3.13 compatibility issues
# import gspread
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import Flow
from seleniumbase import Driver
import os
import time

bp = Blueprint('sheets_checker', __name__, url_prefix='/api/sheets')

def require_auth(f):
    """Decorator to require authentication"""
    def decorated_function(*args, **kwargs):
        if not session.get('authenticated'):
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@bp.route('/auth-url', methods=['GET'])
@require_auth
def get_auth_url():
    """
    Get Google OAuth2 authorization URL for Sheets
    """
    try:
        flow = Flow.from_client_secrets_file(
            'credentials.json',
            scopes=[
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive.readonly'
            ],
            redirect_uri=os.getenv('GOOGLE_REDIRECT_URI')
        )
        
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true'
        )
        
        session['sheets_oauth_state'] = state
        
        return jsonify({
            'success': True,
            'auth_url': authorization_url
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/oauth-callback', methods=['POST'])
@require_auth
def oauth_callback():
    """
    Handle OAuth2 callback for Sheets
    """
    try:
        data = request.get_json()
        code = data.get('code')
        
        flow = Flow.from_client_secrets_file(
            'credentials.json',
            scopes=[
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive.readonly'
            ],
            redirect_uri=os.getenv('GOOGLE_REDIRECT_URI'),
            state=session.get('sheets_oauth_state')
        )
        
        flow.fetch_token(code=code)
        credentials = flow.credentials
        
        # Store credentials in session
        session['sheets_credentials'] = {
            'token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': credentials.scopes
        }
        
        return jsonify({
            'success': True,
            'message': 'Authorization successful'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/list-sheets', methods=['GET'])
@require_auth
def list_sheets():
    """
    List all Google Sheets from user's Drive
    """
    try:
        creds_data = session.get('sheets_credentials')
        if not creds_data:
            return jsonify({'error': 'Not authorized. Please authenticate first.'}), 401
        
        credentials = Credentials(**creds_data)
        gc = gspread.authorize(credentials)
        
        # List all spreadsheets
        spreadsheets = gc.openall()
        
        sheets_list = []
        for sheet in spreadsheets:
            sheets_list.append({
                'id': sheet.id,
                'title': sheet.title,
                'url': sheet.url
            })
        
        return jsonify({
            'success': True,
            'sheets': sheets_list
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/get-headers', methods=['POST'])
@require_auth
def get_headers():
    """
    Get headers from a specific sheet
    """
    try:
        data = request.get_json()
        sheet_id = data.get('sheet_id')
        
        if not sheet_id:
            return jsonify({'error': 'sheet_id is required'}), 400
        
        creds_data = session.get('sheets_credentials')
        if not creds_data:
            return jsonify({'error': 'Not authorized'}), 401
        
        credentials = Credentials(**creds_data)
        gc = gspread.authorize(credentials)
        
        spreadsheet = gc.open_by_key(sheet_id)
        worksheet = spreadsheet.sheet1
        
        headers = worksheet.row_values(1)
        
        return jsonify({
            'success': True,
            'headers': headers
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/check-links', methods=['POST'])
@require_auth
def check_links():
    """
    Check links from input sheet and write errors to output sheet
    """
    try:
        data = request.get_json()
        input_sheet_id = data.get('input_sheet_id')
        output_sheet_id = data.get('output_sheet_id')
        input_column = data.get('input_column')
        output_column = data.get('output_column')

        if not all([input_sheet_id, output_sheet_id, input_column, output_column]):
            return jsonify({'error': 'All fields are required'}), 400

        creds_data = session.get('sheets_credentials')
        if not creds_data:
            return jsonify({'error': 'Not authorized'}), 401

        credentials = Credentials(**creds_data)
        gc = gspread.authorize(credentials)

        # Open input sheet
        input_spreadsheet = gc.open_by_key(input_sheet_id)
        input_worksheet = input_spreadsheet.sheet1

        # Open output sheet
        output_spreadsheet = gc.open_by_key(output_sheet_id)
        output_worksheet = output_spreadsheet.sheet1

        # Get headers
        input_headers = input_worksheet.row_values(1)
        output_headers = output_worksheet.row_values(1)

        # Find column indices
        try:
            input_col_idx = input_headers.index(input_column) + 1
            output_col_idx = output_headers.index(output_column) + 1
        except ValueError:
            return jsonify({'error': 'Column not found in headers'}), 400

        # Get all URLs from input column
        urls = input_worksheet.col_values(input_col_idx)[1:]  # Skip header

        # Initialize driver
        driver = Driver(uc=True, headless=True)

        # Check each URL
        errors = []
        for idx, url in enumerate(urls, start=2):  # Start from row 2
            if not url or not url.startswith('http'):
                errors.append('')
                continue

            try:
                driver.get(url)
                time.sleep(1)

                # Check for HTTP errors
                current_url = driver.current_url
                page_source = driver.page_source.lower()

                error_msg = ''

                # Check for common error patterns
                if '404' in page_source or 'not found' in page_source:
                    error_msg = '404 Not Found'
                elif '403' in page_source or 'forbidden' in page_source:
                    error_msg = '403 Forbidden'
                elif '401' in page_source or 'unauthorized' in page_source:
                    error_msg = '401 Unauthorized'
                elif '500' in page_source or 'internal server error' in page_source:
                    error_msg = '500 Internal Server Error'
                elif '400' in page_source or 'bad request' in page_source:
                    error_msg = '400 Bad Request'

                errors.append(error_msg)

            except Exception as e:
                errors.append(f'Error: {str(e)}')

        driver.quit()

        # Write errors to output sheet
        for idx, error in enumerate(errors, start=2):
            if error:
                output_worksheet.update_cell(idx, output_col_idx, error)

        return jsonify({
            'success': True,
            'message': 'Completed. Check output file.',
            'total_urls': len(urls),
            'errors_found': sum(1 for e in errors if e)
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

