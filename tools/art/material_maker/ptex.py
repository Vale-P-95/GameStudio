"""Small builder for Material Maker graphs (.ptex), so every material of the game is a
reproducible Python recipe that still opens and edits in the Material Maker GUI.

Only nodes of the Material Maker 1.x base library are used. Ports are numbered as in the
node's shader model (inputs and outputs counted from 0). See README.md in this folder.
"""
import json


def hex_rgba(color, alpha=1.0):
    """'#RRGGBB' -> Material Maker colour dictionary (linear values as stored by the GUI)."""
    color = color.lstrip("#")
    r, g, b = (int(color[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return {"r": round(r, 5), "g": round(g, 5), "b": round(b, 5), "a": alpha, "type": "Color"}


def gradient(stops, interpolation=1):
    """stops: list of (position 0..1, '#RRGGBB'). interpolation 0 constant, 1 linear, 2 smooth, 3 cubic."""
    points = []
    for pos, color in stops:
        c = hex_rgba(color)
        points.append({"pos": pos, "r": c["r"], "g": c["g"], "b": c["b"], "a": 1})
    return {"interpolation": interpolation, "points": points, "type": "Gradient"}


def grey_ramp(stops, interpolation=1):
    """stops: list of (position, value 0..1) -> a grey gradient, used to remap masks and heights."""
    hexes = [(p, "#%02X%02X%02X" % ((round(v * 255),) * 3)) for p, v in stops]
    return gradient(hexes, interpolation)


class Graph:
    """A Material Maker graph with one Material output node."""

    def __init__(self, name):
        self.name = name
        self.nodes = []
        self.connections = []
        self._count = {}
        self._column = 0

    def node(self, node_type, seed=None, **parameters):
        """Adds a node and returns its name. Parameters are the node's own widget names."""
        index = self._count.get(node_type, 0)
        self._count[node_type] = index + 1
        name = "%s_%d" % (node_type, index)
        entry = {
            "name": name,
            "type": node_type,
            "parameters": parameters,
            "node_position": {"x": 240 * (len(self.nodes) % 8), "y": 160 * (len(self.nodes) // 8)},
        }
        if seed is not None:
            entry["seed_int"] = int(seed)
            entry["seed_locked"] = True
        self.nodes.append(entry)
        return name

    def link(self, src, dst, src_port=0, dst_port=0):
        self.connections.append({"from": src, "from_port": src_port, "to": dst, "to_port": dst_port})
        return dst

    # Convenience wrappers ---------------------------------------------------------------
    def colorize(self, src, stops, src_port=0, interpolation=1):
        return self.link(src, self.node("colorize", gradient=gradient(stops, interpolation)), src_port)

    def remap(self, src, stops, src_port=0, interpolation=1):
        return self.link(src, self.node("colorize", gradient=grey_ramp(stops, interpolation)), src_port)

    def blend(self, top, bottom, mask=None, mode=0, amount=1.0):
        """mode: 0 Normal, 2 Multiply, 3 Screen, 4 Overlay, 6 Soft light, 10 Darken, 9 Lighten."""
        n = self.node("blend", blend_type=mode, amount=amount)
        self.link(top, n, 0, 0)
        self.link(bottom, n, 0, 1)
        if mask is not None:
            self.link(mask, n, 0, 2)
        return n

    def math(self, a, b=None, op=2, default_b=0.0, clamp=True):
        """op indices: 0 A+B, 1 A-B, 2 A*B, 13 min, 14 max, 20 smoothstep(A)."""
        n = self.node("math", op=op, default_in1=0.0, default_in2=default_b, clamp=clamp)
        self.link(a, n, 0, 0)
        if b is not None:
            self.link(b, n, 0, 1)
        return n

    def warp(self, src, height, amount, eps=0.02):
        n = self.node("warp", mode=0, amount=amount, eps=eps)
        self.link(src, n, 0, 0)
        self.link(height, n, 0, 1)
        return n

    def repeat(self, src, times, rotate=0.0, src_port=0):
        """Repeats a tileable input `times` times across the tile (makes its features smaller)."""
        n = self.node("transform2", translate_x=0.0, translate_y=0.0, rotate=rotate,
                      scale_x=1.0 / times, scale_y=1.0 / times, mode=1)
        return self.link(src, n, src_port, 0)

    def material(self, albedo, height, roughness=None, ao=None, normal_strength=1.0,
                 roughness_value=1.0, depth_scale=0.5, size=11):
        """Material output (Godot 4 Standard export: albedo, ORM, normal, heightmap)."""
        mat = self.node("material", albedo_color=hex_rgba("#FFFFFF"), metallic=0.0,
                        roughness=roughness_value, emission_energy=1.0, normal=1.0, ao=1.0,
                        depth_scale=depth_scale, flags_transparent=False, sss=0.0, size=size)
        normal = self.node("normal_map2", buffer=1, param2=0, size=size, strength=normal_strength)
        self.link(height, normal)
        self.link(albedo, mat, 0, 0)
        if roughness is not None:
            self.link(roughness, mat, 0, 2)
        self.link(normal, mat, 0, 4)
        if ao is not None:
            self.link(ao, mat, 0, 5)
        self.link(height, mat, 0, 6)
        mat_index = next(i for i, n in enumerate(self.nodes) if n["name"] == mat)
        self.nodes[mat_index]["name"] = "Material"
        for c in self.connections:
            for key in ("from", "to"):
                if c[key] == mat:
                    c[key] = "Material"
        return "Material"

    def save(self, path):
        data = {
            "label": "Graph",
            "name": self.name,
            "node_position": {"x": 0, "y": 0},
            "parameters": {},
            "type": "graph",
            "nodes": self.nodes,
            "connections": self.connections,
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
