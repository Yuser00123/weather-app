from flask import Flask, request, render_template
import requests
import os

app = Flask(__name__)
WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY')
url = "http://api.openweathermap.org/data/2.5/weather"
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/weather', methods=['POST'])
def weather():
    city = request.form['city']
    params = {
        'q': city,
        'appid': WEATHER_API_KEY,
        'units': 'metric'
    }

    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        city_name = data['name']
        temperature = data['main']['temp']
        feels_like = data['main']['feels_like']
        description = data['weather'][0]['description']
        humidity = data['main']['humidity']
        wind_speed = data['wind']['speed']
        icon_code = data['weather'][0]['icon']
        icon_url = f'https://openweathermap.org/img/wn/{icon_code}.png'
        return render_template('index.html', city_name=city_name, temperature=temperature, feels_like=feels_like, description=description, humidity=humidity, wind_speed=wind_speed, icon_url=icon_url)
    else:
        data = response.json()
        error_code = data['cod']
        error_message = data['message']
        return render_template('error.html', error_code=error_code, error_message=error_message)


if __name__ == '__main__':
    app.run(debug=True)