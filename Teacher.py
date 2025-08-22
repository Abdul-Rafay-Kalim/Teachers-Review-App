from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# File to store reviews
REVIEWS_FILE = 'reviews.json'

def load_reviews():
    if os.path.exists(REVIEWS_FILE):
        with open(REVIEWS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_reviews(reviews):
    with open(REVIEWS_FILE, 'w') as f:
        json.dump(reviews, f, indent=2)

@app.route('/api/reviews', methods=['GET'])
def get_reviews():
    reviews = load_reviews()
    return jsonify(reviews)

@app.route('/api/reviews', methods=['POST'])
def add_review():
    data = request.get_json()
    
    # Basic validation
    required_fields = ['teacher', 'subject', 'attendance', 'initialMarks', 'finalMarks', 'overall', 'comments']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400
    
    # Load existing reviews
    reviews = load_reviews()
    
    # Create new review with ID
    new_review = data
    new_review['id'] = len(reviews) + 1
    reviews.append(new_review)
    
    # Save reviews
    save_reviews(reviews)
    
    return jsonify(new_review), 201

@app.route('/api/reviews/<int:review_id>', methods=['DELETE'])
def delete_review(review_id):
    # In a real application, you would add authentication here
    reviews = load_reviews()
    review_to_delete = None
    
    for review in reviews:
        if review['id'] == review_id:
            review_to_delete = review
            break
    
    if not review_to_delete:
        return jsonify({'error': 'Review not found'}), 404
    
    reviews.remove(review_to_delete)
    save_reviews(reviews)
    
    return jsonify({'message': 'Review deleted successfully'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)