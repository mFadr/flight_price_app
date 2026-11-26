# Výchozí emisní tabulka převzatá z *_1_0.py (počty míst z airlineTable.txt).
# Při migraci se nahraje do modelu EmissionFactor; dál se edituje v Django adminu.
EMISSION_DATA = [
    # Austrian Airlines
    {'airline': 'Austrian Airlines', 'aircraft': 'A20N', 'engine': 'PW1100G-JM', 'fuel': 2050, 'co2': 6478, 'seats': 180},
    {'airline': 'Austrian Airlines', 'aircraft': 'A320', 'engine': 'CFM56-5B',   'fuel': 2520, 'co2': 7963, 'seats': 174},
    {'airline': 'Austrian Airlines', 'aircraft': 'A321', 'engine': 'CFM56-5B',   'fuel': 2900, 'co2': 9164, 'seats': 206},
    {'airline': 'Austrian Airlines', 'aircraft': 'E195', 'engine': 'CF34-10E',   'fuel': 2250, 'co2': 7110, 'seats': 120},
    # British Airways
    {'airline': 'British Airways',   'aircraft': 'A319', 'engine': 'V2500-A5',   'fuel': 2231, 'co2': 7050, 'seats': 143},
    {'airline': 'British Airways',   'aircraft': 'A320', 'engine': 'V2500-A5',   'fuel': 2444, 'co2': 7723, 'seats': 180},
    # Easyjet
    {'airline': 'Easyjet',           'aircraft': 'A20N', 'engine': 'LEAP-1A',    'fuel': 2080, 'co2': 6573, 'seats': 186},
    {'airline': 'Easyjet',           'aircraft': 'A21N', 'engine': 'LEAP-1A',    'fuel': 2400, 'co2': 7584, 'seats': 235},
    {'airline': 'Easyjet',           'aircraft': 'A319', 'engine': 'CFM56-5B',   'fuel': 2300, 'co2': 7268, 'seats': 156},
    {'airline': 'Easyjet',           'aircraft': 'A320', 'engine': 'CFM56-5B',   'fuel': 2520, 'co2': 7963, 'seats': 180},
    # KLM
    {'airline': 'KLM',               'aircraft': 'A21N', 'engine': 'LEAP-1A',    'fuel': 2400, 'co2': 7584, 'seats': 227},
    {'airline': 'KLM',               'aircraft': 'B737', 'engine': 'CFM56-7B',   'fuel': 2420, 'co2': 7647, 'seats': 142},
    {'airline': 'KLM',               'aircraft': 'B738', 'engine': 'CFM56-7B',   'fuel': 2530, 'co2': 7995, 'seats': 186},
    {'airline': 'KLM',               'aircraft': 'B739', 'engine': 'CFM56-7B',   'fuel': 2650, 'co2': 8374, 'seats': 188},
    {'airline': 'KLM',               'aircraft': 'E190', 'engine': 'CF34-10E',   'fuel': 2080, 'co2': 6573, 'seats': 100},
    {'airline': 'KLM',               'aircraft': 'E295', 'engine': 'PW1900G',    'fuel': 2240, 'co2': 7078, 'seats': 136},
    {'airline': 'KLM',               'aircraft': 'E75L', 'engine': 'CF34-8E',    'fuel': 1940, 'co2': 6130, 'seats':  88},
    # LOT
    {'airline': 'LOT',               'aircraft': 'B38M', 'engine': 'LEAP-1B',    'fuel': 2015, 'co2': 6367, 'seats': 189},
    {'airline': 'LOT',               'aircraft': 'B738', 'engine': 'CFM56-7B',   'fuel': 2530, 'co2': 7995, 'seats': 186},
    {'airline': 'LOT',               'aircraft': 'E170', 'engine': 'CF34-8E',    'fuel': 1760, 'co2': 5562, 'seats': 176},
    {'airline': 'LOT',               'aircraft': 'E190', 'engine': 'CF34-10E',   'fuel': 2080, 'co2': 6573, 'seats': 106},
    {'airline': 'LOT',               'aircraft': 'E195', 'engine': 'CF34-10E',   'fuel': 2250, 'co2': 7110, 'seats': 118},
    {'airline': 'LOT',               'aircraft': 'E295', 'engine': 'PW1900G',    'fuel': 2240, 'co2': 7078, 'seats': 136},
    {'airline': 'LOT',               'aircraft': 'E75S', 'engine': 'CF34-8E',    'fuel': 1910, 'co2': 6036, 'seats':  82},
    # Ryanair
    {'airline': 'Ryanair',           'aircraft': 'A320', 'engine': 'CFM56-5B',   'fuel': 2520, 'co2': 7963, 'seats': 180},
    {'airline': 'Ryanair',           'aircraft': 'B38M', 'engine': 'LEAP-1B',    'fuel': 2015, 'co2': 6367, 'seats': 197},
    {'airline': 'Ryanair',           'aircraft': 'B738', 'engine': 'CFM56-7B',   'fuel': 2530, 'co2': 7995, 'seats': 189},
    # Ryanair UK
    {'airline': 'Ryanair UK',        'aircraft': 'B38M', 'engine': 'LEAP-1B',    'fuel': 2015, 'co2': 6367, 'seats': 197},
    # Smartwings
    {'airline': 'Smartwings',        'aircraft': 'B38M', 'engine': 'LEAP-1B',    'fuel': 2015, 'co2': 6367, 'seats': 189},
    {'airline': 'Smartwings',        'aircraft': 'B738', 'engine': 'CFM56-7B',   'fuel': 2530, 'co2': 7995, 'seats': 189},
    {'airline': 'Smartwings',        'aircraft': 'B739', 'engine': 'CFM56-7B',   'fuel': 2650, 'co2': 8374, 'seats': 212},
    {'airline': 'Smartwings',        'aircraft': 'BCS3', 'engine': 'PW1500G',    'fuel': 1850, 'co2': 5846, 'seats': 149},
    # Vueling
    {'airline': 'Vueling',           'aircraft': 'A20N', 'engine': 'PW1100G-JM', 'fuel': 2050, 'co2': 6478, 'seats': 186},
    {'airline': 'Vueling',           'aircraft': 'A21N', 'engine': 'PW1100G-JM', 'fuel': 2380, 'co2': 7521, 'seats': 236},
    {'airline': 'Vueling',           'aircraft': 'A319', 'engine': 'CFM56-5B',   'fuel': 2300, 'co2': 7268, 'seats': 144},
    {'airline': 'Vueling',           'aircraft': 'A320', 'engine': 'CFM56-5B',   'fuel': 2520, 'co2': 7963, 'seats': 180},
    {'airline': 'Vueling',           'aircraft': 'A321', 'engine': 'V2500-A5',   'fuel': 2813, 'co2': 8889, 'seats': 220},
    # Wizz Air
    {'airline': 'Wizz Air',          'aircraft': 'A21N', 'engine': 'PW1100G-JM', 'fuel': 2380, 'co2': 7521, 'seats': 239},
    {'airline': 'Wizz Air',          'aircraft': 'A321', 'engine': 'V2500-A5',   'fuel': 2813, 'co2': 8889, 'seats': 230},
]
