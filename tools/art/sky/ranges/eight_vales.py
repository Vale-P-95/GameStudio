"""Eight Vales: rings of snowy peaks over the sea of clouds, bluer the farther they stand."""

ROCK = {"rock_dark": "#2E3450", "rock_light": "#8E8C98", "green": "#5E8050",
        "tree_dark": "#1D3B36", "tree_light": "#3F6A48", "snow": "#F6F9FF"}
FARTHER = {"rock_dark": "#4A5674", "rock_light": "#8E9AB4", "green": "#6C8A80", "snow": "#FFFFFF"}

RANGE = {
    # Height of the eye over the zero of the layers (m).
    "eye": 260.0,
    # The vale stands among them: the picture has to reach 33 degrees.
    "rows": 800,
    "layers": [
        {   # The first ring: wooded shoulders and bare teeth, broken by passes.
            "style": "alp", "from": 1700, "to": 6200, "size": 1650, "seed": 4, "base": -400,
            # Height of the crest by bearing (degrees from north, clockwise).
            "height": [[0, 1900], [18, 1300], [40, 1800], [80, 1400], [120, 2000], [165, 1250],
                       [215, 1800], [260, 1400], [310, 2000], [340, 1500]],
            "snow": 430, "snow_slope": 0.50, "strata": 0.03, "green": 0.20,
            "trees": {"tall": 26, "space": 13, "kind": "conifer", "cover": 0.62, "slope": 1.1},
            "paint": ROCK,
        },
        {   # The high chain behind, all snow and blue stone, with the peaks the vale looks at.
            "style": "alp", "from": 6000, "to": 17000, "size": 5200, "seed": 21, "base": -700,
            "height": [[0, 4600], [60, 3900], [130, 4800], [200, 3800], [280, 4900]],
            "snow": 700, "snow_slope": 0.55, "strata": 0.012, "green": 0.0,
            "peaks": [{"at": 4, "far": 9500, "height": 6000, "radius": 3600, "sharp": 1.25},
                      {"at": 21, "far": 11500, "height": 5600, "radius": 3400, "sharp": 1.4},
                      {"at": 228, "far": 10500, "height": 6200, "radius": 3700, "sharp": 1.3}],
            "paint": FARTHER,
        },
    ],
}
