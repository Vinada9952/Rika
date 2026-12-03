import datetime
import math
import requests
import time


def getLocalisation() -> dict:
    """
    Retourne un dictionnaire avec :
      - ip_location      : position approximative via IP
      - windows_location : position précise via le service Windows (GPS/Wi-Fi)
      - comparison       : écart entre les deux sources
      - generated_at     : horodatage UTC
    """

    def _get_ip() -> dict:
        try:
            resp = requests.get(
                "http://ip-api.com/json/",
                params={"fields": "status,message,country,regionName,city,"
                                   "zip,lat,lon,isp,org,query"},
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
            if data.get("status") != "success":
                raise ValueError(data.get("message", "Réponse inattendue"))
            return {
                "method": "ip",
                "timestamp": datetime.datetime.now(datetime.UTC).isoformat(),
                "ip_address": data.get("query"),
                "isp": data.get("isp"),
                "organisation": data.get("org"),
                "country": data.get("country"),
                "region": data.get("regionName"),
                "city": data.get("city"),
                "zip": data.get("zip"),
                "latitude": data.get("lat"),
                "longitude": data.get("lon"),
                "accuracy_note": "Précision typique : ville (~5-50 km)",
            }
        except Exception as exc:
            return {"method": "ip", "error": str(exc)}

    def _get_windows() -> dict:
        try:
            import win32com.client
        except ImportError:
            return {"method": "windows",
                    "error": "pywin32 non installé (pip install pywin32)"}
        try:
            locator = win32com.client.Dispatch("Windows.Devices.Geolocation.Geolocator")

            access = locator.RequestAccessAsync()
            deadline = time.time() + 10
            while access.Status != 4 and time.time() < deadline:
                time.sleep(0.1)
            if access.Status == 4 and access.GetResults() != 0:
                return {"method": "windows", "error": "Accès à la localisation refusé"}

            locator.DesiredAccuracy = 0
            locator.DesiredAccuracyInMeters = 10

            op = locator.GetGeopositionAsync()
            deadline = time.time() + 30
            while op.Status != 4 and time.time() < deadline:
                time.sleep(0.2)
            if op.Status != 4:
                return {"method": "windows", "error": "Délai dépassé (30 s)"}

            pos   = op.GetResults()
            coord = pos.Coordinate
            geo   = coord.Point.Position

            accuracy = getattr(coord, "Accuracy", None)
            alt_acc  = getattr(coord, "AltitudeAccuracy", None)
            speed    = getattr(coord, "Speed",   None)
            heading  = getattr(coord, "Heading", None)
            src_map  = {0: "Unknown", 1: "Cellular", 2: "Satellite",
                        3: "WiFi", 4: "IPAddress", 5: "Default",
                        6: "Obfuscated", 7: "Other"}
            source = src_map.get(getattr(coord, "PositionSource", -1), "Unknown")

            return {
                "method": "windows",
                "timestamp": datetime.datetime.now(datetime.UTC).isoformat(),
                "latitude":            geo.Latitude,
                "longitude":           geo.Longitude,
                "altitude_m":          geo.Altitude if geo.Altitude != 0 else None,
                "accuracy_m":          round(accuracy, 2) if accuracy else None,
                "altitude_accuracy_m": round(alt_acc, 2)  if alt_acc  else None,
                "speed_ms":            round(speed, 2)    if speed    else None,
                "heading_deg":         round(heading, 1)  if heading  else None,
                "position_source":     source,
                "accuracy_note":       "Précision typique : GPS ~5 m, Wi-Fi ~15-40 m",
            }
        except Exception as exc:
            return {"method": "windows", "error": str(exc)}

    def _compare(ip: dict, win: dict) -> dict:
        if "error" in ip or "error" in win:
            return {"note": "Comparaison impossible (données manquantes)"}
        try:
            R = 6371.0
            phi1, phi2 = math.radians(ip["latitude"]),  math.radians(win["latitude"])
            dlat = math.radians(win["latitude"]  - ip["latitude"])
            dlon = math.radians(win["longitude"] - ip["longitude"])
            a = math.sin(dlat/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlon/2)**2
            dist = round(R * 2 * math.asin(math.sqrt(a)), 3)
            return {
                "distance_km": dist,
                "distance_note": (
                    "Écart faible" if dist < 5 else
                    "Écart modéré" if dist < 20 else
                    "Écart important"
                ),
                "win_accuracy_m": win.get("accuracy_m"),
                "win_source":     win.get("position_source"),
            }
        except Exception as exc:
            return {"note": f"Calcul impossible : {exc}"}

    ip_data  = _get_ip()
    win_data = _get_windows()

    return {
        "generated_at":     datetime.datetime.now(datetime.UTC).isoformat(),
        "ip_location":      ip_data,
        "windows_location": win_data,
        "comparison":       _compare(ip_data, win_data),
    }, True

