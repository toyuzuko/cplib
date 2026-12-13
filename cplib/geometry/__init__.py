"""Geometry package.

``integer`` (integer coordinates), ``rational`` (rational coordinates), and
``floating`` (floating-point coordinates) are intentionally separate modules
and must be imported explicitly, e.g.::

    from cplib.geometry.integer import Point

This package does not re-export their contents because these modules
provide same-named classes with different representations.

All three convex_hull functions return indices into the input. Use
``[points[i] for i in convex_hull(points)]`` to get vertices. The default
strict hull is suitable for contains_point_in_convex_polygon. Pass
keep_collinear=True only when intermediate boundary points are needed.

minimum_enclosing_circle returns a Circle in every module and rejects empty
input. Test circle.on_circle(p) for membership on the boundary. Integer
circles use scaled coordinates and rational circles store a squared radius.

Use integer for exact predicates on lattice points, rational for exact
constructions involving division, and floating for distances and angles.
Rational.from_string reads finite decimal input without binary rounding.
A rational Segment can represent a singleton. Its direction() is zero
and reading its slope raises ValueError.
"""
