# Smart Greenhouse Plant Assistant

A Flask web application where users upload plant images and receive personalized care recommendations including watering needs, soil conditions, temperature, humidity, and harvesting timelines.

## Features

- User registration and login (local SQLite authentication)
- Plant image upload with drag-and-drop preview
- Auto-detection from filename or image color analysis
- Manual plant type selection (10+ supported plants)
- Detailed care recommendations with harvesting guidance
- Upload history dashboard
- Contact form with message storage

## Supported Plants

Tomato, Chilli Pepper, Bell Pepper, Strawberry, Lettuce, Basil, Cucumber, Eggplant, Spinach, Rose

## Quick Start

### 1. Create virtual environment

```bash
cd greenhouse_project
python -m venv venv
venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

### 4. Use the app

1. Click **Sign up** and create an account
2. Log in and go to **Upload**
3. Upload a plant image (tip: name the file `tomato.jpg` for best auto-detection)
4. View recommendations on the results page
5. Check **History** for past uploads

## Project Structure

```
greenhouse_project/
├── app.py              # Flask application & routes
├── plant_service.py    # Plant database & identification logic
├── requirements.txt
├── templates/          # HTML templates
├── static/             # CSS styles
└── local_uploads/      # Uploaded images (created at runtime)
```

## Environment Variables (Optional)

Create a `.env` file for production:

```
FLASK_SECRET_KEY=your-secret-key-here
```

## Tech Stack

- **Backend:** Python, Flask, Flask-Login, SQLAlchemy
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite
- **Image Analysis:** Pillow (PIL)
