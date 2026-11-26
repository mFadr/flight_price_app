# Flight Analytics Platform — Django

Django projekt (založený na `demo/`), který obsahuje původní Dash vizualizační moduly
z `!modules_to_add` a data z `!database_to_include`.

## Spuštění (Windows, PowerShell)

```powershell
cd E:\C-project\flight_price_app
.\.venv\Scripts\Activate.ps1
pip install -r demo\requirements.txt      # už nainstalováno

cd demo
python manage.py migrate                  # DB + emisní tabulka (39 kombinací)
python manage.py setup_data               # COM -> FORM csv + DB + Gini (~1,5 min)
python manage.py createsuperuser          # přístup do /admin/
python manage.py runserver
```

| URL | Obsah |
|-----|-------|
| http://127.0.0.1:8000/ | hlavní dashboard (KPI, Traffic Analytics, manuál) |
| http://127.0.0.1:8000/offers, /january, /emission, /sankey, /gini, /info | moduly (přesměrují na `/dash/...`) |
| http://127.0.0.1:8000/admin/ | Django admin — záznamy letů, emisní faktory, Gini, návštěvnost |

Start serveru trvá několik sekund, protože Dash moduly při importu načítají všech 5 `_form.csv`.

## Struktura

```
demo/
├── manage.py
├── demo/                 settings, urls, wsgi (wsgi připojuje Dash pod /dash)
├── flights/              Django app
│   ├── models.py         FlightRecord, EmissionFactor, GiniResult, PageVisit
│   ├── services/processing.py   pipeline COM -> FORM (nahrazuje *_1_0.py + DataPreparing)
│   ├── management/commands/     build_forms, compute_gini, setup_data
│   ├── views.py, templates/, static/   hlavní dashboard
│   └── admin.py
├── dash_apps/            původní Dash moduly + app_instance.py, router.py, config.py
└── data/
    ├── COM/              vstupní *_com.csv (kopie z !database_to_include)
    ├── FORM/             generované *_form.csv (čtou je Dash moduly)
    └── gini_results.csv
```

## Příkazy

* `python manage.py build_forms [PRG WAW ...] [--no-db]` — vyčistí a obohatí `_com.csv`, zapíše `_form.csv` a nahraje do DB.
  Po úpravě emisních faktorů v adminu stačí spustit znovu.
* `python manage.py compute_gini [--verbose-output]` — spustí `gini.py`, uloží `data/gini_results.csv` a výsledky do DB.
* `python manage.py setup_data` — obojí.

## Čištění dat (build_forms)

Dodaná `_com.csv` ještě neprošla kroky z `DataPreparing/` (složka nebyla dodána), proto je pipeline dělá sama:

* jen destinace AMS, BCN, FCO, LON a výchozí letiště odpovídající souboru,
* jen sledované aerolinky; jiné aerolinky (SKY express, SAS, Aegean, …) a kódy prodejců (`skyp`, `gtus`, `wizz`, …) se vyřadí,
* sjednocení názvů (`easyJet`/`Easyjet` → `EasyJet`, `LOT Polish Airlines` → `LOT`, `Smartwins` → `Smartwings`),
* oprava slepených dat ve VIE (`2025-10-01-2026-01-01`),
* typ letadla z `A20N (OE-LSV)` → `A20N`,
* zrušené lety: `flown_status = Flight Canceled`, bez emisí,
* emise: lookup aerolinka+typ; neznámý typ → průměr aerolinky (logika z VIE_1_0.py).

## Úpravy původních modulů

* `config.py` — cesty míří do `demo/data` (lze přepsat `LOCAL_DATA_PATH`), doplněny BER/BUD do `COM_PATHS`.
* `app_instance.py` (chyběl) — sdílená Dash instance s prefixem `/dash/`.
* `router.py` — náhrada routingu z `main_page.py`; hlavní stránku nově vykresluje Django.
* `vizualizationFlightOffers.py` — doplněny chybějící přepínače `filter-date-mode` a `filter-agg`
  (callback je vyžadoval, bez nich se graf nevykreslil).
