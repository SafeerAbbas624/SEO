from datetime import datetime
from database import db
import json

class SearchHistory(db.Model):
    __tablename__ = 'search_history'
    
    id = db.Column(db.Integer, primary_key=True)
    keyword = db.Column(db.String(255), nullable=False)
    location = db.Column(db.String(255), nullable=False)
    search_type = db.Column(db.String(50), nullable=False)  # 'google' or 'maps'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    google_results = db.relationship('GoogleSearchResult', backref='search', lazy=True, cascade='all, delete-orphan')
    maps_results = db.relationship('GoogleMapsResult', backref='search', lazy=True, cascade='all, delete-orphan')

class GoogleSearchResult(db.Model):
    __tablename__ = 'google_search_results'
    
    id = db.Column(db.Integer, primary_key=True)
    search_id = db.Column(db.Integer, db.ForeignKey('search_history.id'), nullable=False)
    position = db.Column(db.Integer, nullable=False)
    url = db.Column(db.Text, nullable=False)
    title = db.Column(db.Text)
    meta_description = db.Column(db.Text)
    h1_tags = db.Column(db.Text)  # JSON array
    h2_tags = db.Column(db.Text)  # JSON array
    h3_tags = db.Column(db.Text)  # JSON array
    h4_tags = db.Column(db.Text)  # JSON array
    h5_tags = db.Column(db.Text)  # JSON array
    h6_tags = db.Column(db.Text)  # JSON array
    html_content = db.Column(db.Text)
    
    # Keyword density fields
    title_density = db.Column(db.Float, default=0.0)
    meta_density = db.Column(db.Float, default=0.0)
    h1_density = db.Column(db.Float, default=0.0)
    h2_density = db.Column(db.Float, default=0.0)
    h3_density = db.Column(db.Float, default=0.0)
    h4_density = db.Column(db.Float, default=0.0)
    h5_density = db.Column(db.Float, default=0.0)
    h6_density = db.Column(db.Float, default=0.0)
    content_density = db.Column(db.Float, default=0.0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class GoogleMapsResult(db.Model):
    __tablename__ = 'google_maps_results'
    
    id = db.Column(db.Integer, primary_key=True)
    search_id = db.Column(db.Integer, db.ForeignKey('search_history.id'), nullable=False)
    position = db.Column(db.Integer, nullable=False)
    listing_name = db.Column(db.String(500))
    reviews_count = db.Column(db.Integer, default=0)
    average_rating = db.Column(db.Float, default=0.0)
    website_url = db.Column(db.Text)
    description = db.Column(db.Text)
    recent_posts = db.Column(db.Text)  # JSON array of last 10 posts
    
    # Keyword density fields
    name_density = db.Column(db.Float, default=0.0)
    description_density = db.Column(db.Float, default=0.0)
    posts_density = db.Column(db.Float, default=0.0)
    website_density = db.Column(db.Float, default=0.0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class CustomComparison(db.Model):
    __tablename__ = 'custom_comparisons'
    
    id = db.Column(db.Integer, primary_key=True)
    search_id = db.Column(db.Integer, db.ForeignKey('search_history.id'), nullable=False)
    url = db.Column(db.Text, nullable=False)
    comparison_type = db.Column(db.String(50), nullable=False)  # 'google' or 'maps'
    data = db.Column(db.Text)  # JSON data
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

