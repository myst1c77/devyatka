"""A small indexed-mesh builder and glTF 2.0 exporter. Coordinates are Y up."""

from array import array
import json
import math
import struct


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(a, s):
    return tuple(x * s for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    n = math.sqrt(dot(a, a))
    return mul(a, 1 / n) if n else (0, 1, 0)


def mix(a, b, t):
    return add(mul(a, 1 - t), mul(b, t))


def rotate_y(p, angle):
    x, y, z = p
    return (math.cos(angle) * x + math.sin(angle) * z, y, -math.sin(angle) * x + math.cos(angle) * z)


def tint(color, light):
    return "".join(
        f"{max(0, min(255, round(int(color[i : i + 2], 16) * light))):02x}" for i in [0, 2, 4]
    )


def rgb(color):
    return tuple(int(color[i : i + 2], 16) for i in [0, 2, 4])


def linear(v):
    v = v / 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


class Mesh:
    def __init__(self):
        self.vertices = []
        self.triangles = []
        self.transform = lambda p: p

    def patch(self, verts, faces, colors):
        """Smooth normals across the physical surface, split vertices at ink boundaries."""
        points = [self.transform(v) for v in verts]
        normals = [[0.0, 0.0, 0.0] for _ in points]
        for f in faces:
            a, b, c = (points[i] for i in f)
            n = cross(sub(b, a), sub(c, a))
            for i in f:
                for j in range(3):
                    normals[i][j] += n[j]
        normals = [unit(n) for n in normals]
        lookup = {}
        for tri, color in zip(faces, colors):
            out = []
            for v in tri:
                k = (v, color)
                if k not in lookup:
                    lookup[k] = len(self.vertices)
                    self.vertices.append((points[v], normals[v], color))
                out.append(lookup[k])
            self.triangles.append(tuple(out))

    def rings(self, rows, color, segments=16, mapper=None):
        """Closed successive local rings (y, rx, rz, center-x, center-z)."""
        verts = []
        faces = []
        colors = []
        for r, (y, rx, rz, cx, cz) in enumerate(rows):
            for i in range(segments):
                a = math.tau * i / segments
                p = (cx + math.sin(a) * rx, y, cz + math.cos(a) * rz)
                verts.append(mapper(p, a, r) if mapper else p)

        def face(v, c):
            faces.append(v)
            colors.append(c)

        for r in range(len(rows) - 1):
            for i in range(segments):
                ni = (i + 1) % segments
                a = r * segments + i
                b = r * segments + ni
                c = b + segments
                d = a + segments
                ink = color(r, i, math.tau * (i + 0.5) / segments) if callable(color) else color
                face((a, b, c), ink)
                face((a, c, d), ink)
        for row, order in [(0, -1), (len(rows) - 1, 1)]:
            start = row * segments
            indices = list(range(start, start + segments))
            if order < 0:
                indices.reverse()
            c = color(max(0, row - 1), 0, 0) if callable(color) else color
            # An ascending ring is clockwise around +Y, as viewed from inside.
            for i in range(1, segments - 1):
                face((indices[0], indices[i], indices[i + 1]), c)
        self.patch(verts, faces, colors)

    def oval(self, center, size, color, segments=12, latitudes=7):
        x, y, z = center
        rx, ry, rz = size
        rows = []
        for i in range(latitudes + 1):
            a = -math.pi / 2 + math.pi * i / latitudes
            rows.append(
                (y + ry * math.sin(a), rx * max(0.003, math.cos(a)), rz * max(0.003, math.cos(a)), x, z)
            )
        self.rings(rows, color, segments)

    def bone(self, a, b, radii, color, segments=12):
        """Loft along an arbitrary joint axis; radii are (fraction, radius[, depth])."""
        axis = unit(sub(b, a))
        right = unit(cross(axis, (0, 0, 1)))
        if abs(dot(axis, (0, 0, 1))) > 0.985:
            right = unit(cross(axis, (1, 0, 0)))
        front = cross(right, axis)
        rows = [(t, r[0], r[-1], 0, 0) for t, *r in radii]

        def mapper(p, th, row):
            x, t, z = p
            return add(mix(a, b, t), add(mul(right, x), mul(front, z)))

        self.rings(rows, color, segments, mapper)

    def stroke(self, points, width, color, segments=6):
        for a, b in zip(points, points[1:]):
            self.bone(a, b, [(0, width), (1, width)], color, segments)
        for p in points[1:-1]:
            self.oval(p, (width,) * 3, color, segments, 4)

    def export(self, path, player):
        pos = array("h")
        norm = array("b")
        colors = bytearray()
        idx = array("H")
        assert len(self.vertices) < 65536
        minp = [32767] * 3
        maxp = [-32767] * 3
        for p, n, c in self.vertices:
            q = [round(x * 12000) for x in p]
            assert all(abs(x) < 32767 for x in q), q
            for i in range(3):
                minp[i] = min(minp[i], q[i])
                maxp[i] = max(maxp[i], q[i])
            pos.extend(q)
            norm.extend([max(-127, min(127, round(x * 127))) for x in n] + [0])
            colors.extend([round(linear(x) * 255) for x in rgb(c)] + [255])
        for tri in self.triangles:
            idx.extend(tri)
        binary = bytearray()
        views = []

        def append(data, target, stride=None):
            start = len(binary)
            binary.extend(data)
            view = {"buffer": 0, "byteOffset": start, "byteLength": len(data), "target": target}
            if stride:
                view["byteStride"] = stride
            views.append(view)
            binary.extend(bytes((-len(binary)) % 4))

        # Quantized VEC3 positions need a 4-byte-aligned stride for WebGL.
        packed_pos = array("h")
        for i in range(0, len(pos), 3):
            packed_pos.extend(pos[i : i + 3])
            packed_pos.append(0)
        append(packed_pos.tobytes(), 34962, 8)
        append(norm.tobytes(), 34962, 4)
        append(colors, 34962, 4)
        append(idx.tobytes(), 34963)
        count = len(self.vertices)
        doc = {
            "asset": {"version": "2.0", "generator": "Девятка · коллекционные фигурки"},
            "extensionsUsed": ["KHR_mesh_quantization"],
            "extensionsRequired": ["KHR_mesh_quantization"],
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"name": player, "mesh": 0, "scale": [32767 / 12000] * 3}],
            "meshes": [
                {
                    "name": player,
                    "primitives": [
                        {
                            "attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2},
                            "indices": 3,
                            "material": 0,
                        }
                    ],
                }
            ],
            "materials": [
                {
                    "name": "Расписанная фигурка",
                    "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 0.68},
                }
            ],
            "buffers": [{"byteLength": len(binary)}],
            "bufferViews": views,
            "accessors": [
                {
                    "bufferView": 0,
                    "componentType": 5122,
                    "normalized": True,
                    "count": count,
                    "type": "VEC3",
                    "min": minp,
                    "max": maxp,
                },
                {
                    "bufferView": 1,
                    "componentType": 5120,
                    "normalized": True,
                    "count": count,
                    "type": "VEC3",
                },
                {
                    "bufferView": 2,
                    "componentType": 5121,
                    "normalized": True,
                    "count": count,
                    "type": "VEC4",
                },
                {
                    "bufferView": 3,
                    "componentType": 5123,
                    "count": len(idx),
                    "type": "SCALAR",
                    "min": [min(idx)],
                    "max": [max(idx)],
                },
            ],
        }
        content = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
        content += b" " * ((-len(content)) % 4)
        path.write_bytes(
            struct.pack("<4sII", b"glTF", 2, 28 + len(content) + len(binary))
            + struct.pack("<I4s", len(content), b"JSON")
            + content
            + struct.pack("<I4s", len(binary), b"BIN\0")
            + binary
        )
