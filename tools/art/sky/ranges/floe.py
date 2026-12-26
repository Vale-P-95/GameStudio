"""Floe: snowy teeth inland and a far white coast over the sea (the bergs are models)."""

RANGE = {
    "eye": 22.0,
    "layers": [
        {   # Black rock and snow: the mountains that close the coast to the east.
            "style": "alp", "from": 1100, "to": 5600, "size": 1700, "seed": 33, "base": -40,
            "height": [[345, 0], [5, 260], [30, 620], [70, 760], [110, 690], [150, 700],
                       [178, 320], [200, 0], [270, 0]],
            "snow": 90, "snow_slope": 0.34, "strata": 0.05, "green": 0.0,
            "paint": {"rock_dark": "#363C58", "rock_light": "#8A7E82", "snow": "#F4F8FF"},
        },
        {   # The far white coast, all around.
            "style": "alp", "from": 8000, "to": 20000, "size": 5200, "seed": 71, "base": -350,
            "height": [[0, 2300], [60, 2800], [120, 2500], [190, 1700], [240, 1250], [290, 1500],
                       [330, 2100]],
            "snow": -50, "snow_slope": 0.52, "strata": 0.01, "green": 0.0,
            "paint": {"rock_dark": "#4E628C", "rock_light": "#8494B4", "snow": "#F8FBFF"},
        },
    ],
}
