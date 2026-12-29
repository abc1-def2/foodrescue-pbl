# FoodRescue

Surplus food redistribution web application built with Flask and MySQL.

## Project Structure
- `app.py` — Flask application routes and request handling
- `database.py` — MySQL connection and database helpers
- `requirements.txt` — Python dependencies
- `templates/` — HTML templates (`index.html`, `login.html`, `register.html`, dashboards, `add_food.html`)
- `static/css/style.css` — Stylesheets
- `sql food rescue/food rescue sql.sql` — MySQL database export

## Setup
1. Create and activate a virtual environment, then install dependencies:
   ```bash
   pip install -r requirements.txt
   Import sql food rescue/food rescue sql.sql into MySQL (e.g., via MySQL Workbench).

Update database credentials in database.py as needed, then run:

Bash
python app.py
