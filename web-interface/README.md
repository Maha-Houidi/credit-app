# Web Interface for Credit Application System

A modern, responsive HTML web interface for processing credit applications, get instant credit decisions within seconds with clear visibility of the evaluation.


## API Endpoints (Flask)

- `GET /` - Main HTML interface
- `POST /api/process` - Process a complete credit application

## How to Use

1. Start all microservices on ports 8081-8086
2. Run the Flask app: `python app.py`
3. Fill in the form with client details
4. Click "Process Application"
5. View real-time results as each step completes

## Environment

- Python 3.7+
- Flask 2.3.0
- Requests library
- Microservices running on localhost ports 8081-8086
