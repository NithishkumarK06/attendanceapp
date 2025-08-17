import geocoder
from geopy.distance import geodesic
import random

def get_otp_code():
    return random.randint(100000, 999999)

def get_location_data():
    g = geocoder.ip('me')
    if g.ok:
        return (g.latlng[0], g.latlng[1])
    return None

def get_distance(coords1, coords2):
    if coords1 and coords2:
        return geodesic(coords1, coords2).km
    return float('inf')