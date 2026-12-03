import datetime
import requests
from rika.logs import log
from rika.tools.location import getLocalisation


def weather(lat: float = None, lon: float = None, city: str = None) -> dict:
    """
    Retourne un dictionnaire complet avec les données météo actuelles.

    Si lat/lon ne sont pas fournis, la localisation est détectée
    automatiquement via l'adresse IP publique (précision ~ville).

    Paramètres:
        lat  (float | None): Latitude  — None = détection automatique
        lon  (float | None): Longitude — None = détection automatique
        city (str   | None): Nom de la ville (optionnel, pour l'affichage)

    Retourne:
        dict: Données météo complètes ou dict avec clé "error" en cas d'échec.
    """

    def _get_location_auto() -> dict:
        """
        Détecte automatiquement la localisation via 3 méthodes en cascade :
        1. ip-api.com       — IP géolocation (précision ~ville)
        2. ipwho.is         — Fallback IP géolocation
        3. ipinfo.io        — Dernier recours IP géolocation

        Retourne un dict avec les clés : lat, lon, city, region, country,
        ip, isp, timezone  — ou lève une RuntimeError si tout échoue.
        """
        providers = [
            {
                "url": "http://ip-api.com/json/",
                "map": {
                    "lat":      lambda d: d.get("lat"),
                    "lon":      lambda d: d.get("lon"),
                    "city":     lambda d: d.get("city", ""),
                    "region":   lambda d: d.get("regionName", ""),
                    "country":  lambda d: d.get("country", ""),
                    "ip":       lambda d: d.get("query", ""),
                    "isp":      lambda d: d.get("isp", ""),
                    "timezone": lambda d: d.get("timezone", ""),
                },
                "ok": lambda d: d.get("status") == "success",
            },
            {
                "url": "https://ipwho.is/",
                "map": {
                    "lat":      lambda d: d.get("latitude"),
                    "lon":      lambda d: d.get("longitude"),
                    "city":     lambda d: d.get("city", ""),
                    "region":   lambda d: d.get("region", ""),
                    "country":  lambda d: d.get("country", ""),
                    "ip":       lambda d: d.get("ip", ""),
                    "isp":      lambda d: d.get("connection", {}).get("isp", ""),
                    "timezone": lambda d: d.get("timezone", {}).get("id", ""),
                },
                "ok": lambda d: d.get("success", False),
            },
            {
                "url": "https://ipinfo.io/json",
                "map": {
                    "lat":      lambda d: float(d.get("loc", "0,0").split(",")[0]),
                    "lon":      lambda d: float(d.get("loc", "0,0").split(",")[1]),
                    "city":     lambda d: d.get("city", ""),
                    "region":   lambda d: d.get("region", ""),
                    "country":  lambda d: d.get("country", ""),
                    "ip":       lambda d: d.get("ip", ""),
                    "isp":      lambda d: d.get("org", ""),
                    "timezone": lambda d: d.get("timezone", ""),
                },
                "ok": lambda d: "loc" in d,
            },
        ]

        for provider in providers:
            try:
                resp = requests.get(provider["url"], timeout=5,
                                    headers={"User-Agent": "WeatherApp/1.0"})
                resp.raise_for_status()
                data = resp.json()
                if provider["ok"](data):
                    m = provider["map"]
                    return {key: fn(data) for key, fn in m.items()}
            except Exception:
                continue  # essaie le prochain fournisseur

        raise RuntimeError(
            "Impossible de détecter la localisation automatiquement "
            "(tous les fournisseurs IP ont échoué)."
        )

    # ── Détection automatique de la localisation ──────────────────────────────
    auto_location = {}
    if lat is None or lon is None:
        try:
            auto_location = _get_location_auto()
            lat  = auto_location["lat"]
            lon  = auto_location["lon"]
            city = city or auto_location.get("city", "")
        except RuntimeError as e:
            return {"error": str(e)}

    # --- 1. Météo actuelle + prévisions horaires/journalières ---
    weather_url = "https://api.open-meteo.com/v1/forecast"
    weather_params = {
        "latitude": lat,
        "longitude": lon,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "is_day",
            "precipitation",
            "rain",
            "snowfall",
            "weather_code",
            "cloud_cover",
            "pressure_msl",
            "surface_pressure",
            "wind_speed_10m",
            "wind_direction_10m",
            "wind_gusts_10m",
        ],
        "hourly": [
            "temperature_2m",
            "precipitation_probability",
            "precipitation",
            "wind_speed_10m",
            "uv_index",
            "visibility",
        ],
        "daily": [
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
            "apparent_temperature_max",
            "apparent_temperature_min",
            "sunrise",
            "sunset",
            "daylight_duration",
            "uv_index_max",
            "precipitation_sum",
            "precipitation_probability_max",
            "wind_speed_10m_max",
            "wind_gusts_10m_max",
        ],
        "timezone": auto_location.get("timezone") or "auto",
        "forecast_days": 7,
    }

    # --- 2. Géocodage inverse pour obtenir l'adresse complète ---
    geo_url = "https://nominatim.openstreetmap.org/reverse"
    geo_params = {
        "lat": lat,
        "lon": lon,
        "format": "json",
    }

    # Codes météo WMO → description lisible
    WMO_CODES = {
        0: "Ciel dégagé", 1: "Principalement dégagé", 2: "Partiellement nuageux",
        3: "Couvert", 45: "Brouillard", 48: "Brouillard givrant",
        51: "Bruine légère", 53: "Bruine modérée", 55: "Bruine dense",
        61: "Pluie légère", 63: "Pluie modérée", 65: "Pluie forte",
        71: "Neige légère", 73: "Neige modérée", 75: "Neige forte",
        77: "Grains de neige", 80: "Averses légères", 81: "Averses modérées",
        82: "Averses violentes", 85: "Averses de neige légères",
        86: "Averses de neige fortes", 95: "Orage", 96: "Orage avec grêle légère",
        99: "Orage avec grêle forte",
    }

    try:
        w_resp = requests.get(weather_url, params=weather_params, timeout=10)
        w_resp.raise_for_status()
        w_data = w_resp.json()
    except requests.RequestException as e:
        return {"error": f"Impossible de récupérer la météo : {e}"}

    try:
        g_resp = requests.get(geo_url, params=geo_params,
                              headers={"User-Agent": "WeatherApp/1.0"}, timeout=5)
        g_resp.raise_for_status()
        g_data = g_resp.json()
        address = g_data.get("display_name", city)
        address_details = g_data.get("address", {})
    except requests.RequestException:
        address = city
        address_details = {}

    cur = w_data.get("current", {})
    daily = w_data.get("daily", {})
    hourly = w_data.get("hourly", {})
    units = w_data.get("current_units", {})

    # Index de l'heure actuelle dans les données horaires
    now_iso = cur.get("time", "")
    hourly_times = hourly.get("time", [])
    try:
        hour_idx = hourly_times.index(now_iso)
    except ValueError:
        hour_idx = 0

    weather_code = cur.get("weather_code", -1)

    result = {
        # ── Localisation ──────────────────────────────────────────────
        "location": {
            "city": address_details.get("city") or address_details.get("town") or city,
            "region": address_details.get("state", ""),
            "country": address_details.get("country", ""),
            "timezone": w_data.get("timezone", ""),
            "ip": auto_location.get("ip", ""),
            "isp": auto_location.get("isp", ""),
            "geolocation_method": "ip-geolocation (auto)" if auto_location else "manuel",
        },

        # ── Conditions actuelles ──────────────────────────────────────
        "current": {
            "timestamp": cur.get("time"),
            "is_day": bool(cur.get("is_day", 1)),
            "weather_code": weather_code,
            "condition": WMO_CODES.get(weather_code, "Inconnu"),
            "temperature_c": cur.get("temperature_2m"),
            "feels_like_c": cur.get("apparent_temperature"),
            "humidity_percent": cur.get("relative_humidity_2m"),
            "precipitation_mm": cur.get("precipitation"),
            "rain_mm": cur.get("rain"),
            "snowfall_cm": cur.get("snowfall"),
            "cloud_cover_percent": cur.get("cloud_cover"),
            "pressure_hpa": cur.get("pressure_msl"),
            "surface_pressure_hpa": cur.get("surface_pressure"),
            "wind_speed_kmh": cur.get("wind_speed_10m"),
            "wind_direction_deg": cur.get("wind_direction_10m"),
            "wind_gusts_kmh": cur.get("wind_gusts_10m"),
        },

        # ── Données horaires (heure actuelle) ────────────────────────
        "current_hour_forecast": {
            "precipitation_probability_percent": (
                hourly.get("precipitation_probability", [None])[hour_idx]
            ),
            "uv_index": hourly.get("uv_index", [None])[hour_idx],
            "visibility_m": hourly.get("visibility", [None])[hour_idx],
        },

        # ── Prévisions 7 jours ────────────────────────────────────────
        "daily_forecast": [
            {
                "date": daily["time"][i],
                "condition": WMO_CODES.get(daily["weather_code"][i], "Inconnu"),
                "weather_code": daily["weather_code"][i],
                "temp_max_c": daily["temperature_2m_max"][i],
                "temp_min_c": daily["temperature_2m_min"][i],
                "feels_like_max_c": daily["apparent_temperature_max"][i],
                "feels_like_min_c": daily["apparent_temperature_min"][i],
                "sunrise": daily["sunrise"][i],
                "sunset": daily["sunset"][i],
                "daylight_duration_sec": daily["daylight_duration"][i],
                "uv_index_max": daily["uv_index_max"][i],
                "precipitation_sum_mm": daily["precipitation_sum"][i],
                "precipitation_probability_max_percent": daily["precipitation_probability_max"][i],
                "wind_speed_max_kmh": daily["wind_speed_10m_max"][i],
                "wind_gusts_max_kmh": daily["wind_gusts_10m_max"][i],
            }
            for i in range(len(daily.get("time", [])))
        ],

        # ── Métadonnées ───────────────────────────────────────────────
        "meta": {
            "source": "Open-Meteo (https://open-meteo.com)",
            "geocoding": "OpenStreetMap Nominatim",
            "fetched_at": datetime.datetime.now().isoformat(),
            "units": {
                "temperature": "°C",
                "wind_speed": "km/h",
                "precipitation": "mm",
                "snowfall": "cm",
                "pressure": "hPa",
                "visibility": "mètres",
            },
        },
    }

    return result

def getWeather():
    # try:
    data = weather()
    
    # Vérifier si une erreur s'est produite
    # print( json.dumps( indent=4, obj=data ) )
    if "error" in str( data ):
        log( "Exception when get weather", data["error"], "error" )
        return "Erreur pour obtenir la météo", False
    log( "Result raw getWeather", data, "debug" )
    current = data["current"]
    forecast = data["daily_forecast"][0]

    # print( "Getting localisation..." )
    location, _ = getLocalisation()
    log( "Result raw getLocalisaiton", location, "debug" )
    # print( json.dumps( location, indent=4 ) )
    location = location["ip_location"]
    # print( json.dumps( location, indent=4 ) )
    wind_direction = ""
    # print( f"{current["wind_direction_deg"]=}" )
    wind_degrees = current["wind_direction_deg"]
    if 360 - 22.5 < wind_degrees or wind_degrees < 22.5:
        wind_direction = "nord"
    elif wind_degrees < 67.5:
        wind_direction = "nord-est"
    elif wind_degrees < 112.5:
        wind_direction = "est"
    elif wind_degrees < 157.5:
        wind_direction = "sud-est"
    elif wind_degrees < 202.5:
        wind_direction = "sud"
    elif wind_degrees < 247.5:
        wind_direction = "sud-ouest"
    elif wind_degrees < 292.5:
        wind_direction = "ouest"
    elif wind_degrees < 337.5:
        wind_direction = "nord-ouest"
    else:
        wind_direction = "nord"

    # print( f"{location=}, {current=}, {wind_direction=}" )
    try:
        to_return = f"""
En ce moment, à {location["city"]}, {location["region"]}, {location["country"]}, le {current["timestamp"]}, il fait {current["temperature_c"]}°C.
La température ressentie est de {current["feels_like_c"]}°C avec une humidité de {current["humidity_percent"]} %.
Le ciel est {current["condition"]} et recouvert de nuages à {current["cloud_cover_percent"]} %.
Il y a {current["precipitation_mm"]} mm de précipitations, {current["rain_mm"]} mm de pluie et {current["snowfall_cm"]} cm de neige.
Le vent souffle à {current["wind_speed_kmh"]} km/h avec des rafales à {current["wind_gusts_kmh"]} km/h en provenance du {wind_direction}.

La condition prévue est {forecast["condition"]}, avec une température maximale de {forecast["temp_max_c"]}°C ressentie {forecast["feels_like_max_c"]}°C et une température minimale de {forecast["temp_min_c"]}°C ressentie {forecast["feels_like_min_c"]}°C.
Le soleil se lèvera à {forecast["sunrise"]} et se couchera à {forecast["sunset"]}.
La durée du jour sera de {forecast["daylight_duration_sec"]} secondes. L'indice UV sera de {forecast["uv_index_max"]}.
Les précipitations attendues sont de {forecast["precipitation_sum_mm"]} mm avec une probabilité de {forecast["precipitation_probability_max_percent"]} %.
Les rafales de vent seront de maximum {forecast["wind_gusts_max_kmh"]} km/h avec du vent à maximum {forecast["wind_speed_max_kmh"]} km/h.
"""
    except Exception as e:
        log( "Error while creating simple text for weather", {"error": str( e ), "location": location, "current": current, "forecast": forecast}, "error" )
        to_return = "Erreur lors de l'obtention de la météo"
    # to_return = {
    #     "localisation": location,
    #     "current": current,
    #     "forecast": forecast
    # }
    print( to_return )
    return to_return, True

