from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
from groq import Groq
import requests
import json
import re
import overpy
from geopy.distance import geodesic
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Initialize the Overpass API
api = overpy.Overpass()

ORS_API_KEY = os.environ.get('ORS_API_KEY')
OWM_API_KEY = os.environ.get('OWM_API_KEY')

# Initialize the Groq client
client = Groq(
    api_key=os.environ.get('GROQ_API_KEY')
)


def get_hotel_data_via_chatbot(hotel_name):
    """
    This function uses a chatbot to get the geographic coordinates of a hotel,
    the city it is located in, and nearby places to visit with their coordinates.
    :param hotel_name: The name of the hotel to find information for.
    :return: A dictionary containing hotel coordinates, city, and nearby places.
    """
    try:
        # Create a chat completion request using the hotel name
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert travel advisor. Provide the geographic coordinates (latitude and longitude) "
                        "of the specified hotel, the city it is located in, and a list of 10 nearby places to visit with their coordinates. "
                        "Ensure the response is in JSON format with keys: 'hotel', 'city', and 'nearby_places'. "
                        "The 'hotel' should contain 'latitude' and 'longitude'. 'nearby_places' should be a list of objects, each having 'name', 'latitude', and 'longitude'."
                    )
                },
                {
                    "role": "user",
                    "content": f"Get the coordinates and city for the hotel named: {hotel_name}, and list of nearby places that aren't too far to visit ."
                }
            ],
            model="llama3-8b-8192",
        )

        # Access the content of the response
        response_text = chat_completion.choices[0].message.content.strip()
        logging.debug(f"Chatbot response: {response_text}")

        # Extract the JSON portion from the response
        json_string_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_string_match:
            json_string = json_string_match.group()
            hotel_data = json.loads(json_string)
            return hotel_data
        else:
            raise ValueError("No valid JSON found in the response")

    except Exception as e:
        logging.error(f"Error in getting hotel data from chatbot: {e}")
        return None


def get_route(hotel_location, place_location):
    """
    Retrieve the driving route between two points using OpenRouteService API.
    :param hotel_location: Tuple containing (latitude, longitude) of the hotel.
    :param place_location: Tuple containing (latitude, longitude) of the place.
    :return: The route geometry as a list of coordinates.
    """
    url = f'https://api.openrouteservice.org/v2/directions/driving-car'
    params = {
        'api_key': ORS_API_KEY,
        'start': f'{hotel_location[1]},{hotel_location[0]}',
        'end': f'{place_location[1]},{place_location[0]}'
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        if 'features' in data and len(data['features']) > 0:
            return data['features'][0]['geometry']
        else:
            logging.error("No route found in the response.")
    else:
        logging.error(
            f"Failed to fetch route: {response.status_code}, {response.text}")
    return None


@app.route('/nearest-places', methods=['POST'])
def nearest_places():
    data = request.json
    hotel_name = data.get('hotel_name')
    print(f"Hotel Name: {hotel_name}")  # Log the hotel name
    hotel_data = get_hotel_data_via_chatbot(hotel_name)
    if not hotel_data:
        # Log if hotel data is not found
        print("Hotel not found or error in retrieving data")
        return jsonify({"error": "Hotel not found or error in retrieving data"}), 404

    hotel = hotel_data.get('hotel')
    city = hotel_data.get('city')
    nearby_places = hotel_data.get('nearby_places')

    if not hotel or not city or not nearby_places:
        return jsonify({"error": "Incomplete data received from chatbot"}), 500

    print(f"Hotel Location: {hotel}")  # Log the hotel location
    print(f"City: {city}")  # Log the city
    print(f"Nearby Places: {nearby_places}")  # Log the nearby places

    # Fetch temperature for the city
    temperature = get_temperature_by_city(city)
    if temperature is None:
        return jsonify({"error": "Could not fetch temperature"}), 500

    # Calculate distance from the hotel for each place, add temperature and route
    for place in nearby_places:
        place_location = (place['latitude'], place['longitude'])
        hotel_location = (hotel['latitude'], hotel['longitude'])
        place['distance_from_hotel'] = geodesic(
            place_location, hotel_location).km
        place['route'] = get_route(hotel_location, place_location)
        # Assign the city's temperature to all places
        place['temperature'] = temperature

    places_sorted = sorted(
        nearby_places, key=lambda x: x['distance_from_hotel'])
    return jsonify({
        "hotel": hotel,
        "city": city,
        "places": places_sorted
    })


def get_temperature_by_city(city_name):
    url = f'http://api.openweathermap.org/data/2.5/weather'
    params = {
        'q': city_name,
        'appid': OWM_API_KEY,
        'units': 'metric'
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        if 'main' in data:
            return data['main']['temp']
        else:
            print(f"No temperature data found for city: {city_name}")
    else:
        print(
            f"Failed to fetch weather data: {response.status_code}, {response.text}")
    return None


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    app.run(debug=True)
