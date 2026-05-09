#!/usr/bin/env python3
from datetime import datetime
from zoneinfo import ZoneInfo, available_timezones
import urllib.request
import urllib.parse
import json

# Dictionnaire de quelques villes connues comme fallback
known_cities = {
    "Paris": "Europe/Paris",
    "Tokyo": "Asia/Tokyo",
    "New York": "America/New_York",
    "London": "Europe/London",
    "Sydney": "Australia/Sydney",
    "Dubai": "Asia/Dubai",
    "Mumbai": "Asia/Kolkata",
    "Bangkok": "Asia/Bangkok",
    "Singapore": "Asia/Singapore",
    "Hong Kong": "Asia/Hong_Kong",
    "Los Angeles": "America/Los_Angeles",
    "Toronto": "America/Toronto",
    "Mexico City": "America/Mexico_City",
    "São Paulo": "America/Sao_Paulo",
    "Moscow": "Europe/Moscow",
    "Istanbul": "Europe/Istanbul",
    "Cairo": "Africa/Cairo",
    "Johannesburg": "Africa/Johannesburg",
    "Lagos": "Africa/Lagos",
    "Bangkok": "Asia/Bangkok",
}

def get_city_timezone(city_name):
    # Vérifier d'abord dans les villes connues
    for known_city, tz in known_cities.items():
        if city_name.lower() == known_city.lower():
            return tz
    
    # Utiliser Nominatim pour obtenir les coordonnées
    try:
        encoded_city = urllib.parse.quote(city_name)
        url = f"https://nominatim.openstreetmap.org/search?city={encoded_city}&format=json"
        headers = {'User-Agent': 'city_time_app'}
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode())
            
            if data:
                lat = float(data[0]['lat'])
                lon = float(data[0]['lon'])
                
                # Estimer le fuseau horaire basé sur la longitude
                # Chaque fuseau horaire = 15 degrés (360/24)
                offset = round(lon / 15)
                if offset >= 0:
                    tz_offset = f"Etc/GMT-{offset}" if offset > 0 else "Etc/GMT"
                else:
                    tz_offset = f"Etc/GMT+{-offset}"
                
                # Chercher un fuseau horaire réel proche
                for tz in available_timezones():
                    try:
                        tz_obj = ZoneInfo(tz)
                        tz_dt = datetime.now(tz_obj)
                        tz_hours = tz_dt.utcoffset().total_seconds() / 3600
                        if abs(tz_hours - (lon / 15)) < 0.5:
                            return tz
                    except:
                        pass
                
                return tz_offset
            else:
                return None
    except Exception as e:
        print(f"Erreur lors de la recherche: {e}")
        return None


def get_local_time(city_name):
    tz_name = get_city_timezone(city_name)
    if tz_name:
        try:
            local_time = datetime.now(ZoneInfo(tz_name))
            return local_time, tz_name
        except Exception:
            return None, None
    return None, None


if __name__ == "__main__":
    city = input("Quelle ville ? ").strip()

    if not city:
        print("Veuillez entrer un nom de ville")
    else:
        local_time, tz_name = get_local_time(city)
        if local_time is not None:
            print(f"{city}: {local_time:%Y-%m-%d %H:%M:%S}")
        else:
            print(f"Fuseau horaire non reconnu pour {city}")
