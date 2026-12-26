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
            "height": [[0, 1700], [11, 700], [20, 450], [30, 700], [40, 1700], [80, 1400], [120, 2000], [165, 1250],
                       [215, 1800], [260, 1400], [310, 2000], [340, 1500]],
            "snow": 430, "snow_slope": 0.80, "strata": 0.03, "green": 0.20,
            "trees": {"tall": 26, "space": 13, "kind": "conifer", "cover": 0.62, "slope": 1.1},
            "paint": ROCK,
        },
        {   # The high chain behind, all snow and blue stone, with the peaks the vale looks at.
            "style": "alp", "from": 6000, "to": 17000, "size": 5200, "seed": 21, "base": -700,
            "height": [[0, 3000], [12, 1800], [28, 1800], [38, 3700], [75, 3800], [130, 4800], [200, 3800], [280, 4900], [335, 4200]],
            "snow": 600, "snow_slope": 1.15, "strata": 0.012, "green": 0.0,
            # Seen from the stairs (plate 06) the sky beside the village spans 17 to 28 degrees: there the
            # chain drops and the peaks stand small and apart. From 32 on it rises again, for the rice fields.
            "peaks": [{"at": 356, "far": 9500, "height": 6000, "radius": 2700, "sharp": 1.35},
                      {"at": 7, "far": 11000, "height": 4900, "radius": 2200, "sharp": 1.4},
                      {"at": 17, "far": 12500, "height": 3500, "radius": 2100, "sharp": 1.4},
                      {"at": 25, "far": 10000, "height": 3250, "radius": 2000, "sharp": 1.5},
                      {"at": 38, "far": 10500, "height": 5200, "radius": 2600, "sharp": 1.3},
                      {"at": 228, "far": 10500, "height": 6200, "radius": 3700, "sharp": 1.3}],
            "paint": FARTHER,
        },
    ],
}
