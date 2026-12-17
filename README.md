# WEATHER APP
It is a flask based weather dashboard app which fetches weather from open weather map api and process the fetched data then show it. 

![ss1](https://cdn.hackclub.com/01a24b35-80cc-7a0d-b878-36fdb8e303df/homepage.png)

Example search
![ss2](https://cdn.hackclub.com/01a24b36-ea8b-7f41-a805-202a98226aba/chennai.png)

## HOW TO RUN IT
First clone the repoby running
```
git clone https://github.com/Yuser00123/weather-app
```
Then go to the repo folder by running
```
cd weather-app
```
Then install the required libraries required to run the project by running
```
pip install -r requirements.txt
```
Then create a file called .env and set the following environment variables in it:-
```
WEATHER_API_KEY="YOUR_OPENWEATHERMAP_API_KEY"
AI_API_KEY="YOUR_OPENROUTER_API_KEY"
```
You can get your openweathermap api key [here](https://openweathermap.org/api) and openrouter api key [here](https://openrouter.ai/workspaces/default/keys).
Then run
```
python app.py
```
then open http://127.0.0.1:5000/ or http://localhost:5000/ on your browser.

## FEATURES
- Can show current weather
- It shows data like current temperature, feels like temperature, humidty, pressure, visibility, uv index, chances or rain, wind speed and air quality
- Gives a good ai suggestion on what to do and what not to do on that day
- Can show 5-day weather forecast
- Changes background color according to weather
- It has good error handling
-It has smooth animations

## DEMO LINK
For demo [click here!](https://weather-app-flame-mu.vercel.app/)

## WORKING
![sr](https://cdn.hackclub.com/01a24b52-36f7-79a6-bffd-14ecbfcab7ce/chennai-demo.webp)