import re
from bs4 import BeautifulSoup

def calculate_keyword_density(text, keyword):
    """
    Calculate keyword density percentage in given text
    Formula: (Number of times keyword appears / Total words) * 100
    """
    if not text or not keyword:
        return 0.0
    
    # Convert to lowercase for case-insensitive matching
    text_lower = text.lower()
    keyword_lower = keyword.lower()
    
    # Count keyword occurrences
    keyword_count = text_lower.count(keyword_lower)
    
    # Count total words
    words = re.findall(r'\b\w+\b', text_lower)
    total_words = len(words)
    
    if total_words == 0:
        return 0.0
    
    # Calculate density
    density = (keyword_count / total_words) * 100
    return round(density, 2)

def extract_headings_from_html(html_content):
    """
    Extract all heading tags (H1-H6) from HTML content
    Returns a dictionary with heading levels as keys and lists of text as values
    """
    if not html_content:
        return {f'h{i}': [] for i in range(1, 7)}
    
    soup = BeautifulSoup(html_content, 'lxml')
    headings = {}
    
    for i in range(1, 7):
        tag_name = f'h{i}'
        tags = soup.find_all(tag_name)
        headings[tag_name] = [tag.get_text(strip=True) for tag in tags]
    
    return headings

def extract_text_from_html(html_content):
    """
    Extract clean text from HTML content
    """
    if not html_content:
        return ""
    
    soup = BeautifulSoup(html_content, 'lxml')
    
    # Remove script and style elements
    for script in soup(["script", "style"]):
        script.decompose()
    
    # Get text
    text = soup.get_text()
    
    # Clean up whitespace
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = ' '.join(chunk for chunk in chunks if chunk)
    
    return text

def calculate_all_densities(html_content, keyword):
    """
    Calculate keyword density for all relevant fields
    Returns a dictionary with density values
    """
    soup = BeautifulSoup(html_content, 'lxml')
    
    # Extract title
    title_tag = soup.find('title')
    title = title_tag.get_text(strip=True) if title_tag else ""
    
    # Extract meta description
    meta_desc_tag = soup.find('meta', attrs={'name': 'description'})
    meta_description = meta_desc_tag.get('content', '') if meta_desc_tag else ""
    
    # Extract headings
    headings = extract_headings_from_html(html_content)
    
    # Extract all text
    all_text = extract_text_from_html(html_content)
    
    # Calculate densities
    densities = {
        'title_density': calculate_keyword_density(title, keyword),
        'meta_density': calculate_keyword_density(meta_description, keyword),
        'h1_density': calculate_keyword_density(' '.join(headings['h1']), keyword),
        'h2_density': calculate_keyword_density(' '.join(headings['h2']), keyword),
        'h3_density': calculate_keyword_density(' '.join(headings['h3']), keyword),
        'h4_density': calculate_keyword_density(' '.join(headings['h4']), keyword),
        'h5_density': calculate_keyword_density(' '.join(headings['h5']), keyword),
        'h6_density': calculate_keyword_density(' '.join(headings['h6']), keyword),
        'content_density': calculate_keyword_density(all_text, keyword),
        'title': title,
        'meta_description': meta_description,
        'headings': headings,
        'text_content': all_text[:1000]  # First 1000 chars for preview
    }
    
    return densities

