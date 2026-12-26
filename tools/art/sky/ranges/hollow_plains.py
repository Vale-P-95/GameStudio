"""Hollow Plains: flat-topped mesas past the first ones (HorizonRing has those and the tower)."""

RANGE = {
    "eye": 45.0,
    "layers": [
        {   # Second line of mesas, lower and wider than the ones that stand as meshes.
            "style": "mesa", "from": 3300, "to": 9500, "size": 2300, "seed": 12, "base": 0,
            "height": [[0, 330], [35, 250], [70, 390], [120, 300], [165, 210], [205, 380],
                       [250, 300], [300, 400], [335, 260]],
            "mesa_share": 0.19, "beds": 4, "top_rough": 14, "strata": 0.07, "green": 0.05,
            "paint": {"rock_dark": "#7C5A60", "rock_light": "#D2A478", "green": "#B49A58"},
        },
        {   # The edge of the tableland, pale in the dust.
            "style": "mesa", "from": 11000, "to": 24000, "size": 8000, "seed": 44, "base": -30,
            "height": [[0, 900], [80, 700], [150, 980], [240, 760], [310, 1000]],
            "mesa_share": 0.10, "beds": 3, "top_rough": 40, "strata": 0.02, "green": 0.0,
            "paint": {"rock_dark": "#8A7888", "rock_light": "#C8AC94", "green": "#B8A47C"},
        },
    ],
}
