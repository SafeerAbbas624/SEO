import urllib.parse
import base64

def encode_location_for_uule(location):
    """
    Encode location string to UULE format for Google search

    Based on: https://moz.com/blog/geolocation-the-ultimate-tip-to-emulate-local-search

    UULE format: w+CAIQICI + <secret_key> + <base64_encoded_canonical_name>

    The secret key is a single character determined by the length of the canonical name.
    Mapping discovered through reverse engineering:
    - Length determines which character to use as the secret key
    """
    # Canonical name is the location string
    canonical_name = location

    # Length-to-key mapping (from Moz article)
    # This is a character encoding based on the length of the string
    length_to_key = {
        1: 'B', 2: 'C', 3: 'D', 4: 'E', 5: 'F', 6: 'G', 7: 'H', 8: 'I',
        9: 'J', 10: 'K', 11: 'L', 12: 'M', 13: 'N', 14: 'O', 15: 'P', 16: 'Q',
        17: 'R', 18: 'S', 19: 'T', 20: 'U', 21: 'V', 22: 'W', 23: 'X', 24: 'Y',
        25: 'Z', 26: 'a', 27: 'b', 28: 'c', 29: 'd', 30: 'e', 31: 'f', 32: 'g',
        33: 'h', 34: 'i', 35: 'j', 36: 'k', 37: 'l', 38: 'm', 39: 'n', 40: 'o',
        41: 'p', 42: 'q', 43: 'r', 44: 's', 45: 't', 46: 'u', 47: 'v', 48: 'w',
        49: 'x', 50: 'y', 51: 'z', 52: '0', 53: '1', 54: '2', 55: '3', 56: '4',
        57: '5', 58: '6', 59: '7', 60: '8', 61: '9', 62: '-', 63: '_'
    }

    # Get the length of the canonical name
    name_length = len(canonical_name)

    # Get the secret key based on length
    # If length > 63, use modulo to wrap around
    secret_key = length_to_key.get(name_length, length_to_key[name_length % 64])

    # Base64 encode the canonical name
    location_b64 = base64.b64encode(canonical_name.encode('utf-8')).decode('utf-8')

    # Construct the UULE parameter
    uule = f"w+CAIQICI{secret_key}{location_b64}"

    return uule

def generate_google_search_urls(keyword, location):
    """
    Generate 10 Google Search URLs with pagination
    Start values: 0, 10, 20, 30, 40, 50, 60, 70, 80, 90
    """
    urls = []
    encoded_keyword = urllib.parse.quote(keyword)
    uule = encode_location_for_uule(location)
    
    base_url = f"https://www.google.com/search?q={encoded_keyword}&gl=us&hl=en&gws_rd=cr&pws=0&uule={uule}"
    
    # First page (no start parameter)
    urls.append({
        'page': 1,
        'url': base_url,
        'start': 0
    })
    
    # Pages 2-10
    for i in range(1, 10):
        start = i * 10
        urls.append({
            'page': i + 1,
            'url': f"{base_url}&start={start}",
            'start': start
        })
    
    return urls

def generate_google_maps_urls(keyword, location):
    """
    Generate 10 Google Maps Search URLs with pagination
    Start values: 0, 20, 40, 60, 80, 100, 120, 140, 160, 180
    """
    urls = []
    encoded_keyword = urllib.parse.quote(keyword)
    uule = encode_location_for_uule(location)
    
    base_url = f"https://www.google.com/search?q={encoded_keyword}&gl=us&hl=en&gws_rd=cr&pws=0&uule={uule}&udm=1"
    
    # First page (no start parameter)
    urls.append({
        'page': 1,
        'url': base_url,
        'start': 0
    })
    
    # Pages 2-10
    for i in range(1, 10):
        start = i * 20
        urls.append({
            'page': i + 1,
            'url': f"{base_url}&start={start}",
            'start': start
        })
    
    return urls

