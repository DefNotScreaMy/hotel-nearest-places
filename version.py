import flask
import flask_cors
import logging
import requests
import json
import re
import overpy
from geopy import distance
import importlib.metadata

# Function to get library versions


def get_library_versions():
    versions = {
        "Flask": importlib.metadata.version("flask"),
        "Flask-CORS": importlib.metadata.version("flask-cors"),
        "Logging": "N/A",  # logging is part of the standard library
        "Groq": "Not available",  # Replace with correct method if available
        "Requests": importlib.metadata.version("requests"),
        "JSON": "Built-in",  # json is part of the standard library
        "re": "Built-in",  # re is part of the standard library
        "Overpy": importlib.metadata.version("overpy"),
        "Geopy": importlib.metadata.version("geopy"),
    }
    return versions


# Display versions in the terminal
if __name__ == "__main__":
    versions = get_library_versions()
    print("Library Versions:")
    for lib, version in versions.items():
        print(f"{lib}: {version}")
