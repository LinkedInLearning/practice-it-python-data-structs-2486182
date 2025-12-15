import os
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Data storage file
DATA_FILE = 'checklists.json'

def load_checklists():
    """Load checklists from JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return []

def save_checklists(checklists):
    """Save checklists to JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump(checklists, f, indent=2)

def generate_checklist_with_ai(review_text):
    """Use Anthropic Claude to generate checklist from review text"""
    api_key = os.environ.get('ANTHROPIC_API_KEY')

    if not api_key:
        # Fallback: simple keyword extraction if no API key
        return generate_simple_checklist(review_text)

    try:
        client = Anthropic(api_key=api_key)

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": f"""You are a code review assistant. A reviewer has provided the following feedback about code implementation in an agile project:

{review_text}

Please analyze this feedback and create a concise, actionable checklist for the developer. Format your response as a JSON array of checklist items, where each item has:
- "item": brief description of what to check/fix
- "priority": one of "high", "medium", or "low"
- "category": one of "security", "performance", "code_quality", "testing", "documentation", or "functionality"

Return ONLY the JSON array, no additional text.

Example format:
[
  {{"item": "Add input validation for user data", "priority": "high", "category": "security"}},
  {{"item": "Optimize database queries in user service", "priority": "medium", "category": "performance"}}
]"""
            }]
        )

        # Extract the JSON from the response
        response_text = message.content[0].text.strip()
        checklist_items = json.loads(response_text)
        return checklist_items

    except Exception as e:
        print(f"AI generation error: {e}")
        return generate_simple_checklist(review_text)

def generate_simple_checklist(review_text):
    """Fallback: Generate simple checklist without AI"""
    lines = [line.strip() for line in review_text.split('\n') if line.strip()]
    return [
        {
            "item": line[:100],
            "priority": "medium",
            "category": "code_quality"
        }
        for line in lines[:10]  # Limit to 10 items
    ]

@app.route('/')
def index():
    """Home page with navigation"""
    return render_template('index.html')

@app.route('/reviewer')
def reviewer():
    """Reviewer page to enter review perspectives"""
    return render_template('reviewer.html')

@app.route('/developer')
def developer():
    """Developer page to view checklists"""
    checklists = load_checklists()
    return render_template('developer.html', checklists=checklists)

@app.route('/api/create-checklist', methods=['POST'])
def create_checklist():
    """API endpoint to create a new checklist"""
    data = request.get_json()
    review_text = data.get('review_text', '')
    reviewer_name = data.get('reviewer_name', 'Anonymous')
    project_name = data.get('project_name', 'Unnamed Project')

    if not review_text:
        return jsonify({'error': 'Review text is required'}), 400

    # Generate checklist using AI
    checklist_items = generate_checklist_with_ai(review_text)

    # Create checklist object
    checklist = {
        'id': datetime.now().strftime('%Y%m%d%H%M%S'),
        'project_name': project_name,
        'reviewer_name': reviewer_name,
        'review_text': review_text,
        'items': checklist_items,
        'created_at': datetime.now().isoformat(),
        'completed_items': []
    }

    # Save to storage
    checklists = load_checklists()
    checklists.append(checklist)
    save_checklists(checklists)

    return jsonify({'success': True, 'checklist_id': checklist['id']})

@app.route('/api/toggle-item', methods=['POST'])
def toggle_item():
    """API endpoint to toggle checklist item completion"""
    data = request.get_json()
    checklist_id = data.get('checklist_id')
    item_index = data.get('item_index')

    checklists = load_checklists()

    for checklist in checklists:
        if checklist['id'] == checklist_id:
            if item_index in checklist['completed_items']:
                checklist['completed_items'].remove(item_index)
            else:
                checklist['completed_items'].append(item_index)
            save_checklists(checklists)
            return jsonify({'success': True})

    return jsonify({'error': 'Checklist not found'}), 404

@app.route('/api/delete-checklist/<checklist_id>', methods=['DELETE'])
def delete_checklist(checklist_id):
    """API endpoint to delete a checklist"""
    checklists = load_checklists()
    checklists = [c for c in checklists if c['id'] != checklist_id]
    save_checklists(checklists)
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
