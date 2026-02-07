# My Startup (FastAPI + Gemini)

A small FastAPI app that sends a prompt to Gemini and saves the request history.
It also serves a simple UI from the `static` folder.

![img.png](img.png)

![img_1.png](img_1.png)

## Features
- Send a prompt and get an answer
- Save requests in a local database
- View request history for your IP
- Delete all history for your IP
- Simple health check endpoint

## Tech Stack
- Python 3.14
- FastAPI
- SQLAlchemy
- Google Gemini API
- Uvicorn
- python-dotenv

## Project Structure
- `main.py` - FastAPI app and routes
- `db.py` - database logic
- `gemini_client.py` - Gemini API client
- `static/` - UI file (index.html)
- `requests.db` - local SQLite database
- `config.py` - config helpers

## Setup

### 1) Create virtual environment
### 2) Activate it
### 3) Install dependencies
### 4) Create `.env`
Create a `.env` file in the project root.
Add the following content to `.env`:
```env
GEMINI_API_KEY=your_gemini_api_key
```
Replace `your_gemini_api_key` with your actual Gemini API key.

## Run the app
Open:
- API: `http://127.0.0.1:8000/docs`
- UI: `http://127.0.0.1:8000/`

## API Endpoints
- `GET /health` - health check
- `GET /requests` - get history for your IP
- `POST /requests` - send prompt and get answer
- `DELETE /requests` - delete all history for your IP

## Notes
- Requests are stored per IP address.
- If you remove `requests.db`, the history will be reset.

