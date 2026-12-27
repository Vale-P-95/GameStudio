"""Stillmere: low woods in bands, each paler than the one before, over a country without hills."""

RANGE = {
    "eye": 24.0,
    "layers": [
        {   # The first woods: single crowns can still be told apart.
            "style": "hill", "from": 700, "to": 2000, "size": 700, "seed": 8, "base": 0,
            "height": [[0, 34], [70, 26], [110, 14], [160, 22], [220, 36], [300, 30]],
            "green": 0.9, "strata": 0.05,
            "trees": {"tall": 26, "space": 12, "kind": "broad", "cover": 0.44, "slope": 2.0},
            "paint": {"rock_dark": "#5A5A44", "rock_light": "#7C7850", "green": "#7A7A46",
                      "tree_dark": "#2E3C2C", "tree_light": "#66703E"},
        },
        {
            "style": "hill", "from": 2300, "to": 5200, "size": 1600, "seed": 25, "base": 0,
            "height": [[0, 170], [60, 110], [115, 60], [180, 130], [250, 190], [310, 140]],
            "green": 0.9, "strata": 0.05,
            "trees": {"tall": 24, "space": 15, "kind": "broad", "cover": 0.52, "slope": 2.0},
            "paint": {"rock_dark": "#5E6450", "rock_light": "#7C7E5C", "green": "#7C8258",
                      "tree_dark": "#3E4E44", "tree_light": "#6A7858"},
        },
        {   # The downs where the marsh ends.
            "style": "hill", "from": 6500, "to": 15000, "size": 5200, "seed": 52, "base": -20,
            "height": [[0, 420], [80, 300], [140, 240], [220, 430], [300, 360]],
            "green": 0.9, "strata": 0.01,
            "paint": {"rock_dark": "#6C7870", "rock_light": "#8A9080", "green": "#7E8A78"},
        },
    ],
}
