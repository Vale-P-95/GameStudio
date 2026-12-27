"""Narrows: wooded cliffs along both banks, one behind the other, and the strait open to the north."""

RANGE = {
    "eye": 14.0,
    "layers": [
        {   # The two banks as they go on past the land: red rock, meadow, firs.
            "style": "mesa", "from": 750, "to": 3200, "size": 800, "seed": 5, "base": -12,
            "height": [[0, 0], [8, 90], [18, 240], [60, 260], [100, 210], [140, 170], [163, 60],
                       [180, 0], [198, 60], [225, 190], [270, 240], [320, 250], [347, 190]],
            "mesa_share": -0.10, "beds": 3, "top_rough": 26, "strata": 0.09, "green": 0.22,
            "trees": {"tall": 30, "space": 13, "kind": "conifer", "cover": 0.52, "slope": 0.75,
                      "above": 25},
            "paint": {"rock_dark": "#4E3A56", "rock_light": "#A87C6C", "green": "#8E9A4A",
                      "tree_dark": "#173A3A", "tree_light": "#3E6E52"},
        },
        {   # Headland after headland.
            "style": "mesa", "from": 3800, "to": 9000, "size": 2600, "seed": 31, "base": -14,
            "height": [[0, 300], [40, 430], [90, 380], [140, 340], [172, 60], [186, 60],
                       [215, 320], [270, 430], [330, 380]],
            "mesa_share": -0.10, "beds": 3, "top_rough": 60, "strata": 0.05, "green": 0.24,
            "trees": {"tall": 34, "space": 17, "kind": "conifer", "cover": 0.66, "slope": 0.8,
                      "above": 40},
            "paint": {"rock_dark": "#5A5470", "rock_light": "#A89490", "green": "#7E9A66",
                      "tree_dark": "#28505A", "tree_light": "#4C7E70"},
        },
        {   # Blue hills at the end of the water.
            "style": "alp", "from": 11000, "to": 21000, "size": 6000, "seed": 60, "base": -200,
            "height": [[0, 1500], [70, 1250], [130, 900], [180, 420], [230, 1000], [300, 1500]],
            "green": 0.5, "strata": 0.004,
            "paint": {"rock_dark": "#5C7090", "rock_light": "#8CA0B4", "green": "#7494A0"},
        },
    ],
}
