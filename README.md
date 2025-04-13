# Crime Statistics Dashboard

A comprehensive dashboard for visualizing crime statistics against women in India between 2001-2012.

## Features

- **Data Visualization**: Interactive charts and statistics display
- **State-wise Analysis**: Detailed breakdown of crime statistics by state and district
- **User Authentication**: Secure login and registration system
- **Responsive Design**: Works across devices and screen sizes

## Technologies Used

- Django
- HTML5/CSS3
- JavaScript
- Chart.js for data visualization
- SQLite for database storage

## Setup Instructions

1. Clone the repository
2. Set up a virtual environment
```bash
python -m venv myenv
source myenv/bin/activate  # On Windows: myenv\Scripts\activate
```
3. Install dependencies
```bash
pip install -r requirements.txt
```
4. Run migrations
```bash
cd loginSignup
python manage.py migrate
```
5. Load crime data
```bash
python manage.py import_crime_data
```
6. Run the development server
```bash
python manage.py runserver
```

## Project Structure

- `loginSignup/`: Django project directory
- `loginSignup/base/`: Main application
- `DATASET_DBMS/`: Contains CSV files with crime data

## Screenshots

[Include screenshots here]

## License

MIT License

## Authors

- Aayush Sharda 