"""Cedar Deep: the walls of the valley, covered with giant cedars rank over rank into the mist."""

RANGE = {
    "eye": 30.0,
    "layers": [
        {
            "style": "hill", "from": 600, "to": 2400, "size": 900, "seed": 9, "base": 0,
            "height": [[0, 260], [50, 330], [100, 380], [150, 240], [180, 120], [215, 260],
                       [265, 390], [320, 340]],
            "green": 0.3, "strata": 0.05,
            "trees": {"tall": 74, "space": 25, "kind": "conifer", "cover": 0.70, "slope": 3.0},
            "paint": {"rock_dark": "#3C3450", "rock_light": "#7E6258", "green": "#46603C",
                      "tree_dark": "#14302E", "tree_light": "#3A6248"},
        },
        {
            "style": "alp", "from": 2900, "to": 8000, "size": 2600, "seed": 38, "base": -200,
            "height": [[0, 1500], [70, 1250], [140, 900], [180, 600], [230, 1050], [300, 1400]],
            "green": 0.4, "strata": 0.03,
            "trees": {"tall": 60, "space": 26, "kind": "conifer", "cover": 0.7, "slope": 2.0},
            "paint": {"rock_dark": "#443E5E", "rock_light": "#7C7080", "green": "#4C6A54",
                      "tree_dark": "#1E3C44", "tree_light": "#3C665C"},
        },
        {
            "style": "alp", "from": 9500, "to": 18000, "size": 5200, "seed": 66, "base": -500,
            "height": [[0, 3200], [90, 2500], [180, 1700], [270, 2800]],
            "snow": 1700, "green": 0.3, "strata": 0.01,
            "paint": {"rock_dark": "#4C5478", "rock_light": "#7880A0", "green": "#566E80",
                      "snow": "#EEF2FF"},
        },
    ],
}
