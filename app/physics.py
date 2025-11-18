from dataclasses import dataclass

from .geometry import Line, Point


@dataclass
class PhysicsPoint:
    position: Point
    prev_position: Point
    pinned: bool


@dataclass
class PhysicsStick:
    line: Line
    length: float


def simulate():
    """Placeholder function for physics simulation."""
    pass
