import datetime as dt
import html
import json
import os
import re
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import feedparser
import requests

TZ = ZoneInfo("America/Mazatlan")
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
ARCHIVE_DIR = DATA_DIR / "archivo"
LATEST_PATH = DATA_DIR / "latest.json"
INDEX_PATH = ARCHIVE_DIR / "index.json"
FEEDS_PATH = ROOT / "feeds.json"

LAT_MOCHIS = 25.7905
LON_MOCHIS = -108.9901

MAX_TOKENS_SALIDA = 16000
MAX_SEGUNDOS_PROVEEDOR = 120
MIN_PALABRAS = 1800

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; ElRemateBot/1.0)"
}

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]

SECCIONES_VALIDAS = {
    "#portada", "#clima", "#noticias", "#deportes",
    "#limites", "#nota-ligera", "#trivia",
}

KEYWORDS_DEPORTES = (
    "américa", "america", "real madrid", "brighton", "liga mx",
    "premier league", "championship", "league one", "league two",
    "efl", "champions", "europa league", "libertadores", "concachampions",
    "laliga", "serie a", "bundesliga", "ligue 1",
)

TEMAS_LIMITES = [
    ("Física y cosmología", "Qué sabemos del universo temprano, la materia oscura y dónde chocan relatividad y mecánica cuántica."),
    ("Memoria y conciencia", "Por qué recordar no es reproducir una grabación fiel y qué sigue sin explicación sobre la experiencia subjetiva."),
    ("Matemáticas y computación", "Los problemas abiertos sobre complejidad, límites de la verificación formal y qué no puede resolver un algoritmo."),
    ("Origen de la vida", "De la química prebiótica a la primera célula: hipótesis en disputa y vacíos experimentales."),
    ("Lenguaje y pensamiento", "Cuánto moldea el idioma la percepción y por qué seguimos debatiendo cómo aprende lenguaje un cerebro humano."),
    ("Clima y sistemas complejos", "Por qué podemos anticipar tendencias generales pero los fenómenos caóticos siguen teniendo un horizonte corto de predicción."),
    ("Urbanismo y movilidad", "Por qué algunas ciudades logran calor más tolerable y mejor transporte mientras otras agravan sus propios cuellos de botella."),
    ("Historia y arqueología", "Qué zonas enteras del pasado humano seguimos reconstruyendo con evidencia fragmentaria."),
    ("Economía y decisiones", "Por qué los modelos racionales fallan al predecir pánicos, burbujas y cooperación cotidiana."),
    ("Neurociencia del sueño", "Sabemos que dormir es vital, pero aún discutimos todos los mecanismos de consolidación y limpieza cerebral."),
    ("Inteligencia artificial", "Dónde termina la predicción estadística avanzada y dónde empieza el razonamiento causal y la comprensión real."),
    ("Energía y materiales", "Los obstáculos prácticos de almacenamiento energético, fusión controlada y materiales sostenibles a gran escala."),
]

WMO_CODIGO = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Neblina",
    48: "Niebla con escarcha",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna densa",
    61: "Lluvia ligera",
    63: "Lluvia moderada",
    65: "Lluvia fuerte",
    71: "Nieve ligera",
    80: "Chubascos ligeros",
    81: "Chubascos moderados",
    82: "Chubascos fuertes",
    95: "Tormenta eléctrica",
    96: "Tormenta con granizo",
    99: "Tormenta fuerte con granizo",
}

WWO_CODIGO = {
    113: "Despejado",
    116: "Parcialmente nublado",
    119: "Nublado",
    122: "Nublado",
    143: "Neblina",
    176: "Chubascos ligeros",
    200: "Tormenta eléctrica",
    248: "Neblina",
    263: "Llovizna ligera",
    266: "Llovizna ligera",
    293: "Lluvia ligera",
    296: "Lluvia ligera",
    299: "Lluvia moderada",
    302: "Lluvia moderada",
    305: "Lluvia fuerte",
    308: "Lluvia fuerte",
    353: "Chubascos ligeros",
    356: "Chubascos moderados",
    386: "Tormenta eléctrica",
    389: "Tormenta fuerte",
}

ACOTACIONES_RE = re.compile(
    r"\s*\[(?:pausa\vert{}m[úu]sica\vert{}cortinilla\vert{}r[íi]e\vert{}risas\vert{}suspira\vert{}silencio\vert{}" r"tono\s+[^\]]+|efecto[^\]]*|aplausos?)\]\s*",
    re.IGNORECASE,
)


def limpiar_html(texto: str, max_len: int = 400) -> str:
    limpio = html.unescape(texto or "")
    limpio = re.sub(r"<[^>]+>", " ", limpio)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    if len(limpio) > max_len:
        limpio = limpio[: max_len - 1].rsplit(" ", 1)[0] + "…"
    return limpio


def limpiar_acotaciones(obj):
    if isinstance(obj, str):
        texto = ACOTACIONES_RE.sub(" ", obj)
        return re.sub(r"\s{2,}", " ", texto).strip()
    if isinstance(obj, list):
        return [limpiar_acotaciones(x) for x in obj]
    if isinstance(obj, dict):
        return {k: limpiar_acotaciones(v) for k, v in obj.items()}
    return obj


def contar_palabras(texto: str) -> int:
    return len(re.findall(r"\S+", str(texto or "")))


def determinar_tipo_edicion(now_local: dt.datetime) -> str:
    raw = (os.getenv("TIPO_EDICION") or "auto").strip().lower()
    if raw in ("matutina", "vespertina", "dominical"):
        return raw
    if now_local.weekday() == 6:
        return "dominical"
    return "matutina" if now_local.hour < 13 else "vespertina"


def _avg(vals, default=0) -> int:
    valid = [v for v in vals if v is not None]
    return round(sum(valid) / len(valid)) if valid else default


def _mx(vals, default=0) -> int:
    valid = [v for v in vals if v is not None]
    return round(max(valid)) if valid else default


def _definicion_tramos(now_local: dt.datetime, tipo_edicion: str):
    hoy = now_local.strftime("%Y-%m-%d")
    manana = (now_local + dt.timedelta(days=1)).strftime("%Y-%m-%d")
    if tipo_edicion == "vespertina":
        return [
            ("Noche", hoy, 19, 23, "19:00 – 23:00"),
            ("Mañana sig.", manana, 7, 11, "07:00 – 11:00"),
            ("Mediodía sig.", manana, 11, 15, "11:00 – 15:00"),
            ("Tarde sig.", manana, 15, 19, "15:00 – 19:00"),
        ], manana, 1
    return [
        ("Mañana", hoy, 7, 11, "07:00 – 11:00"),
        ("Mediodía", hoy, 11, 15, "11:00 – 15:00"),
        ("Tarde", hoy, 15, 19, "15:00 – 19:00"),
        ("Noche", hoy, 19, 23, "19:00 – 23:00"),
    ], hoy, 0


def _traducir_simbolo_metno(symbol_code: str) -> str:
    base = (symbol_code or "").split("_")[0].lower()
    if base == "clearsky":
        return "Despejado"
    if base == "fair":
        return "Mayormente despejado"
    if base == "partlycloudy":
        return "Parcialmente nublado"
    if base == "cloudy":
        return "Nublado"
    if base == "fog":
        return "Neblina"
    if "thunder" in base:
        return "Tormenta eléctrica"
    if "heavyrain" in base:
        return "Lluvia fuerte"
    if "lightrain" in base or "drizzle" in base:
        return "Lluvia ligera"
    if "rain" in base:
        return "Lluvia moderada"
    return "Variable"


def _obtener_clima_open_meteo(now_local: dt.datetime, tipo_edicion: str) -> dict:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": LAT_MOCHIS,
        "longitude": LON_MOCHIS,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,weather_code,wind_speed_10m",
        "daily": "temperature_2m_min,temperature_2m_max,weather_code",
        "timezone": "America/Mazatlan",
        "forecast_days": 2,
    }
    r = None
    for intento in range(1, 4):
        r = requests.get(url, params=params, headers=HEADERS, timeout=20)
        if r.status_code not in (429, 500, 502, 503, 504):
            break
        retry_after = r.headers.get("Retry-After", "")
        espera = int(retry_after) if retry_after.isdigit() else 10 * intento
        espera = min(max(espera, 5), 45)
        if intento < 3:
            print(f"[CLIMA Open-Meteo] HTTP {r.status_code}, reintentando en {espera}s...")
            time.sleep(espera)
    r.raise_for_status()
    data = r.json()

    hourly = data["hourly"]
    daily = data["daily"]
    times = hourly["time"]
    definicion, _, dia_minmax_idx = _definicion_tramos(now_local, tipo_edicion)
    if dia_minmax_idx >= len(daily["time"]):
        dia_minmax_idx = 0

    tramos = []
    for nombre, fecha_iso, h_ini, h_fin, horario in definicion:
        idxs = [
            i for i, t in enumerate(times)
            if t.startswith(fecha_iso) and h_ini <= int(t[11:13]) < h_fin
        ]
        codes = [hourly["weather_code"][i] for i in idxs if hourly["weather_code"][i] is not None]
        code_rep = max(set(codes), key=codes.count) if codes else 0
        tramos.append({
            "nombre": nombre,
            "horario": horario,
            "temperatura": f"{_avg([hourly['temperature_2m'][i] for i in idxs])} °C",
            "condicion": WMO_CODIGO.get(code_rep, "Variable"),
            "lluvia": f"{_mx([hourly['precipitation_probability'][i] for i in idxs])} %",
            "viento": f"{_avg([hourly['wind_speed_10m'][i] for i in idxs])} km/h",
            "humedad": f"{_avg([hourly['relative_humidity_2m'][i] for i in idxs])} %",
        })

    tmin = round(daily["temperature_2m_min"][dia_minmax_idx])
    tmax = round(daily["temperature_2m_max"][dia_minmax_idx])
    tramos_ref = tramos[1:] if (tipo_edicion == "vespertina" and len(tramos) > 1) else tramos
    conds_tramos = [t["condicion"] for t in tramos_ref if t.get("condicion")]
    cond_general = (
        max(conds_tramos, key=conds_tramos.count)
        if conds_tramos
        else WMO_CODIGO.get(daily["weather_code"][dia_minmax_idx], "Condición variable")
    )
    sufijo = " (referencia para mañana)" if tipo_edicion == "vespertina" else ""
    return {
        "ciudad": "Los Mochis, Sinaloa",
        "autor": "Plorba",
        "resumen": f"{cond_general}, mínima de {tmin} °C y máxima de {tmax} °C{sufijo}.",
        "minima": f"{tmin} °C",
        "maxima": f"{tmax} °C",
        "tramos": tramos,
        "nota": f"Se espera ambiente {cond_general.lower()} en Los Mochis, con valores entre {tmin} °C y {tmax} °C.",
    }


def _obtener_clima_wttrin(now_local: dt.datetime, tipo_edicion: str) -> dict:
    url = f"https://wttr.in/{LAT_MOCHIS},{LON_MOCHIS}?format=j1&lang=es"
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    data = r.json()
    weather_days = data.get("weather") or []
    if not weather_days:
        raise RuntimeError("wttr.in no devolvió pronóstico diario.")

    days_by_date = {d.get("date"): d for d in weather_days if d.get("date")}
    definicion, fecha_minmax, _ = _definicion_tramos(now_local, tipo_edicion)

    tramos = []
    conds = []
    for nombre, fecha_iso, h_ini, h_fin, horario in definicion:
        day = days_by_date.get(fecha_iso) or weather_days[0]
        hourly = day.get("hourly") or []
        slots = [h for h in hourly if h_ini <= int(h.get("time", 0)) // 100 < h_fin]
        if not slots and hourly:
            centro = (h_ini + h_fin) // 2
            slots = [min(hourly, key=lambda h: abs(int(h.get("time", 0)) // 100 - centro))]
        codes = [int(h["weatherCode"]) for h in slots if str(h.get("weatherCode", "")).isdigit()]
        code_rep = max(set(codes), key=codes.count) if codes else None
        desc_es = ((slots[0].get("lang_es") or [{}])[0].get("value") or "").strip() if slots else ""
        cond = WWO_CODIGO.get(code_rep) or desc_es or "Variable"
        conds.append(cond)
        tramos.append({
            "nombre": nombre,
            "horario": horario,
            "temperatura": f"{_avg([float(h['tempC']) for h in slots if h.get('tempC') is not None])} °C",
            "condicion": cond,
            "lluvia": f"{_mx([float(h['chanceofrain']) for h in slots if h.get('chanceofrain') is not None])} %",
            "viento": f"{_avg([float(h['windspeedKmph']) for h in slots if h.get('windspeedKmph') is not None])} km/h",
            "humedad": f"{_avg([float(h['humidity']) for h in slots if h.get('humidity') is not None])} %",
        })

    day_minmax = days_by_date.get(fecha_minmax) or weather_days[0]
    tmin = round(float(day_minmax["mintempC"]))
    tmax = round(float(day_minmax["maxtempC"]))
    cond_general = max(set(conds), key=conds.count) if conds else "Condición variable"
    sufijo = " (referencia para mañana)" if tipo_edicion == "vespertina" else ""
    return {
        "ciudad": "Los Mochis, Sinaloa",
        "autor": "Plorba",
        "resumen": f"{cond_general}, mínima de {tmin} °C y máxima de {tmax} °C{sufijo}.",
        "minima": f"{tmin} °C",
        "maxima": f"{tmax} °C",
        "tramos": tramos,
        "nota": f"Se espera ambiente {cond_general.lower()} en Los Mochis, con valores entre {tmin} °C y {tmax} °C.",
    }


def _obtener_clima_metno(now_local: dt.datetime, tipo_edicion: str) -> dict:
    repo = (os.getenv("GITHUB_REPOSITORY") or "elremate").strip()
    met_headers = {"User-Agent": f"ElRemateBot/1.0 (https://github.com/{repo})"}
    r = requests.get(
        "https://api.met.no/weatherapi/locationforecast/2.0/compact",
        params={"lat": LAT_MOCHIS, "lon": LON_MOCHIS},
        headers=met_headers,
        timeout=20,
    )
    r.raise_for_status()
    series = (r.json().get("properties") or {}).get("timeseries") or []
    if not series:
        raise RuntimeError("MET Norway no devolvió series de tiempo.")

    puntos = []
    for entry in series:
        t_raw = entry.get("time") or ""
        if not t_raw:
            continue
        dt_local = dt.datetime.fromisoformat(t_raw.replace("Z", "+00:00")).astimezone(TZ)
        data = entry.get("data") or {}
        inst = (data.get("instant") or {}).get("details") or {}
        bloque = data.get("next_1_hours") or data.get("next_6_hours") or {}
        sym = ((bloque.get("summary") or {}).get("symbol_code")) or ""
        precip = (bloque.get("details") or {}).get("precipitation_amount")
        puntos.append({
            "date": dt_local.strftime("%Y-%m-%d"),
            "hour": dt_local.hour,
            "temp": inst.get("air_temperature"),
            "hum": inst.get("relative_humidity"),
            "wind_kmh": inst["wind_speed"] * 3.6 if inst.get("wind_speed") is not None else None,
            "cond": _traducir_simbolo_metno(sym),
            "precip_mm": precip,
        })

    definicion, fecha_minmax, _ = _definicion_tramos(now_local, tipo_edicion)
    tramos = []
    conds_all = []
    for nombre, fecha_iso, h_ini, h_fin, horario in definicion:
        slots = [p for p in puntos if p["date"] == fecha_iso and h_ini <= p["hour"] < h_fin]
        if not slots:
            del_dia = [p for p in puntos if p["date"] == fecha_iso] or puntos
            centro = (h_ini + h_fin) // 2
            slots = [min(del_dia, key=lambda p: abs(p["hour"] - centro))]
        cs = [p["cond"] for p in slots if p["cond"]]
        cond = max(set(cs), key=cs.count) if cs else "Variable"
        conds_all.append(cond)
        precs = [p["precip_mm"] for p in slots if p["precip_mm"] is not None]
        lluvia_txt = f"{max(precs):.1f} mm" if precs else "0.0 mm"
        tramos.append({
            "nombre": nombre,
            "horario": horario,
            "temperatura": f"{_avg([p['temp'] for p in slots])} °C",
            "condicion": cond,
            "lluvia": lluvia_txt,
            "viento": f"{_avg([p['wind_kmh'] for p in slots])} km/h",
            "humedad": f"{_avg([p['hum'] for p in slots])} %",
        })

    temps_dia = [p["temp"] for p in puntos if p["date"] == fecha_minmax and p["temp"] is not None]
    if not temps_dia:
        temps_dia = [p["temp"] for p in puntos if p["temp"] is not None]
    tmin = round(min(temps_dia))
    tmax = round(max(temps_dia))
    cond_general = max(set(conds_all), key=conds_all.count) if conds_all else "Condición variable"
    sufijo = " (referencia para mañana)" if tipo_edicion == "vespertina" else ""
    return {
        "ciudad": "Los Mochis, Sinaloa",
        "autor": "Plorba",
        "resumen": f"{cond_general}, mínima de {tmin} °C y máxima de {tmax} °C{sufijo}.",
        "minima": f"{tmin} °C",
        "maxima": f"{tmax} °C",
        "tramos": tramos,
        "nota": f"Se espera ambiente {cond_general.lower()} en Los Mochis, con valores entre {tmin} °C y {tmax} °C.",
    }


def obtener_clima(now_local: dt.datetime, tipo_edicion: str, prev_latest: dict | None = None) -> dict:
    fuentes = [
        ("Open-Meteo", _obtener_clima_open_meteo),
        ("wttr.in", _obtener_clima_wttrin),
        ("MET Norway", _obtener_clima_metno),
    ]
    for nombre, fn in fuentes:
        try:
            res = fn(now_local, tipo_edicion)
            print(f"Clima obtenido vía {nombre}: {res['resumen']}")
            return res
        except Exception as exc:
            print(f"[CLIMA FALLO {nombre}] {exc}")

    prev_clima = (prev_latest or {}).get("clima")
    if isinstance(prev_clima, dict) and prev_clima.get("tramos"):
        print("[CLIMA RESPALDO] Reutilizando último pronóstico válido guardado.")
        return {
            "ciudad": "Los Mochis, Sinaloa",
            "autor": "Plorba",
            "resumen": f"{prev_clima.get('resumen', 'Sin datos nuevos.')} (último reporte disponible)",
            "minima": prev_clima.get("minima", "—"),
            "maxima": prev_clima.get("maxima", "—"),
            "tramos": prev_clima["tramos"],
            "nota": "Los servicios meteorológicos no respondieron al cierre; se conserva el último pronóstico válido para Los Mochis.",
        }

    return {
        "ciudad": "Los Mochis, Sinaloa",
        "autor": "Plorba",
        "resumen": "Pronóstico temporalmente no disponible.",
        "minima": "—",
        "maxima": "—",
        "tramos": [],
        "nota": "Los servicios meteorológicos no estuvieron disponibles en Los Mochis al cierre de esta edición.",
    }


def formatear_clima(clima: dict) -> str:
    lineas = [f"Mínima: {clima['minima']} | Máxima: {clima['maxima']} | Resumen: {clima['resumen']}"]
    for t in clima.get("tramos") or []:
        lineas.append(
            f"- {t['nombre']} ({t['horario']}): {t['temperatura']}, {t['condicion']}, "
            f"lluvia {t['lluvia']}, viento {t['viento']}, humedad {t['humedad']}"
        )
    return "\n".join(lineas)


def intercalar(grupos: list[list[dict]], limite: int) -> list[dict]:
    resultado = []
    max_len = max((len(g) for g in grupos), default=0)
    for i in range(max_len):
        for g in grupos:
            if i < len(g):
                resultado.append(g[i])
                if len(resultado) >= limite:
                    return resultado
    return resultado


def recolectar_feeds() -> dict:
    if not FEEDS_PATH.exists():
        return {"general": [], "deportes": []}
    feeds = json.loads(FEEDS_PATH.read_text(encoding="utf-8"))
    grupos_general = []
    grupos_deportes = []

    for f in feeds:
        if not f.get("activo", True):
            continue
        nombre = f["nombre"]
        categoria = f.get("categoria", "sociedad")
        url = f["url"]
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            if r.status_code != 200:
                print(f"[RSS {r.status_code}] Omitiendo {nombre}")
                continue
            parsed = feedparser.parse(r.content)
            items_feed = []
            for e in (parsed.entries or [])[:8]:
                titulo = limpiar_html(e.get("title", ""), 180)
                resumen = limpiar_html(e.get("summary") or e.get("description") or "", 400)
                fecha = (e.get("published") or e.get("updated") or "").strip()[:28]
                if not titulo:
                    continue
                item = {
                    "fuente": nombre,
                    "categoria": categoria,
                    "fecha": fecha,
                    "titulo": titulo,
                    "resumen": resumen,
                }
                if categoria.startswith("deportes"):
                    texto_busq = f"{titulo} {resumen}".lower()
                    item["prioridad"] = 1 if any(k in texto_busq for k in KEYWORDS_DEPORTES) else 0
                items_feed.append(item)

            if items_feed:
                if categoria.startswith("deportes"):
                    items_feed.sort(key=lambda x: x.get("prioridad", 0), reverse=True)
                    for it in items_feed:
                        it.pop("prioridad", None)
                    grupos_deportes.append(items_feed)
                else:
                    grupos_general.append(items_feed)
        except Exception as exc:
            print(f"[RSS ERROR] {nombre}: {exc}")

    return {
        "general": intercalar(grupos_general, 12),
        "deportes": intercalar(grupos_deportes, 10),
    }


def formatear_titulares(items: list[dict], max_resumen: int = 400) -> str:
    if not items:
        return "(sin titulares disponibles)"
    lineas = []
    for it in items:
        res = (it.get("resumen") or "").strip()
        if len(res) > max_resumen:
            res = res[: max_resumen - 1].rsplit(" ", 1)[0] + "…"
        resumen = f" — {res}" if res else ""
        lineas.append(f"- {it['fuente']} ({it['categoria']}): {it['titulo']}{resumen}")
    return "\n".join(lineas)


def cargar_archivo_actual() -> tuple[dict | None, list[dict]]:
    prev_latest = None
    if LATEST_PATH.exists():
        try:
            prev_latest = json.loads(LATEST_PATH.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"[AVISO] No se pudo leer latest.json previo: {exc}")

    index_list = []
    if INDEX_PATH.exists():
        try:
            loaded = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                index_list = loaded
        except Exception as exc:
            print(f"[AVISO] No se pudo leer index.json previo: {exc}")

    return prev_latest, index_list


def calcular_numero_edicion(prev_latest: dict | None, index_list: list[dict], new_id: str) -> str:
    if prev_latest and prev_latest.get("id") == new_id and prev_latest.get("numeroEdicion"):
        return str(prev_latest["numeroEdicion"])
    max_num = 0
    for item in ([prev_latest] if prev_latest else []) + index_list:
        val = str((item or {}).get("numeroEdicion", ""))
        m = re.search(r"(\d+)", val)
        if m:
            max_num = max(max_num, int(m.group(1)))
    return f"Ed. {max_num + 1:03d}"


def listar_archivos_referenciables(prev_latest: dict | None, index_list: list[dict], new_id: str) -> list[dict]:
    candidatos = []
    vistos = set()

    if prev_latest and prev_latest.get("id") and prev_latest["id"] != new_id:
        pid = prev_latest["id"]
        candidatos.append({
            "id": pid,
            "numeroEdicion": prev_latest.get("numeroEdicion", ""),
            "titulo": (prev_latest.get("apertura") or {}).get("titulo", ""),
            "archivo": f"./data/archivo/{pid}.json",
        })
        vistos.add(pid)

    for entry in index_list:
        eid = entry.get("id")
        if not eid or eid == new_id or eid in vistos:
            continue
        candidatos.append({
            "id": eid,
            "numeroEdicion": entry.get("numeroEdicion", ""),
            "titulo": entry.get("titulo", ""),
            "archivo": f"./data/archivo/{eid}.json",
        })
        vistos.add(eid)
        if len(candidatos) >= 4:
            break

    return candidatos


def construir_proveedores() -> list[dict]:
    grupos = [
        ("GOOGLE", "AI_API_KEY_PRIMARY", "AI_BASE_URL_PRIMARY", "AI_MODEL_PRIMARY"),
        ("OPENROUTER", "AI_API_KEY_OPENROUTER", "AI_BASE_URL_OPENROUTER", "AI_MODEL_OPENROUTER"),
        ("SAMBANOVA", "AI_API_KEY_SAMBANOVA", "AI_BASE_URL_SAMBANOVA", "AI_MODEL_SAMBANOVA"),
    ]
    proveedores = []
    for etiqueta, k_key, k_url, k_models in grupos:
        api_key = (os.getenv(k_key) or "").strip()
        base_url = (os.getenv(k_url) or "").strip().rstrip("/")
        modelos_raw = (os.getenv(k_models) or "").strip()
        if not (api_key and base_url and modelos_raw):
            continue
        if not base_url.endswith("/chat/completions"):
            base_url = base_url + "/chat/completions"
        modelos = [m.strip() for m in modelos_raw.split(",") if m.strip()]
        for idx, model in enumerate(modelos, start=1):
            proveedores.append({
                "nombre": f"{etiqueta}_{idx}",
                "api_key": api_key,
                "url": base_url,
                "model": model,
            })
    return proveedores


def extraer_json(texto: str) -> dict:
    s = (texto or "").strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s, flags=re.IGNORECASE)
        s = re.sub(r"\s*```$", "", s)
    inicio = s.find("{")
    fin = s.rfind("}")
    if inicio == -1 or fin == -1 or fin <= inicio:
        raise ValueError("La respuesta de IA no contiene un objeto JSON válido.")
    return json.loads(s[inicio : fin + 1])


def post_con_limite(url: str, headers: dict, payload: dict, limite_seg: int) -> tuple[int, str]:
    """Ejecuta POST con timeout real de reloj para evitar bloqueos por keep-alive."""
    t0 = time.monotonic()
    read_timeout = max(15, limite_seg)
    with requests.post(url, headers=headers, json=payload, timeout=(10, read_timeout), stream=True) as r:
        partes = []
        for chunk in r.iter_content(chunk_size=None):
            if chunk:
                partes.append(chunk)
            if time.monotonic() - t0 > limite_seg:
                raise TimeoutError(f"Superó el límite total de {limite_seg}s esperando respuesta completa.")
        cuerpo = b"".join(partes).decode("utf-8", errors="replace")
        return r.status_code, cuerpo


def llamar_ia(
    proveedor: dict,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int,
    limite_seg: int,
) -> dict:
    headers = {
        "Authorization": f"Bearer {proveedor['api_key']}",
        "Content-Type": "application/json",
    }
    url_lower = proveedor["url"].lower()
    if "openrouter" in url_lower:
        headers["HTTP-Referer"] = "[https://el-remate.local](https://el-remate.local)"
        headers["X-Title"] = "El remate"

    es_google = "generativelanguage.googleapis.com" in url_lower
    payload_base = {
        "model": proveedor["model"],
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.6,
        "max_tokens": max_tokens,
    }

    if es_google:
        intentos = [
            (True, "low"),
            (False, "low"),
            (True, None),
            (False, None),
        ]
    else:
        intentos = [
            (True, None),
            (False, None),
        ]

    t_inicio_prov = time.monotonic()
    ultimo_error = "No se obtuvo respuesta utilizable del proveedor."
    for usar_json_mode, esfuerzo in intentos:
        restante = limite_seg - (time.monotonic() - t_inicio_prov)
        if restante < 15:
            raise TimeoutError(f"Se agotaron los {limite_seg}s asignados al proveedor.")

        payload = dict(payload_base)
        if usar_json_mode:
            payload["response_format"] = {"type": "json_object"}
        if esfuerzo is not None:
            payload["reasoning_effort"] = esfuerzo

        status_code, cuerpo = post_con_limite(proveedor["url"], headers, payload, int(restante))
        if status_code >= 400:
            detalle = cuerpo.strip().replace("\n", " ")[:400]
            ultimo_error = f"HTTP {status_code}: {detalle}"
            if status_code == 400:
                print(f"[REINTENTO {proveedor['nombre']}] json_mode={usar_json_mode}, effort={esfuerzo} -> {ultimo_error}")
                continue
            raise RuntimeError(ultimo_error)

        data = json.loads(cuerpo)
        if isinstance(data, dict) and data.get("error") and not data.get("choices"):
            raise RuntimeError(f"Error en respuesta: {str(data['error'])[:400]}")

        choice = data["choices"][0]
        finish_reason = choice.get("finish_reason")
        modelo_real = data.get("model")
        extra_m = f", modelo_real: {modelo_real}" if modelo_real and modelo_real != proveedor["model"] else ""
        usage = data.get("usage")
        if isinstance(usage, dict):
            det = usage.get("completion_tokens_details") or {}
            extra_r = (
                f", razonamiento: {det.get('reasoning_tokens')}"
                if isinstance(det, dict) and det.get("reasoning_tokens") is not None
                else ""
            )
            extra_e = f", effort: {esfuerzo}" if esfuerzo is not None else ""
            print(
                f"Tokens {proveedor['nombre']} -> "
                f"entrada: {usage.get('prompt_tokens')}, "
                f"salida: {usage.get('completion_tokens')}{extra_r}{extra_e}, "
                f"total: {usage.get('total_tokens')}, "
                f"fin: {finish_reason}{extra_m}"
            )
        if finish_reason == "length":
            raise RuntimeError("Respuesta cortada por alcanzar max_tokens (finish_reason=length).")
        contenido = (choice.get("message") or {}).get("content") or ""
        return extraer_json(contenido)

    raise RuntimeError(ultimo_error)


def validar_edicion_extensa(raw: dict, tipo_edicion: str) -> tuple[bool, str]:
    if not isinstance(raw, dict):
        return False, "La respuesta no es un objeto JSON."

    ap_p = [p for p in ((raw.get("apertura") or {}).get("parrafos") or []) if str(p).strip()]
    if len(ap_p) < 3:
        return False, f"apertura solo tiene {len(ap_p)} párrafo(s)."

    arts = [
        a for a in ((raw.get("noticias") or {}).get("articulos") or [])
        if isinstance(a, dict) and a.get("titulo")
    ]
    min_arts = 3 if tipo_edicion == "dominical" else 4
    if len(arts) < min_arts:
        return False, f"noticias solo tiene {len(arts)} artículo(s); se esperan {min_arts}."
    for i, a in enumerate(arts, start=1):
        secs = [
            s for s in (a.get("secciones") or [])
            if isinstance(s, dict) and any(str(p).strip() for p in (s.get("parrafos") or []))
        ]
        if len(secs) < 2:
            return False, f"el artículo {i} solo tiene {len(secs)} subsección(es) con texto."

    dep_p = [
        p for p in (((raw.get("deportes") or {}).get("cronica") or {}).get("parrafos") or [])
        if str(p).strip()
    ]
    if len(dep_p) < 3:
        return False, f"deportes.cronica solo tiene {len(dep_p)} párrafo(s)."

    lim = raw.get("limitesConocimiento") or {}
    lim_p = [p for p in (lim.get("parrafos") or []) if str(p).strip()]
    if len(lim_p) < 3:
        return False, f"limitesConocimiento solo tiene {len(lim_p)} párrafo(s)."
    if not (lim.get("puntos") or []):
        return False, "limitesConocimiento no incluye 'puntos'."

    nl_p = [p for p in ((raw.get("notaLigera") or {}).get("parrafos") or []) if str(p).strip()]
    if len(nl_p) < 2:
        return False, f"notaLigera solo tiene {len(nl_p)} párrafo(s)."

    tr = raw.get("trivia") or {}
    if not str(tr.get("pregunta") or "").strip() or not str(tr.get("respuesta") or "").strip():
        return False, "trivia incompleta."

    total_palabras = sum(contar_palabras(p) for p in ap_p + dep_p + lim_p + nl_p)
    for a in arts:
        total_palabras += contar_palabras(a.get("resumen"))
        for s in a.get("secciones") or []:
            if isinstance(s, dict):
                total_palabras += sum(contar_palabras(p) for p in (s.get("parrafos") or []))

    if total_palabras < MIN_PALABRAS:
        return False, f"texto total demasiado corto ({total_palabras} palabras; mínimo {MIN_PALABRAS})."

    return True, f"{total_palabras} palabras"


def construir_prompts(
    tipo_edicion: str,
    numero_edicion: str,
    fecha_larga: str,
    clima: dict,
    noticias_raw: dict,
    referenciables: list[dict],
    iso_week: int,
    tema_limites: tuple[str, str],
) -> tuple[str, str]:
    area_limites, enfoque_limites = tema_limites

    system_prompt = (
        "Eres la mesa editorial de 'El remate', periódico digital en español (tono sobrio, cercano, agudo y de humor seco ocasional). "
        "DEVUELVES SOLO un objeto JSON válido, sin texto adicional.\n"
        "REGLAS:\n"
        "1. Redacta como artículos, crónicas y columnas reales de lectura profunda; prohibido diálogo/guion ('Nombre: texto') y acotaciones ([pausa], [música]).\n"
        "2. Prohibido mencionar ciencia ficción, aliens, espacio, laboratorios o que los nombres son inusuales.\n"
        "3. Firmas únicas: Kragor (portada, sociedad, consumo, nota ligera), Plorba (clima), Vrak (deportes; América, Real Madrid y Brighton), Zibix (ciencia, tecnología, Límites).\n"
        "4. RIGOR FACTUAL: usa solo hechos del titular/resumen; prohibido inventar marcadores, horarios, comunicados, citas textuales, disculpas, sanciones o cifras no dadas. "
        "Para redactar artículos amplios sin inventar datos del hecho, profundiza en el contexto general (histórico, técnico o social), implicaciones y análisis editorial. "
        "Deja deportes.resultados y deportes.proximos en [] si no hay marcador/hora exacta.\n"
        "5. En 'fuente' escribe SOLO el nombre exacto del medio (sin corchetes ni categoría) y procura variar los medios entre artículos. "
        "En clima.nota escribe 'Los Mochis' y no contradigas los tramos.\n"
        "6. En 'notaLigera' haz un ensayo breve o reflexión cultural cotidiana sobre un tema DISTINTO al de las noticias del día (sin repetir conceptos de 'noticias' ni inventar noticias con familias/edades/estadísticas). "
        "En 'limitesConocimiento.cita' usa una idea conceptual sin años ni títulos dudosos. En 'trivia' usa hechos comprobables e independientes de las noticias de esta edición (evita mitos).\n"
        "7. Evita publirreportajes, ofertas o guías de compra. En 'deportes' no des por hechos los rumores ni dupliques un partido (Rayadas = Monterrey Femenil).\n"
        "8. En 'apertura' menciona ÚNICAMENTE temas que tengan artículo propio en 'noticias.articulos' o párrafo en 'deportes.cronica'. "
        "Usa español de México (coma para millares: 25,000, no 25.000) y evita repetir conectores como 'Sin embargo' o 'Mientras tanto'. "
        "Para 'archivo' usa solo rutas exactas de ARCHIVOS_DISPONIBLES; si no, 'seccion' en {#portada,#clima,#noticias,#deportes,#limites,#nota-ligera,#trivia}. "
        "Deja todo 'imagen' en null y cierra cada lista antes de abrir la siguiente clave."
    )

    foco_clima = "esta noche y mañana" if tipo_edicion == "vespertina" else "las próximas horas de hoy"

    if tipo_edicion == "dominical":
        num_art = 3
        parr_lim = 6
        instruccion_tipo = (
            "EDICIÓN DOMINICAL EXTENSA (respeta los largos mínimos, no resumas):\n"
            "- apertura: 4 párrafos desarrollados (85–115 palabras c/u) + apunteEditorial de 2–3 oraciones.\n"
            "- noticias.articulos: exactamente 3 notas amplias variando medios/categorías. Cada nota: resumen (45–60 palabras), "
            "3 subsecciones con 2 párrafos sólidos por subsección (80–110 palabras c/párrafo), remate (1–2 oraciones) y apunteEditorial (2–3 oraciones).\n"
            "- deportes.cronica: 4 párrafos (80–110 palabras c/u) priorizando Liga MX y clubes seguidos + apunteCronista (2–3 oraciones).\n"
            "- limitesConocimiento: ensayo central de 6 párrafos profundos (105–135 palabras c/u), 4 puntos (2–3 oraciones c/u) y preguntasAbiertas con 3 preguntas desarrolladas.\n"
            "- notaLigera: columna extensa de 4 párrafos (80–110 palabras c/u) + apunteEditorial (2–3 oraciones).\n"
            f"- clima.nota: 90–120 palabras enfocadas en {foco_clima} en Los Mochis.\n"
            "- trivia.nota: 2–3 oraciones claras y comprobables."
        )
    else:
        num_art = 4
        parr_lim = 4
        instruccion_tipo = (
            f"EDICIÓN {tipo_edicion.upper()} EXTENSA (respeta los largos mínimos, no entregues notas breves):\n"
            "- apertura: 4 párrafos desarrollados (80–110 palabras c/u) centrados en los temas que SÍ aparecen en noticias y deportes + apunteEditorial de 2–3 oraciones.\n"
            "- noticias.articulos: exactamente 4 notas amplias variando medios y categorías. Cada nota: resumen (45–60 palabras), "
            "3 subsecciones con 2 párrafos sólidos por subsección (80–110 palabras c/párrafo; ~500–650 palabras por artículo), "
            "remate (1–2 oraciones) y apunteEditorial (2–3 oraciones).\n"
            "- deportes.cronica: 4 párrafos (80–110 palabras c/u) priorizando Liga MX y clubes seguidos (América, Real Madrid, Brighton) + apunteCronista (2–3 oraciones).\n"
            "- limitesConocimiento: 4 párrafos sustanciosos (95–130 palabras c/u), 3–4 puntos (2–3 oraciones c/u) y preguntasAbiertas con 3 preguntas desarrolladas.\n"
            "- notaLigera: columna cultural de 4 párrafos (80–110 palabras c/u) + apunteEditorial (2–3 oraciones).\n"
            f"- clima.nota: 90–120 palabras enfocadas en {foco_clima} en Los Mochis.\n"
            "- trivia.nota: 2–3 oraciones claras y comprobables."
        )

    esquema = {
        "apertura": {
            "titulo": "str",
            "bajada": "str (2 oraciones)",
            "parrafos": ["str (80-110 palabras)", "str (80-110 palabras)", "str (80-110 palabras)", "str (80-110 palabras)"],
            "apunteEditorial": {"etiqueta": "Apunte editorial", "texto": "str (2-3 oraciones)", "autor": "Kragor"},
            "relacionado": {"etiqueta": "En este número", "texto": "str", "seccion": "#noticias"},
        },
        "enSeguimiento": [
            {"nota": "Serie semanal:", "titulo": "título corto (máx. 8 palabras)", "seccion": "#limites"},
            {"nota": "str", "titulo": "título corto", "seccion": "#noticias"},
            {"nota": "str", "titulo": "título corto", "seccion": "#deportes"},
        ],
        "clima": {"nota": "str (90-120 palabras)"},
        "noticias": {
            "titulo": "Noticias y artículos",
            "introduccion": "1-2 oraciones",
            "articulos": [
                {
                    "destacado": True,
                    "categoria": "Tecnología|Ciencia|Sociedad|Consumo",
                    "autor": "Zibix|Kragor",
                    "titulo": "str",
                    "resumen": "str (45-60 palabras)",
                    "secciones": [
                        {"subtitulo": "str", "parrafos": ["str (80-110 palabras)", "str (80-110 palabras)"]},
                        {"subtitulo": "str", "parrafos": ["str (80-110 palabras)", "str (80-110 palabras)"]},
                        {"subtitulo": "str", "parrafos": ["str (80-110 palabras)", "str (80-110 palabras)"]},
                    ],
                    "remate": "str (1-2 oraciones)",
                    "apunteEditorial": {"etiqueta": "Opinión", "texto": "str (2-3 oraciones)", "autor": "Zibix|Kragor"},
                    "fuente": "nombre exacto del medio",
                    "relacionado": {"texto": "str", "seccion": "#portada"},
                    "imagen": None,
                }
            ],
            "_nota_cantidad": f"Generar exactamente {num_art} objetos completos con esta misma extensión dentro de 'articulos' (no incluir esta clave '_nota_cantidad').",
        },
        "deportes": {
            "cronica": {
                "titulo": "str",
                "parrafos": ["str (80-110 palabras)", "str (80-110 palabras)", "str (80-110 palabras)", "str (80-110 palabras)"],
            },
            "resultados": [],
            "proximos": [],
            "apunteCronista": {"etiqueta": "Apunte del cronista", "texto": "str (2-3 oraciones)", "autor": "Vrak"},
            "relacionado": {"texto": "str", "seccion": "#portada"},
        },
        "limitesConocimiento": {
            "titulo": "str",
            "subtitulo": "str",
            "parrafos": [f"str ({'105-135' if tipo_edicion == 'dominical' else '95-130'} palabras)" for _ in range(parr_lim)],
            "cita": "str",
            "puntos": [
                {"titulo": "str", "descripcion": "str (2-3 oraciones)"},
                {"titulo": "str", "descripcion": "str (2-3 oraciones)"},
                {"titulo": "str", "descripcion": "str (2-3 oraciones)"},
            ],
            "preguntasAbiertas": {"titulo": "Preguntas abiertas", "texto": "str (3 preguntas desarrolladas)"},
            "relacionado": {"texto": "str", "seccion": "#noticias"},
        },
        "notaLigera": {
            "categoria": "Columna cultural",
            "titulo": "str",
            "parrafos": ["str (80-110 palabras)", "str (80-110 palabras)", "str (80-110 palabras)", "str (80-110 palabras)"],
            "apunteEditorial": {"etiqueta": "Dato al margen", "texto": "str (2-3 oraciones)", "autor": "Kragor"},
        },
        "trivia": {"pregunta": "str", "respuesta": "str", "nota": "str (2-3 oraciones)"},
    }

    archivos_txt = json.dumps(referenciables, ensure_ascii=False) if referenciables else "[]"

    user_prompt = (
        f"FECHA: {fecha_larga} | {tipo_edicion.capitalize()} ({numero_edicion})\n"
        f"{instruccion_tipo}\n\n"
        f"TEMA LÍMITES (Semana {iso_week}): {area_limites} — {enfoque_limites}\n\n"
        f"CLIMA OPEN-METEO:\n{formatear_clima(clima)}\n\n"
        f"ARCHIVOS_DISPONIBLES: {archivos_txt}\n\n"
        f"RSS GENERALES (Formato -> Fuente (categoría): Titular — Resumen):\n{formatear_titulares(noticias_raw['general'], 400)}\n\n"
        f"RSS DEPORTES:\n{formatear_titulares(noticias_raw['deportes'], 400)}\n\n"
        f"Completa todas las secciones del JSON respetando la cantidad de párrafos y palabras indicada:\n"
        f"{json.dumps(esquema, ensure_ascii=False)}"
    )
    return system_prompt, user_prompt


def validar_enlace(obj: dict | None, archivos_validos: set[str], fallback_seccion: str = "#portada") -> dict:
    if not isinstance(obj, dict):
        return {"texto": "Volver a portada", "seccion": fallback_seccion}
    res = {}
    if "etiqueta" in obj and obj["etiqueta"]:
        res["etiqueta"] = str(obj["etiqueta"])
    if "nota" in obj and obj["nota"]:
        res["nota"] = str(obj["nota"])
    res["texto" if "texto" in obj else "titulo"] = str(obj.get("texto") or obj.get("titulo") or "Continuar lectura")
    arch = obj.get("archivo")
    sec = obj.get("seccion")
    if isinstance(arch, str) and arch in archivos_validos:
        res["archivo"] = arch
    elif isinstance(sec, str) and sec in SECCIONES_VALIDAS:
        res["seccion"] = sec
    else:
        res["seccion"] = fallback_seccion
    return res


def ensamblar_edicion(
    raw: dict,
    new_id: str,
    numero_edicion: str,
    tipo_edicion: str,
    fecha_larga: str,
    clima: dict,
    referenciables: list[dict],
    iso_week: int,
) -> dict:
    raw = limpiar_acotaciones(raw)
    archivos_validos = {item["archivo"] for item in referenciables}

    ap = raw.get("apertura") or {}
    apertura = {
        "numeroEdicion": numero_edicion,
        "titulo": str(ap.get("titulo") or "Edición del día"),
        "bajada": str(ap.get("bajada") or ""),
        "autor": "Kragor",
        "imagen": None,
        "parrafos": [str(p) for p in (ap.get("parrafos") or []) if str(p).strip()],
        "apunteEditorial": {
            "etiqueta": "Apunte editorial",
            "texto": str(((ap.get("apunteEditorial") or {}).get("texto")) or ""),
            "autor": "Kragor",
        },
        "relacionado": validar_enlace(ap.get("relacionado"), archivos_validos, "#noticias"),
    }

    seguimiento = []
    for item in (raw.get("enSeguimiento") or [])[:3]:
        if isinstance(item, dict) and item.get("titulo"):
            seg = validar_enlace(item, archivos_validos, "#limites")
            seg.setdefault("nota", "En seguimiento:")
            seguimiento.append(seg)

    cl_ia = raw.get("clima") or {}
    clima_final = {
        "ciudad": "Los Mochis, Sinaloa",
        "autor": "Plorba",
        "resumen": clima["resumen"],
        "minima": clima["minima"],
        "maxima": clima["maxima"],
        "tramos": clima["tramos"],
        "nota": str(cl_ia.get("nota") or clima["nota"]),
    }

    not_ia = raw.get("noticias") or {}
    articulos = []
    for a in not_ia.get("articulos") or []:
        if not isinstance(a, dict) or not a.get("titulo"):
            continue
        autor = a.get("autor") if a.get("autor") in ("Zibix", "Kragor") else "Zibix"
        art = {
            "destacado": len(articulos) == 0,
            "categoria": str(a.get("categoria") or "Actualidad"),
            "autor": autor,
            "titulo": str(a["titulo"]),
            "resumen": str(a.get("resumen") or ""),
            "secciones": [
                {
                    "subtitulo": str(s.get("subtitulo") or ""),
                    "parrafos": [str(p) for p in (s.get("parrafos") or []) if str(p).strip()],
                }
                for s in (a.get("secciones") or [])
                if isinstance(s, dict)
            ],
            "remate": str(a.get("remate") or ""),
            "fuente": str(a.get("fuente") or "Redacción").split("|")[0].strip(" []"),
            "imagen": None,
        }
        if art["destacado"]:
            art["numeroEdicion"] = numero_edicion
        if isinstance(a.get("apunteEditorial"), dict) and a["apunteEditorial"].get("texto"):
            art["apunteEditorial"] = {
                "etiqueta": str(a["apunteEditorial"].get("etiqueta") or "Opinión"),
                "texto": str(a["apunteEditorial"]["texto"]),
                "autor": autor,
            }
        if isinstance(a.get("relacionado"), dict):
            art["relacionado"] = validar_enlace(a["relacionado"], archivos_validos, "#portada")
        articulos.append(art)

    noticias = {
        "titulo": "Noticias y artículos",
        "introduccion": str(not_ia.get("introduccion") or ""),
        "articulos": articulos,
    }

    dep = raw.get("deportes") or {}
    resultados = []
    for r in dep.get("resultados") or []:
        if not isinstance(r, dict):
            continue
        ganador = str(r.get("ganador") or "empate").lower()
        if ganador not in ("local", "visitante", "empate"):
            ganador = "empate"
        resultados.append({
            "competicion": str(r.get("competicion") or ""),
            "estado": str(r.get("estado") or "Final"),
            "equipoLocal": str(r.get("equipoLocal") or ""),
            "marcadorLocal": str(r.get("marcadorLocal") or ""),
            "equipoVisitante": str(r.get("equipoVisitante") or ""),
            "marcadorVisitante": str(r.get("marcadorVisitante") or ""),
            "ganador": ganador,
            "nota": str(r.get("nota") or ""),
        })

    proximos = []
    for p in dep.get("proximos") or []:
        if not isinstance(p, dict):
            continue
        proximos.append({
            "competicion": str(p.get("competicion") or ""),
            "fechaHora": str(p.get("fechaHora") or ""),
            "equipoLocal": str(p.get("equipoLocal") or ""),
            "equipoVisitante": str(p.get("equipoVisitante") or ""),
            "nota": str(p.get("nota") or ""),
        })

    deportes = {
        "titulo": "Deportes",
        "autor": "Vrak",
        "cronica": {
            "titulo": str(((dep.get("cronica") or {}).get("titulo")) or "Crónica deportiva"),
            "parrafos": [str(x) for x in ((dep.get("cronica") or {}).get("parrafos") or []) if str(x).strip()],
        },
        "resultados": resultados,
        "proximos": proximos,
        "apunteCronista": {
            "etiqueta": "Apunte del cronista",
            "texto": str(((dep.get("apunteCronista") or {}).get("texto")) or ""),
            "autor": "Vrak",
        },
    }
    if isinstance(dep.get("relacionado"), dict):
        deportes["relacionado"] = validar_enlace(dep["relacionado"], archivos_validos, "#portada")

    lim = raw.get("limitesConocimiento") or {}
    limites = {
        "serie": "Serie semanal · Límites del Conocimiento",
        "entrega": f"Entrega {iso_week}",
        "titulo": str(lim.get("titulo") or "Límites del conocimiento"),
        "subtitulo": str(lim.get("subtitulo") or ""),
        "autor": "Zibix",
        "imagen": None,
        "parrafos": [str(p) for p in (lim.get("parrafos") or []) if str(p).strip()],
        "cita": str(lim.get("cita") or ""),
        "puntos": [
            {"titulo": str(pt.get("titulo") or ""), "descripcion": str(pt.get("descripcion") or "")}
            for pt in (lim.get("puntos") or [])
            if isinstance(pt, dict) and pt.get("titulo")
        ],
        "preguntasAbiertas": {
            "titulo": "Preguntas abiertas",
            "texto": str(((lim.get("preguntasAbiertas") or {}).get("texto")) or ""),
        },
    }
    if isinstance(lim.get("relacionado"), dict):
        limites["relacionado"] = validar_enlace(lim["relacionado"], archivos_validos, "#noticias")

    nl = raw.get("notaLigera") or {}
    nl_apunte = nl.get("apunteEditorial") or {}
    nl_apunte_texto = str(nl_apunte.get("texto") or "").strip()
    nl_parrafos = []
    for p in nl.get("parrafos") or []:
        s = str(p).strip()
        if not s or s in ("apunteEditorial", ":"):
            continue
        if s.startswith("{") and "etiqueta" in s and "texto" in s:
            if not nl_apunte_texto:
                m = re.search(r"""['"]texto['"]\s*:\s*(['"])(.*?)\1\s*(?:,|})""", s)
                if m:
                    nl_apunte_texto = m.group(2).strip()
            continue
        nl_parrafos.append(s)

    nota_ligera = {
        "categoria": str(nl.get("categoria") or "Columna cultural"),
        "titulo": str(nl.get("titulo") or "Apunte al cierre"),
        "autor": "Kragor",
        "imagen": None,
        "parrafos": nl_parrafos,
        "apunteEditorial": {
            "etiqueta": str(nl_apunte.get("etiqueta") or "Dato al margen"),
            "texto": nl_apunte_texto,
            "autor": "Kragor",
        },
    }

    tr = raw.get("trivia") or {}
    trivia = {
        "pregunta": str(tr.get("pregunta") or ""),
        "respuesta": str(tr.get("respuesta") or ""),
        "nota": str(tr.get("nota") or ""),
    }

    return {
        "id": new_id,
        "numeroEdicion": numero_edicion,
        "tipoEdicion": tipo_edicion.capitalize(),
        "fecha": fecha_larga,
        "apertura": apertura,
        "enSeguimiento": seguimiento,
        "clima": clima_final,
        "noticias": noticias,
        "deportes": deportes,
        "limitesConocimiento": limites,
        "notaLigera": nota_ligera,
        "trivia": trivia,
    }


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

    now_local = dt.datetime.now(TZ)
    tipo_edicion = determinar_tipo_edicion(now_local)
    fecha_iso = now_local.strftime("%Y-%m-%d")
    new_id = f"{fecha_iso}-{tipo_edicion}"
    fecha_corta = f"{now_local.day} de {MESES[now_local.month - 1]} de {now_local.year}"
    fecha_larga = f"{DIAS[now_local.weekday()]}, {fecha_corta}"
    iso_week = now_local.isocalendar()[1]
    tema_limites = TEMAS_LIMITES[iso_week % len(TEMAS_LIMITES)]

    prev_latest, index_list = cargar_archivo_actual()
    numero_edicion = calcular_numero_edicion(prev_latest, index_list, new_id)
    referenciables = listar_archivos_referenciables(prev_latest, index_list, new_id)

    print(f"Generando {new_id} ({numero_edicion}) | Semana {iso_week} -> {tema_limites[0]}")

    proveedores = construir_proveedores()
    if not proveedores:
        print("[ERROR] No hay proveedores configurados (revisa Secrets y Variables en GitHub).", file=sys.stderr)
        sys.exit(1)
    print("Proveedores activos:", ", ".join(f"{p['nombre']} ({p['model']})" for p in proveedores))

    clima = obtener_clima(now_local, tipo_edicion, prev_latest)
    noticias_raw = recolectar_feeds()
    print(f"RSS cargados -> generales: {len(noticias_raw['general'])}, deportes: {len(noticias_raw['deportes'])}")

    system_prompt, user_prompt = construir_prompts(
        tipo_edicion, numero_edicion, fecha_larga, clima,
        noticias_raw, referenciables, iso_week, tema_limites,
    )

    raw_edicion = None
    for p in proveedores:
        t_prov = time.monotonic()
        try:
            print(
                f"Intentando {p['nombre']} ({p['model']}, "
                f"max_tokens={MAX_TOKENS_SALIDA}, limite={MAX_SEGUNDOS_PROVEEDOR}s)..."
            )
            candidato = llamar_ia(p, system_prompt, user_prompt, MAX_TOKENS_SALIDA, MAX_SEGUNDOS_PROVEEDOR)
            ok, detalle = validar_edicion_extensa(candidato, tipo_edicion)
            if not ok:
                print(f"[RECHAZADO {p['nombre']} tras {time.monotonic() - t_prov:.1f}s] {detalle}")
                continue
            raw_edicion = candidato
            print(f"Éxito con {p['nombre']} en {time.monotonic() - t_prov:.1f}s ({detalle}).")
            break
        except Exception as exc:
            print(f"[FALLO {p['nombre']} tras {time.monotonic() - t_prov:.1f}s] {exc}")

    if raw_edicion is None:
        print(
            "Ningún proveedor generó una edición válida en esta pasada. "
            "Se conserva data/latest.json y data/archivo/index.json sin cambios.",
            file=sys.stderr,
        )
        sys.exit(1)

    edicion = ensamblar_edicion(
        raw_edicion, new_id, numero_edicion, tipo_edicion,
        fecha_larga, clima, referenciables, iso_week,
    )

    if prev_latest and prev_latest.get("id") and prev_latest["id"] != new_id:
        prev_id = prev_latest["id"]
        prev_arch_path = ARCHIVE_DIR / f"{prev_id}.json"
        if not prev_arch_path.exists():
            prev_arch_path.write_text(
                json.dumps(prev_latest, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        encontrado = False
        for entry in index_list:
            if entry.get("id") == prev_id:
                entry["archivo"] = f"./data/archivo/{prev_id}.json"
                encontrado = True
        if not encontrado:
            prev_fecha = str(prev_latest.get("fecha") or "")
            if ", " in prev_fecha:
                prev_fecha = prev_fecha.split(", ", 1)[1]
            index_list.insert(0, {
                "id": prev_id,
                "numeroEdicion": prev_latest.get("numeroEdicion", ""),
                "fecha": prev_fecha,
                "tipoEdicion": prev_latest.get("tipoEdicion", ""),
                "titulo": (prev_latest.get("apertura") or {}).get("titulo", ""),
                "archivo": f"./data/archivo/{prev_id}.json",
            })

    index_list = [e for e in index_list if e.get("id") != new_id]
    index_list.insert(0, {
        "id": new_id,
        "numeroEdicion": numero_edicion,
        "fecha": fecha_corta,
        "tipoEdicion": tipo_edicion.capitalize(),
        "titulo": edicion["apertura"]["titulo"],
        "archivo": "./data/latest.json",
    })

    LATEST_PATH.write_text(json.dumps(edicion, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    INDEX_PATH.write_text(json.dumps(index_list, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Publicado en {LATEST_PATH} y actualizado {INDEX_PATH}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[ERROR FATAL] {exc}", file=sys.stderr)
        sys.exit(1)
