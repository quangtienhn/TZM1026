# TZM1026 case files

These three STL files are the project owner's own TZM1026 enclosure design.
The owner confirms that the owner personally designed the case and that the
design has been 3D-printed and successfully assembled. That physical result is
**owner-reported**; it was not independently witnessed by this repository.

## Files

| File | Intended role | Size (bytes) | Triangles | Coordinate extent (X × Y × Z) | SHA-256 |
|---|---|---:|---:|---|---|
| `Case.STL` | Main case body | 70,484 | 1,408 | 50.000 × 89.951 × 40.988 | `04976A4CD06608C9A8E561E7B55F955E62F36182EB21B3B0B9B76FE68488B2A2` |
| `Cover 1.STL` | Cover variant 1 | 39,084 | 780 | 46.800 × 86.766 × 1.600 | `996F84983B73B158BDC8DCF8AC702B8A6170F735ED1CE2D53259EF74116B07A1` |
| `Cover 2.STL` | Cover variant 2 | 42,284 | 844 | 46.800 × 86.766 × 1.000 | `BD08B54FBBAB8D85CEB1E01ED4203229D526F0298013FDA3772400CFCEF6F51D` |

The STL format does not encode physical units. The extents above are raw
coordinate extents; they are consistent with millimetres for a small enclosure,
but the unit was not independently confirmed.

All three files are **binary STL**, even though the 80-byte header begins with
`solid` and can be mistaken for ASCII STL. The declared triangle count and the
file size (84-byte header plus 50 bytes per triangle) match for each file.

## Printing and assembly

All three files are print exports. The owner reports that the design was
3D-printed successfully and assembled successfully. `Cover 1.STL` and
`Cover 2.STL` are alternative cover variants; the owner did not specify which
variant was used in that build.

No printer model, material, slicer profile, print orientation, support setting,
dimensional tolerance, or test conditions were supplied. Those details are not
invented here.

## Editable source

No editable CAD source was found. The following locations were searched for
STEP/STP, 3MF, FreeCAD, OpenSCAD, Fusion 360, Inventor, SolidWorks, Blender,
OBJ, and IGES files:

- this repository, including ignored working copies;
- `D:\Workspace`;
- the common user directories `Desktop`, `Documents`, `Downloads`, `OneDrive`,
  and `Pictures`.

If an editable source exists elsewhere, add it here and identify which exported
STL it produces.

## Owner-reported physical validation

- The owner confirms that the three STL files are the owner's own design.
- The owner confirms that the design was 3D-printed successfully.
- The owner confirms that the design was assembled successfully.
- This is **owner-reported / owner-confirmed** evidence, not an independently
  witnessed print or fit test.

## Mesh validation (separate from the physical report)

- File format and non-zero size checked.
- Binary STL header, declared triangle count, and record size checked.
- All vertices finite; all three coordinate extents non-zero.
- No degenerate triangles; all facet normals non-zero.
- Vertex-welded edge check: every edge occurs exactly twice, with no boundary
  or non-manifold edges. The meshes are closed and manifold at the tested
  tolerance (coordinates rounded to 1e-6).
- A local preview was rendered during the review but is not committed.

This mesh-topology validation is separate from the owner's physical report. It
does not by itself establish print settings, material behavior, tolerances, or
strength.

The automated check is `tests/test_case_assets.py`.

## License and ownership

The owner confirms that the three STL files are owner-created. For this
repository, the owner-created STLs are included in the project's MIT scope,
consistent with the intended MIT grant for project-owned material. The MIT
grant does not relicense ESPHome runtime code, Home Assistant, dependencies, or
any other third-party material.

See [../THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md),
[../docs/provenance.md](../docs/provenance.md), and
[../docs/release-decision.md](../docs/release-decision.md).
