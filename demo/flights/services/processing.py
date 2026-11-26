"""
Sjednocená datová pipeline: `<ORIGIN>_com.csv` -> `<ORIGIN>_form.csv`.

Nahrazuje pětici skriptů PRG/WAW/VIE/BER/BUD_1_0.py (logika vychází z VIE_1_0.py,
která jako jediná správně čte řádky proměnné délky) a zároveň dělá kroky
z chybějící složky DataPreparing/, které jsou v dodaných *_com.csv ještě potřeba:

  filter_csv          -> jen sledované destinace a sledované aerolinky
  fixAirlines         -> sjednocení názvů (EasyJet/easyJet, LOT Polish Airlines, ...)
  splitAircraftColumn -> "A20N (OE-LSV)" -> typ "A20N"
  fixCanceledFlight   -> řádky "FLIGHT CANCELED" -> flown_status = "Flight Canceled"

Řádky zdroje:
  operované (14 polí): date,date,origin,dest,dep,dur,price,airline,flight_no,aircraft,act_dur,dep2,act_dep,arr
  zrušené    (9 polí): date,date,origin,dest,dep,dur,price,airline,FLIGHT CANCELED
  VIE má část řádků se slepenými daty "2025-10-01-2026-01-01" (8 polí) -> rozdělí se.
"""
import csv
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

DESTINATIONS = {"AMS", "BCN", "FCO", "LON"}

# fixAirlines: varianta ve zdroji (lowercase) -> sjednocený název
AIRLINE_ALIASES = {
    "austrian airlines": "Austrian Airlines",
    "british airways":   "British Airways",
    "easyjet":           "EasyJet",
    "klm":               "KLM",
    "lot":               "LOT",
    "lot polish airlines": "LOT",
    "ryanair":           "Ryanair",
    "ryanair uk":        "Ryanair UK",
    "smartwings":        "Smartwings",
    "smartwins":         "Smartwings",
    "vueling":           "Vueling",
    "vueling airlines":  "Vueling",
    "wizz air":          "Wizz Air",
    "wizz air uk":       "Wizz Air UK",
    "wizz air malta":    "Wizz Air Malta",
}

# Pro emisní lookup se dceřiné značky mapují na mateřskou aerolinku (jako ve VIE_1_0.py)
EMISSION_AIRLINE_KEY = {
    "Wizz Air UK":    "wizz air",
    "Wizz Air Malta": "wizz air",
}

FORM_COLUMNS = [
    "search_date", "flight_date", "origin", "destination", "departure_time",
    "duration", "price", "airline_details", "flown_status", "Est. Fuel (kg)",
    "Est. CO2 (kg)", "AVG CO2 (kg/hr)", "aircraft", "emissions_per_seat (AVG)",
]

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_MERGED_DATES_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(\d{4}-\d{2}-\d{2})$")
_AIRCRAFT_RE = re.compile(r"^[A-Z0-9]{3,4}$")
_DURATION_RE = re.compile(r"^\s*(?:(\d+)\s*h)?\s*(?:(\d+)\s*min)?\s*$")


@dataclass
class ProcessReport:
    origin: str
    rows_in: int = 0
    rows_out: int = 0
    canceled: int = 0
    with_emissions: int = 0
    dropped: Counter = field(default_factory=Counter)

    def summary(self):
        dropped = ", ".join(f"{k}={v}" for k, v in self.dropped.most_common() if v) or "-"
        return (f"{self.origin}: {self.rows_in} vstup -> {self.rows_out} výstup "
                f"(zrušené {self.canceled}, s emisemi {self.with_emissions}); vyřazeno: {dropped}")


def parse_duration(value):
    m = _DURATION_RE.match(str(value or ""))
    if not m or not any(m.groups()):
        return np.nan
    return int(m.group(1) or 0) + int(m.group(2) or 0) / 60.0


def build_emission_lookup(factors):
    """factors: iterable dictů {airline, aircraft, fuel, co2, seats}."""
    df = pd.DataFrame(list(factors))
    if df.empty:
        return {}, {}
    df["key"] = df["airline"].str.lower()
    lookup = {(r.key, r.aircraft): {"fuel": r.fuel, "co2": r.co2, "seats": r.seats}
              for r in df.itertuples()}
    airline_avg = df.groupby("key")[["fuel", "co2", "seats"]].mean().to_dict("index")
    return lookup, airline_avg


def _read_rows(path, origin, report):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for raw in csv.reader(fh):
            report.rows_in += 1
            if raw and _MERGED_DATES_RE.match(raw[0]):
                a, b = _MERGED_DATES_RE.match(raw[0]).groups()
                raw = [a, b] + raw[1:]
            if len(raw) not in (9, 14):
                report.dropped["chybný formát řádku"] += 1
                continue
            if not (_DATE_RE.match(raw[0]) and _DATE_RE.match(raw[1])):
                report.dropped["neplatné datum"] += 1
                continue
            if raw[2] != origin:
                report.dropped["jiné výchozí letiště"] += 1
                continue
            if raw[3] not in DESTINATIONS:
                report.dropped["nesledovaná destinace"] += 1
                continue
            airline = AIRLINE_ALIASES.get(raw[7].strip(" .").lower())
            if airline is None:
                report.dropped["nesledovaná aerolinka / kód prodejce"] += 1
                continue

            canceled = len(raw) == 9 or "CANCEL" in raw[8].upper()
            aircraft = ""
            flight_number = ""
            if not canceled:
                flight_number = raw[8].strip()
                aircraft = raw[9].split("(")[0].strip()
                if not _AIRCRAFT_RE.match(aircraft):
                    aircraft = ""
            yield {
                "search_date": raw[0],
                "flight_date": raw[1],
                "origin": raw[2],
                "destination": raw[3],
                "departure_time": raw[4].strip(),
                "duration": raw[5].strip(),
                "price": raw[6],
                "airline_details": airline,
                "flight_number": flight_number,
                "aircraft": aircraft,
                "canceled": canceled,
            }


def process_origin(origin, com_path, factors):
    """Vrátí (DataFrame ve formátu _form.csv + flight_number, ProcessReport)."""
    report = ProcessReport(origin)
    df = pd.DataFrame(_read_rows(com_path, origin, report))
    if df.empty:
        return pd.DataFrame(columns=FORM_COLUMNS), report

    df["price"] = pd.to_numeric(df["price"].str.replace(r"[^\d.]", "", regex=True), errors="coerce")
    bad_price = df["price"].isna()
    report.dropped["neplatná cena"] += int(bad_price.sum())
    df = df[~bad_price].copy()

    lookup, airline_avg = build_emission_lookup(factors)

    def emission(row):
        if row.canceled:
            return (np.nan, np.nan, np.nan)
        key = EMISSION_AIRLINE_KEY.get(row.airline_details, row.airline_details.lower())
        hit = lookup.get((key, row.aircraft)) or airline_avg.get(key)
        if not hit:
            return (np.nan, np.nan, np.nan)
        return (hit["fuel"], hit["co2"], hit["seats"])

    em = pd.DataFrame([emission(r) for r in df.itertuples()],
                      columns=["fuel", "co2", "seats"], index=df.index)
    hours = df["duration"].map(parse_duration)

    df["Est. Fuel (kg)"] = (em["fuel"] * hours).round(4)
    df["Est. CO2 (kg)"] = (em["co2"] * hours).round(4)
    df["AVG CO2 (kg/hr)"] = em["co2"]
    df["emissions_per_seat (AVG)"] = (em["co2"] / em["seats"]).round(4)
    df["flown_status"] = np.where(df["canceled"], "Flight Canceled", "Operated")

    report.rows_out = len(df)
    report.canceled = int(df["canceled"].sum())
    report.with_emissions = int(df["AVG CO2 (kg/hr)"].notna().sum())
    return df[FORM_COLUMNS + ["flight_number"]].reset_index(drop=True), report


def write_form_csv(df, path):
    """Zapíše _form.csv (oddělovač ';'). Zrušené lety mají v AVG CO2 text 'Flight Canceled'
    stejně jako výstup původních *_1_0.py skriptů."""
    out = df[FORM_COLUMNS].copy()
    avg = out["AVG CO2 (kg/hr)"].astype(object)
    avg[out["flown_status"] == "Flight Canceled"] = "Flight Canceled"
    out["AVG CO2 (kg/hr)"] = avg
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(path, index=False, sep=";")
