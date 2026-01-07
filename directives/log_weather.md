# Log Weather Data

## Goal
Fetch current weather for a specific location and log it to a Google Sheet.

## Inputs
- **Location**: The city name (e.g., "London", "New York").

## Tools
- `execution/log_weather.py`

## Process
1.  Run the execution script with the location:
    ```bash
    python execution/log_weather.py --location "London"
    ```
2.  The script will:
    -   Fetch weather data from OpenWeatherMap.
    -   Append a row to the configured Google Sheet.
    -   Output the URL of the Google Sheet.
3.  Provide the Google Sheet URL to the user.

## Output
- URL of the Google Sheet containing the logged data.
