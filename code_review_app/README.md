# Code Review Checklist Application

A web-based tool for agile teams to streamline code reviews. Reviewers can enter detailed feedback in natural language, and AI automatically generates structured, actionable checklists for developers.

## Features

### For Reviewers
- Enter code review feedback in natural, long-form text
- AI-powered analysis extracts key action items
- Automatic categorization (security, performance, code quality, testing, documentation, functionality)
- Priority assignment (high, medium, low)

### For Developers
- View all code review checklists in one place
- Track progress with interactive checkboxes
- See original reviewer comments
- Filter by priority and category
- Progress tracking for each checklist

## Technology Stack

- **Backend**: Flask (Python web framework)
- **AI**: Anthropic Claude API
- **Storage**: JSON file-based (easily replaceable with database)
- **Frontend**: HTML, CSS, JavaScript (no framework dependencies)

## Installation

### Prerequisites
- Python 3.10 or higher
- Anthropic API key (get one at https://console.anthropic.com/)

### Setup Steps

1. Navigate to the application directory:
```bash
cd code_review_app
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:
```
ANTHROPIC_API_KEY=your_actual_api_key_here
SECRET_KEY=your-random-secret-key-here
```

5. Run the application:
```bash
python app.py
```

6. Open your browser and navigate to:
```
http://localhost:5000
```

## Usage Guide

### Creating a Checklist (Reviewer)

1. Go to the **Reviewer** page
2. Enter the project name
3. Enter your name as the reviewer
4. Write detailed review feedback in natural language, for example:

```
The authentication module implementation needs attention:

- Password validation is too weak, needs special character requirements
- SQL queries are not parameterized, potential SQL injection risk
- Missing unit tests for the login flow
- Error messages expose too much system information
- Performance issue with N+1 queries in user profile loading
- API documentation is outdated
```

5. Click "Generate Checklist"
6. AI will process your feedback and create a structured checklist

### Viewing and Tracking Checklists (Developer)

1. Go to the **Developer** page
2. View all checklists organized by project
3. Click on "View Original Review" to see reviewer's full comments
4. Check off items as you complete them
5. Track your progress with the progress bar
6. Delete checklists when done

## AI Integration

The application uses Anthropic's Claude AI to:
- Analyze reviewer feedback
- Extract actionable items
- Assign priorities based on context
- Categorize items by type (security, performance, etc.)

### Fallback Mode
If no API key is provided, the application will use a simple text parsing fallback that creates basic checklist items from the review text.

## Data Storage

Checklists are stored in `checklists.json` in the application directory. The format is:

```json
[
  {
    "id": "20231215120000",
    "project_name": "User Authentication",
    "reviewer_name": "Jane Doe",
    "review_text": "Original review comments...",
    "items": [
      {
        "item": "Add input validation for user data",
        "priority": "high",
        "category": "security"
      }
    ],
    "created_at": "2023-12-15T12:00:00",
    "completed_items": [0]
  }
]
```

## Configuration

### Environment Variables

- `ANTHROPIC_API_KEY`: Your Anthropic API key for AI features
- `SECRET_KEY`: Flask secret key for session management

### Customization

You can customize:
- **AI model**: Change the model in `app.py` (currently using `claude-3-5-sonnet-20241022`)
- **Categories**: Modify categories in the AI prompt
- **Priorities**: Adjust priority levels
- **Styling**: Edit CSS in `templates/base.html`

## Production Deployment

For production use:

1. Use a proper database (PostgreSQL, MySQL) instead of JSON
2. Set strong `SECRET_KEY` in environment variables
3. Disable Flask debug mode
4. Use a production WSGI server (gunicorn, uWSGI)
5. Add authentication and authorization
6. Enable HTTPS
7. Add rate limiting for API endpoints
8. Implement proper error logging

Example with gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

## Troubleshooting

### AI not generating checklists
- Check that your `ANTHROPIC_API_KEY` is set correctly in `.env`
- Verify your API key has sufficient credits
- Check the console for error messages

### Can't access the application
- Ensure port 5000 is not in use
- Try accessing via `http://127.0.0.1:5000` instead of `localhost`
- Check firewall settings

### Checklist items not saving
- Ensure the application has write permissions in its directory
- Check that `checklists.json` is not corrupted

## License

This application is part of the Practice It: Python Data Structures course materials.

## Support

For issues or questions, please refer to the main course repository.
