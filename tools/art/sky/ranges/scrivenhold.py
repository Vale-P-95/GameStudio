"""Scrivenhold: dark wooded hills around the walls and a torn violet chain under the storm."""

RANGE = {
    "eye": 40.0,
    "layers": [
        {
            "style": "hill", "from": 900, "to": 3000, "size": 1100, "seed": 17, "base": 0,
            "height": [[0, 130], [60, 90], [130, 150], [200, 80], [270, 140], [330, 105]],
            "green": 0.5, "strata": 0.05,
            "trees": {"tall": 24, "space": 13, "kind": "broad", "cover": 0.55, "slope": 1.4},
            "paint": {"rock_dark": "#4A4A64", "rock_light": "#847C84", "green": "#6C7E50",
                      "tree_dark": "#24344A", "tree_light": "#4A6450"},
        },
        {   # Steep country, half wood and half stone.
            "style": "alp", "from": 3600, "to": 9000, "size": 2700, "seed": 29, "base": -250,
            "height": [[0, 1250], [50, 800], [110, 1150], [165, 700], [230, 1200], [300, 900]],
            "green": 0.26, "strata": 0.03,
            "trees": {"tall": 32, "space": 16, "kind": "conifer", "cover": 0.55, "slope": 0.9},
            "paint": {"rock_dark": "#3E4066", "rock_light": "#807C98", "green": "#5E7060",
                      "tree_dark": "#25345A", "tree_light": "#425E68"},
        },
        {
            "style": "alp", "from": 11000, "to": 22000, "size": 6500, "seed": 83, "base": -700,
            "height": [[0, 3600], [70, 2800], [150, 3500], [230, 2700], [300, 3700]],
            "snow": 1500, "snow_slope": 0.40, "strata": 0.008, "green": 0.0,
            "paint": {"rock_dark": "#4C5486", "rock_light": "#7E86B0", "snow": "#E6ECFF"},
        },
    ],
}
