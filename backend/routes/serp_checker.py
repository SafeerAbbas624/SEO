from flask import Blueprint, request, jsonify, session
from models import SearchHistory, GoogleSearchResult, GoogleMapsResult
from database import db
from utils.url_generator import generate_google_search_urls, generate_google_maps_urls
from utils.scraper import SERPScraper
from utils.keyword_density import calculate_keyword_density
import json

bp = Blueprint('serp_checker', __name__, url_prefix='/api/serp')

def require_auth(f):
    """Decorator to require authentication"""
    def decorated_function(*args, **kwargs):
        if not session.get('authenticated'):
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@bp.route('/generate-urls', methods=['POST'])
@require_auth
def generate_urls():
    """
    Generate Google Search and Maps URLs
    """
    try:
        data = request.get_json()
        keyword = data.get('keyword', '').strip()
        location = data.get('location', '').strip()
        
        if not keyword or not location:
            return jsonify({'error': 'Keyword and location are required'}), 400
        
        # Generate URLs
        google_urls = generate_google_search_urls(keyword, location)
        maps_urls = generate_google_maps_urls(keyword, location)
        
        return jsonify({
            'success': True,
            'keyword': keyword,
            'location': location,
            'google_urls': google_urls,
            'maps_urls': maps_urls
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/scrape-google', methods=['POST'])
@require_auth
def scrape_google():
    """
    Scrape Google search results
    """
    try:
        data = request.get_json()
        url = data.get('url', '')
        keyword = data.get('keyword', '')
        location = data.get('location', '')
        
        if not url or not keyword:
            return jsonify({'error': 'URL and keyword are required'}), 400
        
        # Create search history entry
        search = SearchHistory(
            keyword=keyword,
            location=location,
            search_type='google'
        )
        db.session.add(search)
        db.session.commit()
        
        # Scrape results
        scraper = SERPScraper()
        results = scraper.scrape_google_search_results(url, keyword)
        
        # Scrape each result URL
        detailed_results = []
        for result in results:
            content = scraper.scrape_website_content(result['url'], keyword)
            if content:
                # Save to database
                google_result = GoogleSearchResult(
                    search_id=search.id,
                    position=result['position'],
                    url=result['url'],
                    title=content.get('title', ''),
                    meta_description=content.get('meta_description', ''),
                    h1_tags=json.dumps(content.get('headings', {}).get('h1', [])),
                    h2_tags=json.dumps(content.get('headings', {}).get('h2', [])),
                    h3_tags=json.dumps(content.get('headings', {}).get('h3', [])),
                    h4_tags=json.dumps(content.get('headings', {}).get('h4', [])),
                    h5_tags=json.dumps(content.get('headings', {}).get('h5', [])),
                    h6_tags=json.dumps(content.get('headings', {}).get('h6', [])),
                    title_density=content.get('title_density', 0.0),
                    meta_density=content.get('meta_density', 0.0),
                    h1_density=content.get('h1_density', 0.0),
                    h2_density=content.get('h2_density', 0.0),
                    h3_density=content.get('h3_density', 0.0),
                    h4_density=content.get('h4_density', 0.0),
                    h5_density=content.get('h5_density', 0.0),
                    h6_density=content.get('h6_density', 0.0),
                    content_density=content.get('content_density', 0.0)
                )
                db.session.add(google_result)
                detailed_results.append(content)
        
        db.session.commit()
        scraper.close_driver()
        
        return jsonify({
            'success': True,
            'search_id': search.id,
            'results': detailed_results
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/scrape-maps', methods=['POST'])
@require_auth
def scrape_maps():
    """
    Scrape Google Maps results
    """
    try:
        data = request.get_json()
        url = data.get('url', '')
        keyword = data.get('keyword', '')
        location = data.get('location', '')

        if not url or not keyword:
            return jsonify({'error': 'URL and keyword are required'}), 400

        # Create search history entry
        search = SearchHistory(
            keyword=keyword,
            location=location,
            search_type='maps'
        )
        db.session.add(search)
        db.session.commit()

        # Scrape results
        scraper = SERPScraper()
        results = scraper.scrape_google_maps_results(url, keyword)

        # Save to database
        for result in results:
            maps_result = GoogleMapsResult(
                search_id=search.id,
                position=result['position'],
                listing_name=result['name'],
                reviews_count=result['reviews'],
                average_rating=result['rating'],
                website_url=result.get('website', ''),
                description=result.get('description', ''),
                name_density=calculate_keyword_density(result['name'], keyword)
            )
            db.session.add(maps_result)

        db.session.commit()
        scraper.close_driver()

        return jsonify({
            'success': True,
            'search_id': search.id,
            'results': results
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/history', methods=['GET'])
@require_auth
def get_history():
    """
    Get search history
    """
    try:
        searches = SearchHistory.query.order_by(SearchHistory.created_at.desc()).all()

        history = []
        for search in searches:
            history.append({
                'id': search.id,
                'keyword': search.keyword,
                'location': search.location,
                'search_type': search.search_type,
                'created_at': search.created_at.isoformat(),
                'results_count': len(search.google_results) if search.search_type == 'google' else len(search.maps_results)
            })

        return jsonify({
            'success': True,
            'history': history
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/history/<int:search_id>', methods=['GET'])
@require_auth
def get_search_details(search_id):
    """
    Get detailed results for a specific search
    """
    try:
        search = SearchHistory.query.get_or_404(search_id)

        results = []
        if search.search_type == 'google':
            for result in search.google_results:
                results.append({
                    'position': result.position,
                    'url': result.url,
                    'title': result.title,
                    'meta_description': result.meta_description,
                    'h1_tags': json.loads(result.h1_tags) if result.h1_tags else [],
                    'h2_tags': json.loads(result.h2_tags) if result.h2_tags else [],
                    'h3_tags': json.loads(result.h3_tags) if result.h3_tags else [],
                    'densities': {
                        'title': result.title_density,
                        'meta': result.meta_density,
                        'h1': result.h1_density,
                        'h2': result.h2_density,
                        'h3': result.h3_density,
                        'content': result.content_density
                    }
                })
        else:
            for result in search.maps_results:
                results.append({
                    'position': result.position,
                    'name': result.listing_name,
                    'rating': result.average_rating,
                    'reviews': result.reviews_count,
                    'website': result.website_url,
                    'description': result.description,
                    'densities': {
                        'name': result.name_density,
                        'description': result.description_density
                    }
                })

        return jsonify({
            'success': True,
            'search': {
                'id': search.id,
                'keyword': search.keyword,
                'location': search.location,
                'search_type': search.search_type,
                'created_at': search.created_at.isoformat()
            },
            'results': results
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/scrape-custom', methods=['POST'])
@require_auth
def scrape_custom():
    """
    Scrape a custom URL for comparison
    """
    try:
        data = request.get_json()
        url = data.get('url', '')
        keyword = data.get('keyword', '')

        if not url or not keyword:
            return jsonify({'error': 'URL and keyword are required'}), 400

        # Scrape the custom URL
        scraper = SERPScraper()
        content = scraper.scrape_custom_url(url, keyword)
        scraper.close_driver()

        if not content:
            return jsonify({'error': 'Failed to scrape URL'}), 500

        return jsonify({
            'success': True,
            'result': content
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

