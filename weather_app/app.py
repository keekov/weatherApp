import os
import requests
from flask import Flask, render_template, request
from dotenv import load_dotenv

# Load environment variables from the parent directory
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

app = Flask(__name__)

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

def get_weather(city):
    """Fetch weather data from OpenWeatherMap API."""
    if not OPENWEATHER_API_KEY:
        return None, "API Key missing."

    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        'q': city,
        'appid': OPENWEATHER_API_KEY,
        'units': 'metric'
    }

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.HTTPError as err:
        if response.status_code == 404:
            return None, f"City '{city}' not found."
        return None, f"API Error: {err}"
    except Exception as e:
        return None, f"Error: {e}"

@app.route('/', methods=['GET', 'POST'])
def index():
    weather_data = None
    error_message = None

    if request.method == 'POST':
        city = request.form.get('location')
        if city:
            data, error = get_weather(city)
            if data:
                weather_data = {
                    'city': data['name'],
                    'temp': data['main']['temp'],
                    'description': data['weather'][0]['description'],
                    'icon': data['weather'][0]['icon']
                }
            else:
                error_message = error
        else:
            error_message = "Please enter a location."

    return render_template('index.html', weather=weather_data, error=error_message)

if __name__ == '__main__':
    app.run(debug=True)
