import os
import argparse
import datetime
import requests
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
# Assuming credentials.json is in the project root or specified via env
SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "credentials.json")
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

def get_weather(location):
    """Fetches weather data from OpenWeatherMap."""
    if not OPENWEATHER_API_KEY:
        raise ValueError("OPENWEATHER_API_KEY not found in environment variables.")
    
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        'q': location,
        'appid': OPENWEATHER_API_KEY,
        'units': 'metric' # Use metric by default, change if needed
    }
    
    response = requests.get(base_url, params=params)
    response.raise_for_status()
    return response.json()

def append_to_sheet(data):
    """Appends data to the Google Sheet."""
    if not GOOGLE_SHEET_ID:
        raise ValueError("GOOGLE_SHEET_ID not found in environment variables.")
    
    if not os.path.exists(SERVICE_ACCOUNT_FILE):
        raise FileNotFoundError(f"Credentials file not found: {SERVICE_ACCOUNT_FILE}")

    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)

    # Prepare values: Timestamp, Location, Temp, Weather
    values = [[
        datetime.datetime.now().isoformat(),
        data['name'],
        data['main']['temp'],
        data['weather'][0]['main'],
        data['weather'][0]['description']
    ]]
    
    body = {
        'values': values
    }
    
    try:
        result = service.spreadsheets().values().append(
            spreadsheetId=GOOGLE_SHEET_ID,
            range="Sheet1!A1", # Adjust range/sheet name if needed
            valueInputOption="USER_ENTERED",
            body=body
        ).execute()
        
        return f"https://docs.google.com/spreadsheets/d/{GOOGLE_SHEET_ID}"
        
    except HttpError as error:
        print(f"An error occurred: {error}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Log weather data to Google Sheet.")
    parser.add_argument("--location", required=True, help="City name to fetch weather for.")
    args = parser.parse_args()

    try:
        print(f"Fetching weather for {args.location}...")
        weather_data = get_weather(args.location)
        
        print("Logging to Google Sheet...")
        sheet_url = append_to_sheet(weather_data)
        
        if sheet_url:
            print(f"Success! Data logged.")
            print(f"Sheet URL: {sheet_url}")
        else:
            print("Failed to log data to sheet.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
