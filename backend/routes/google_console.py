from flask import Blueprint, request, jsonify, session
# Temporarily commented out due to Python 3.13 compatibility issues
# from google.oauth2.credentials import Credentials
# from googleapiclient.discovery import build
# from google_auth_oauthlib.flow import Flow
import os
import time

bp = Blueprint('google_console', __name__, url_prefix='/api/gsc')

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
    Get Google OAuth2 authorization URL
    """
    try:
        flow = Flow.from_client_secrets_file(
            'credentials.json',
            scopes=['https://www.googleapis.com/auth/webmasters.readonly'],
            redirect_uri=os.getenv('GOOGLE_REDIRECT_URI')
        )
        
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true'
        )
        
        session['oauth_state'] = state
        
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
    Handle OAuth2 callback
    """
    try:
        data = request.get_json()
        code = data.get('code')
        
        flow = Flow.from_client_secrets_file(
            'credentials.json',
            scopes=['https://www.googleapis.com/auth/webmasters.readonly'],
            redirect_uri=os.getenv('GOOGLE_REDIRECT_URI'),
            state=session.get('oauth_state')
        )
        
        flow.fetch_token(code=code)
        credentials = flow.credentials
        
        # Store credentials in session
        session['gsc_credentials'] = {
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

@bp.route('/sites', methods=['GET'])
@require_auth
def get_sites():
    """
    Get list of sites from Google Search Console
    """
    try:
        creds_data = session.get('gsc_credentials')
        if not creds_data:
            return jsonify({'error': 'Not authorized. Please authenticate first.'}), 401

        credentials = Credentials(**creds_data)
        service = build('searchconsole', 'v1', credentials=credentials)

        sites_list = service.sites().list().execute()

        return jsonify({
            'success': True,
            'sites': sites_list.get('siteEntry', [])
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/data', methods=['POST'])
@require_auth
def get_search_analytics():
    """
    Get Search Analytics data from Google Search Console
    Fetches ALL pages without 1000-page limit by using pagination
    """
    try:
        data = request.get_json()
        site_url = data.get('site_url')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        dimensions = data.get('dimensions', ['page', 'query'])

        if not site_url or not start_date or not end_date:
            return jsonify({'error': 'site_url, start_date, and end_date are required'}), 400

        creds_data = session.get('gsc_credentials')
        if not creds_data:
            return jsonify({'error': 'Not authorized. Please authenticate first.'}), 401

        credentials = Credentials(**creds_data)
        service = build('searchconsole', 'v1', credentials=credentials)

        all_rows = []
        start_row = 0
        row_limit = 25000  # Max rows per request

        while True:
            request_body = {
                'startDate': start_date,
                'endDate': end_date,
                'dimensions': dimensions,
                'rowLimit': row_limit,
                'startRow': start_row
            }

            try:
                response = service.searchanalytics().query(
                    siteUrl=site_url,
                    body=request_body
                ).execute()

                rows = response.get('rows', [])
                if not rows:
                    break

                all_rows.extend(rows)

                # If we got fewer rows than the limit, we've reached the end
                if len(rows) < row_limit:
                    break

                start_row += row_limit

                # Rate limiting - wait to avoid hitting API limits
                time.sleep(1)

            except Exception as e:
                # If we hit rate limit, wait and retry
                if 'quota' in str(e).lower() or 'rate' in str(e).lower():
                    time.sleep(60)  # Wait 60 seconds
                    continue
                else:
                    raise e

        return jsonify({
            'success': True,
            'total_rows': len(all_rows),
            'rows': all_rows
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

