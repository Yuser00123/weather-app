from flask import Flask, request, render_template
import requests
import os
import pycountry

app = Flask(__name__)

WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY')
AI_API_KEY = os.environ.get('AI_API_KEY')

air_conditions = ['Good', 'Fair', 'Moderate', 'Poor', 'Very Poor']
color = ['green', 'lime', 'yellow', 'orange', 'red']

unavailable = {
    'temp_min': None,
    'temp_max': None,
    'date': None
}

url = "http://api.openweathermap.org/data/2.5/weather"
ai_api_url = "https://openrouter.ai/api/v1/chat/completions"
geocode_url = "https://api.openweathermap.org/geo/1.0/direct"
aqi_url = "https://api.openweathermap.org/data/2.5/air_pollution"

@app.route('/')
def home():
    return render_template('index.html', background='default')

def c_to_f(celcius):
    return round((celcius * 9/5) + 32, 2)

def forecast_data_process(list, start, stop, temp_min, temp_max):
    temp_min.clear()
    temp_max.clear()
    date = list[int((start+stop)/2)]['dt_txt'].split()[0]
    for i in range(start, stop):
        temp_min.append(round(list[i]['main']['temp_min']))
        temp_max.append(round(list[i]['main']['temp_max']))

    data = {
        'temp_min': min(temp_min),
        'temp_max': max(temp_max),
        'date': date
    }
    return data


@app.route('/weather', methods=['POST'])
def weather():
    city = request.form['city']
    params = {
        'q': city,
        'appid': WEATHER_API_KEY,
        'units': 'metric'
    }

    ai_headers = {
        'Authorization': f'Bearer {AI_API_KEY}',
        'Content-Type': 'application/json'
    }

    geo_params = {
        'q': city,
        'limit': 1,
        'appid': WEATHER_API_KEY
    }

    try:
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
            pressure = data['main']['pressure']
            visibility = data['visibility']
            country_code = data['sys']['country']
            bg = data['weather'][0]['main']
            country_name = pycountry.countries.get(alpha_2=country_code).name
            f_temp = c_to_f(temperature)
            f_feels_like = c_to_f(feels_like)
            geo_response = requests.get(geocode_url, params=geo_params)
            if geo_response.status_code == 200:
                geo_data = geo_response.json()
                lat = geo_data[0]['lat']
                lon = geo_data[0]['lon']
            else:
                lat = None
                lon = None
            
            uv_url = f"https://currentuvindex.com/api/v1/uvi?latitude={lat}&longitude={lon}"
            try:
                uv_response = requests.get(uv_url)
                if uv_response.status_code == 200:
                    uv_data = uv_response.json()
                    uv_index = uv_data['now']['uvi']
                else:
                    uv_index = "Not available"
            except Exception:
                uv_index = "Not available"

            aqi_params = {
                'lat': lat,
                'lon': lon,
                'appid': WEATHER_API_KEY
            }

            try:
                aqi_response = requests.get(aqi_url, aqi_params)
                if aqi_response.status_code == 200:
                    aqi_data = aqi_response.json()
                    aqi_value =  int(aqi_data['list'][0]['main']['aqi'])
                    aqi_condition = air_conditions[aqi_value - 1]
                    aqi_color = color[aqi_value - 1]
                else:
                    aqi_condition = "Unavailable"
                    aqi_color = "black"
            except Exception:
                aqi_condition = "Unavailable"
                aqi_color = "black"

            forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&units=metric&appid={WEATHER_API_KEY}"
            
            temp_min1 = []
            temp_max1 = []

            try:
                forecast_response = requests.get(forecast_url)
                if forecast_response.status_code == 200:
                    forecast_data = forecast_response.json()
                    forecast_list = forecast_data['list']
                    temp_day1 = forecast_data_process(forecast_list, 0, 9, temp_min1, temp_max1)
                    temp_day2 = forecast_data_process(forecast_list, 9, 17, temp_min1, temp_max1)
                    temp_day3 = forecast_data_process(forecast_list, 17, 25, temp_min1, temp_max1)
                    temp_day4 = forecast_data_process(forecast_list, 25, 33, temp_min1, temp_max1)
                    temp_day5 = forecast_data_process(forecast_list, 33, 40, temp_min1, temp_max1)
                    chance_of_rain = float(forecast_data['list'][0]['pop']) * 100
                else:
                    temp_day1 = temp_day2 = temp_day3 = temp_day4 = temp_day5 = unavailable
            except Exception:
                temp_day1 = temp_day2 = temp_day3 = temp_day4 = temp_day5 = unavailable

            prompt = f"The current weather in {city_name} is {description} with temperature of {temperature}°C, humidity of {humidity}%, wind speed of {wind_speed} m/s, visibility is {visibility} m, and pressure is {pressure} hPa, and uv index is {uv_index}, chances of rain are {chance_of_rain}%. The air quality is {aqi_condition}. Please provide a brief suggestion or recommendation for this type of weather or activities I can do."

            ai_params = {
                'model': 'openrouter/free',
                'messages': [
                    {
                        'role': 'system',
                        'content': 'You are a helpful adviser. Answer in brief and concise manner. Please always answer in plain english text. Do not use markdown or any other formatting. Answer in not more than 80 words.'
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                'max_tokens': 1000,
                'temperature': 0.7,
            }
            try:
                ai_response = requests.post(ai_api_url, json=ai_params, headers=ai_headers)
                if ai_response.status_code == 200:
                    ai_data = ai_response.json()
                    ai_message = ai_data['choices'][0]['message']['content']
                else:
                    ai_message = "Sorry, our AI is very busy right now. Please try again later."
            except Exception:
                ai_message = "Sorry, our AI is very busy right now. Please try again later."

            return render_template('index.html', city_name=city_name, temperature=temperature, feels_like=feels_like, description=description, humidity=humidity, wind_speed=wind_speed, icon_url=icon_url, ai_message=ai_message, aqi_condition=aqi_condition, pressure=pressure, visibility=visibility, f_temp=f_temp, f_feels_like=f_feels_like, aqi_color=aqi_color, country=country_name, temp_day1_min=temp_day1['temp_min'], temp_day1_max=temp_day1['temp_max'], date1=temp_day1['date'], temp_day2_min=temp_day2['temp_min'], temp_day2_max=temp_day2['temp_max'], date2=temp_day2['date'], temp_day3_min=temp_day3['temp_min'], temp_day3_max=temp_day3['temp_max'], date3=temp_day3['date'], temp_day4_min=temp_day4['temp_min'], temp_day4_max=temp_day4['temp_max'], date4=temp_day4['date'], temp_day5_min=temp_day5['temp_min'], temp_day5_max=temp_day5['temp_max'], date5=temp_day5['date'], background=bg.lower(), uv_index=uv_index, cor=chance_of_rain)
        else:
            data = response.json()
            error_code = data['cod']
            error_message = data['message']
            return render_template('error.html', error_code=error_code, error_message=error_message)
    except requests.exceptions.RequestException as e:
        return render_template('error.html', error_code='Request error', error_message=str(e))

if __name__ == '__main__':
    app.run(debug=True)