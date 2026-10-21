"""Static checks for the owner-provided TZM1026 case STL files.

These tests parse the binary STL structure and check basic mesh topology. They
do not slice, print, or prove dimensional fit. The case files are release
assets, not generated build output.
"""
import math
import struct
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASE_DIR = ROOT / "Case - TZM1026"
EXPECTED_TRIANGLES = {
    "Case.STL": 1408,
    "Cover 1.STL": 780,
    "Cover 2.STL": 844,
}


def read_binary_stl(path):
    """Return (triangles, normals) or raise AssertionError for bad structure."""
    raw = path.read_bytes()
    if len(raw) < 84:
        raise AssertionError(f"{path.name}: shorter than an STL header")
    triangle_count = struct.unpack_from("<I", raw, 80)[0]
    expected_size = 84 + 50 * triangle_count
    if len(raw) != expected_size:
        raise AssertionError(
            f"{path.name}: size {len(raw)} != 84 + 50 * {triangle_count}"
        )
    triangles = []
    normals = []
    offset = 84
    for _ in range(triangle_count):
        values = struct.unpack_from("<12fH", raw, offset)
        normals.append(values[0:3])
        triangles.append((values[3:6], values[6:9], values[9:12]))
        offset += 50
    return triangles, normals


class CaseAssetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}
        for name in EXPECTED_TRIANGLES:
            path = CASE_DIR / name
            if not path.is_file():
                raise AssertionError(f"missing case asset: {path}")
            cls.files[name] = (path, *read_binary_stl(path))

    def test_expected_files_and_triangle_counts(self):
        for name, expected in EXPECTED_TRIANGLES.items():
            with self.subTest(file=name):
                path, triangles, _ = self.files[name]
                self.assertGreater(path.stat().st_size, 84)
                self.assertEqual(len(triangles), expected)

    def test_vertices_are_finite_and_bounds_are_positive(self):
        for name, (_, triangles, _) in self.files.items():
            with self.subTest(file=name):
                points = [point for triangle in triangles for point in triangle]
                self.assertTrue(points)
                for point in points:
                    self.assertTrue(all(math.isfinite(value) for value in point))
                for axis in range(3):
                    values = [point[axis] for point in points]
                    self.assertGreater(max(values) - min(values), 0.0)

    def test_normals_are_nonzero(self):
        for name, (_, _, normals) in self.files.items():
            with self.subTest(file=name):
                for normal in normals:
                    length = math.sqrt(sum(value * value for value in normal))
                    self.assertGreater(length, 1e-9)

    def test_mesh_is_closed_and_manifold(self):
        for name, (_, triangles, _) in self.files.items():
            with self.subTest(file=name):
                welded = {}
                faces = []
                for triangle in triangles:
                    face = []
                    for point in triangle:
                        key = tuple(round(value, 6) for value in point)
                        face.append(welded.setdefault(key, len(welded)))
                    self.assertEqual(len(set(face)), 3, "degenerate triangle")
                    faces.append(tuple(face))

                edges = Counter()
                for first, second, third in faces:
                    for a, b in ((first, second), (second, third), (third, first)):
                        edges[tuple(sorted((a, b)))] += 1

                self.assertTrue(edges)
                self.assertFalse(
                    [edge for edge, count in edges.items() if count == 1],
                    "boundary edge(s) found",
                )
                self.assertFalse(
                    [edge for edge, count in edges.items() if count > 2],
                    "non-manifold edge(s) found",
                )


if __name__ == "__main__":
    unittest.main()
