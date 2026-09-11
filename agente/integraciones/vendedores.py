"""Asignación de leads a vendedores (round robin) desde una planilla de Google Sheets.

La planilla se comparte como "cualquiera con el enlace puede ver" y se lee como CSV
(`.../export?format=csv`). Columnas esperadas:

    Vendedor, Kommo_User_ID, Disponible, Lun, Mar, Mie, Jue, Vie, Sab, Dom

- `Disponible` truthy (SI/X/1/TRUE) → el vendedor participa.
- Cada columna de día truthy → recibe leads ese día de la semana.
- Un lead se asigna (round robin) SOLO entre los vendedores disponibles HOY.

Config (.env): VENDEDORES_CSV_URL = enlace CSV de la planilla.
Si la URL no está o falla la lectura, se devuelve None y el lead se crea sin forzar
responsable (comportamiento anterior). Nunca rompe la creación del lead.
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import time
from datetime import datetime

import httpx

try:
    from zoneinfo import ZoneInfo
    _TZ = ZoneInfo("America/Santiago")
except Exception:  # noqa: BLE001
    _TZ = None

_DIAS = ["Lun", "Mar", "Mie", "Jue", "Vie", "Sab", "Dom"]  # weekday(): Lun=0 .. Dom=6
_TRUTHY = {"si", "sí", "s", "x", "1", "true", "verdadero", "yes"}

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_ESTADO_RR = os.path.join(_BASE_DIR, "asignacion_rr.json")

_cache: dict = {"ts": 0.0, "filas": None}
_CACHE_SEG = 60


def _truthy(v: str) -> bool:
    return (v or "").strip().lower() in _TRUTHY


def _dia_hoy() -> str:
    ahora = datetime.now(_TZ) if _TZ else datetime.now()
    return _DIAS[ahora.weekday()]


_VIERNES_CORTE_HORA = 17  # viernes 17:00: arranca la cobertura del vendedor del sábado
_SABADO_CORTE_HORA = 16   # sábado 16:00: termina esa cobertura; pasa a la distribución del domingo


def _columna_efectiva() -> str:
    """Columna de día a usar para la asignación.

    - **Viernes 17:00 → Sábado 16:00:** los leads van al vendedor de la columna **Sab**.
    - **Sábado 16:00 → fin del Domingo:** se usa la distribución de la columna **Dom**.
    - El resto del tiempo se usa la columna del día actual.
    """
    ahora = datetime.now(_TZ) if _TZ else datetime.now()
    wd, hora = ahora.weekday(), ahora.hour  # Lun=0 .. Vie=4, Sab=5, Dom=6
    if (wd == 4 and hora >= _VIERNES_CORTE_HORA) or (wd == 5 and hora < _SABADO_CORTE_HORA):
        return "Sab"
    if (wd == 5 and hora >= _SABADO_CORTE_HORA) or wd == 6:
        return "Dom"
    return _DIAS[wd]


def _csv_url(url: str) -> str:
    """Normaliza cualquier enlace de Google Sheets al formato de exportación CSV.

    Acepta tanto el enlace de edición (`.../edit?gid=123`) como el de exportación, y arma
    `.../export?format=csv&gid=123`. Así funciona pegues la que pegues.
    """
    url = url.strip()
    if "docs.google.com/spreadsheets" not in url:
        return url  # otra fuente (CSV directo, etc.): usar tal cual
    if "/export" in url and "format=csv" in url:
        return url
    m = re.search(r"/spreadsheets/d/([a-zA-Z0-9\-_]+)", url)
    if not m:
        return url
    sid = m.group(1)
    g = re.search(r"[?&#]gid=(\d+)", url)
    gid = g.group(1) if g else "0"
    return f"https://docs.google.com/spreadsheets/d/{sid}/export?format=csv&gid={gid}"


def _leer_planilla() -> list[dict]:
    """Descarga y parsea la planilla (con caché corto). Devuelve filas como dicts."""
    url = (os.getenv("VENDEDORES_CSV_URL") or "").strip()
    if not url:
        return []
    if _cache["filas"] is not None and (time.time() - _cache["ts"]) < _CACHE_SEG:
        return _cache["filas"]
    r = httpx.get(_csv_url(url), timeout=15, follow_redirects=True)
    r.raise_for_status()
    # Salvavidas: si Google devolvió HTML (p. ej. una URL mal formada), no lo parsees como CSV.
    if "<html" in r.text[:400].lower() or r.text.lstrip().startswith("<!"):
        raise ValueError("La URL no devuelve CSV (parece HTML). Revisa VENDEDORES_CSV_URL.")
    filas = list(csv.DictReader(io.StringIO(r.text)))
    _cache["filas"] = filas
    _cache["ts"] = time.time()
    return filas


def elegibles_hoy() -> list[dict]:
    """Vendedores elegibles ahora: Disponible truthy, columna del día efectivo truthy y con
    Kommo_User_ID. La columna efectiva aplica la ventana de fin de semana (ver _columna_efectiva)."""
    dia = _columna_efectiva()
    out = []
    for fila in _leer_planilla():
        uid = (fila.get("Kommo_User_ID") or "").strip()
        if not uid.isdigit():
            continue
        if not _truthy(fila.get("Disponible", "")):
            continue
        if not _truthy(fila.get(dia, "")):
            continue
        out.append({
            "id": int(uid),
            "nombre": (fila.get("Vendedor") or "").strip(),
            "telefono": (fila.get("Telefono") or fila.get("Teléfono") or "").strip(),
        })
    # Orden estable por id, para que el round robin sea consistente.
    out.sort(key=lambda v: v["id"])
    return out


def siguiente_vendedor() -> dict | None:
    """Devuelve el próximo vendedor (round robin) entre los elegibles hoy, o None."""
    try:
        elegibles = elegibles_hoy()
    except Exception as e:  # noqa: BLE001
        print(f"[vendedores] no se pudo leer la planilla: {type(e).__name__}: {e}")
        return None
    if not elegibles:
        return None
    # Contador persistido (best-effort). En Render el disco se reinicia por deploy: aceptable.
    idx = 0
    try:
        with open(_ESTADO_RR) as f:
            idx = int(json.load(f).get("idx", 0))
    except Exception:  # noqa: BLE001
        idx = 0
    elegido = elegibles[idx % len(elegibles)]
    try:
        with open(_ESTADO_RR, "w") as f:
            json.dump({"idx": idx + 1}, f)
    except Exception:  # noqa: BLE001
        pass
    return elegido
