"""Unit tests for the geometry module."""

import numpy as np
import pytest

from app.geometry import (
    Kernel,
    Line,
    Point,
    WorldConfig,
    add_line,
    add_point,
    distance,
    get_point,
    length,
    simulate,
    simulate_step,
    update_lines,
    update_points,
)


class TestPoint:
    """Tests for the Point class."""

    def test_point_creation(self):
        """Test creating a point."""
        pos = np.array([10.0, 20.0])
        prev_pos = np.array([5.0, 15.0])
        point = Point(id=0, position=pos, prev_position=prev_pos, pinned=False, radius=3)

        assert point.id == 0
        assert np.array_equal(point.position, pos)
        assert np.array_equal(point.prev_position, prev_pos)
        assert point.pinned is False
        assert point.radius == 3

    def test_pinned_point(self):
        """Test creating a pinned point."""
        pos = np.array([10.0, 20.0])
        point = Point(id=1, position=pos, prev_position=pos, pinned=True)

        assert point.pinned is True


class TestLine:
    """Tests for the Line class."""

    def test_line_creation(self):
        """Test creating a line."""
        line = Line(pt_1_id=0, pt_2_id=1, length=10.0)

        assert line.pt_1_id == 0
        assert line.pt_2_id == 1
        assert line.length == 10.0


class TestKernel:
    """Tests for the Kernel class."""

    def test_kernel_creation(self):
        """Test creating an empty kernel."""
        kernel = Kernel(points={}, lines={})

        assert len(kernel.points) == 0
        assert len(kernel.lines) == 0
        assert kernel.num_points == 0
        assert kernel.num_lines == 0


class TestWorldConfig:
    """Tests for the WorldConfig class."""

    def test_default_world_config(self):
        """Test default world configuration."""
        config = WorldConfig()

        assert config.gravity == 9.8
        assert config.bounce == 0.9
        assert np.array_equal(config.down, np.array([0.0, 1.0]))
        assert config.dt == 0.1
        assert config.num_phys_iter == 3
        assert config.width == 800
        assert config.height == 600


class TestGeometryFunctions:
    """Tests for geometry utility functions."""

    def test_distance(self):
        """Test distance calculation between two points."""
        p1 = Point(0, np.array([0.0, 0.0]), np.array([0.0, 0.0]))
        p2 = Point(1, np.array([3.0, 4.0]), np.array([3.0, 4.0]))

        dist = distance(p1, p2)
        assert dist == pytest.approx(5.0)

    def test_add_point(self):
        """Test adding a point to the kernel."""
        kernel = Kernel(points={}, lines={})

        add_point(kernel, 10.0, 20.0, pinned=False)

        assert kernel.num_points == 1
        assert 0 in kernel.points
        point = kernel.points[0]
        assert np.array_equal(point.position, np.array([10.0, 20.0]))
        assert point.pinned is False

    def test_add_multiple_points(self):
        """Test adding multiple points to the kernel."""
        kernel = Kernel(points={}, lines={})

        add_point(kernel, 10.0, 20.0, pinned=False)
        add_point(kernel, 30.0, 40.0, pinned=True)

        assert kernel.num_points == 2
        assert 0 in kernel.points
        assert 1 in kernel.points

    def test_get_point(self):
        """Test retrieving a point from the kernel."""
        kernel = Kernel(points={}, lines={})
        add_point(kernel, 10.0, 20.0, pinned=False)

        point = get_point(kernel, 0)
        assert point.id == 0
        assert np.array_equal(point.position, np.array([10.0, 20.0]))

    def test_get_point_invalid_id(self):
        """Test retrieving a point with an invalid ID."""
        kernel = Kernel(points={}, lines={})

        with pytest.raises(Exception) as exc_info:
            get_point(kernel, 0)

        assert "out of bounds" in str(exc_info.value)

    def test_add_line(self):
        """Test adding a line between two points."""
        kernel = Kernel(points={}, lines={})
        add_point(kernel, 0.0, 0.0, pinned=False)
        add_point(kernel, 3.0, 4.0, pinned=False)

        p1 = get_point(kernel, 0)
        p2 = get_point(kernel, 1)
        add_line(kernel, p1, p2)

        assert kernel.num_lines == 1
        assert 0 in kernel.lines
        line = kernel.lines[0]
        assert line.pt_1_id == 0
        assert line.pt_2_id == 1
        assert line.length == pytest.approx(5.0)

    def test_length_function(self):
        """Test calculating the length of a line."""
        kernel = Kernel(points={}, lines={})
        add_point(kernel, 0.0, 0.0, pinned=False)
        add_point(kernel, 6.0, 8.0, pinned=False)

        p1 = get_point(kernel, 0)
        p2 = get_point(kernel, 1)
        add_line(kernel, p1, p2)

        line = kernel.lines[0]
        line_length = length(kernel, line)
        assert line_length == pytest.approx(10.0)


class TestPhysicsSimulation:
    """Tests for physics simulation functions."""

    def test_update_points_unpinned(self):
        """Test that unpinned points move under gravity."""
        kernel = Kernel(points={}, lines={})
        config = WorldConfig()
        add_point(kernel, 400.0, 100.0, pinned=False)

        initial_y = kernel.points[0].position[1]
        update_points(kernel, config)

        # Point should have moved down due to gravity
        assert kernel.points[0].position[1] > initial_y

    def test_update_points_pinned(self):
        """Test that pinned points don't move."""
        kernel = Kernel(points={}, lines={})
        config = WorldConfig()
        add_point(kernel, 400.0, 100.0, pinned=True)

        initial_position = kernel.points[0].position.copy()
        update_points(kernel, config)

        # Pinned point should not move
        assert np.array_equal(kernel.points[0].position, initial_position)

    def test_update_points_boundary_right(self):
        """Test that points bounce off the right boundary."""
        kernel = Kernel(points={}, lines={})
        config = WorldConfig()
        add_point(kernel, config.width - 2, 300.0, pinned=False)

        # Manually set velocity to move right
        kernel.points[0].prev_position = np.array([config.width - 12.0, 300.0])

        update_points(kernel, config)

        # Point should be constrained to right boundary
        assert kernel.points[0].position[0] <= config.width - kernel.points[0].radius

    def test_update_points_boundary_left(self):
        """Test that points bounce off the left boundary."""
        kernel = Kernel(points={}, lines={})
        config = WorldConfig()
        add_point(kernel, 2.0, 300.0, pinned=False)

        # Manually set velocity to move left
        kernel.points[0].prev_position = np.array([12.0, 300.0])

        update_points(kernel, config)

        # Point should be constrained to left boundary
        assert kernel.points[0].position[0] >= kernel.points[0].radius

    def test_update_lines(self):
        """Test that lines maintain their length constraint."""
        kernel = Kernel(points={}, lines={})
        config = WorldConfig()

        # Create two points
        add_point(kernel, 100.0, 100.0, pinned=False)
        add_point(kernel, 200.0, 100.0, pinned=False)

        p1 = get_point(kernel, 0)
        p2 = get_point(kernel, 1)
        add_line(kernel, p1, p2)

        initial_length = kernel.lines[0].length

        # Move points apart
        kernel.points[0].position = np.array([50.0, 100.0])
        kernel.points[1].position = np.array([250.0, 100.0])

        update_lines(kernel, config)

        # Check that the distance between points is maintained
        p1_updated = get_point(kernel, 0)
        p2_updated = get_point(kernel, 1)
        current_distance = distance(p1_updated, p2_updated)

        assert current_distance == pytest.approx(initial_length, rel=1e-5)

    def test_simulate_step(self):
        """Test a full simulation step."""
        kernel = Kernel(points={}, lines={})
        config = WorldConfig()

        add_point(kernel, 400.0, 100.0, pinned=False)
        initial_position = kernel.points[0].position.copy()

        simulate_step(kernel, config)

        # Point should have moved
        assert not np.array_equal(kernel.points[0].position, initial_position)

    def test_simulate_multiple_steps(self):
        """Test running multiple simulation steps."""
        kernel = Kernel(points={}, lines={})
        config = WorldConfig()

        add_point(kernel, 400.0, 100.0, pinned=False)
        initial_position = kernel.points[0].position.copy()

        simulate(kernel, config, num_steps=10)

        # Point should have moved significantly after 10 steps
        assert not np.array_equal(kernel.points[0].position, initial_position)
        # Y position should increase (falling down)
        assert kernel.points[0].position[1] > initial_position[1]

    def test_pendulum_simulation(self):
        """Test a simple pendulum simulation."""
        kernel = Kernel(points={}, lines={})
        config = WorldConfig()

        # Create a pendulum: fixed point at top, hanging point at bottom
        add_point(kernel, 400.0, 100.0, pinned=True)
        add_point(kernel, 400.0, 200.0, pinned=False)

        p1 = get_point(kernel, 0)
        p2 = get_point(kernel, 1)
        add_line(kernel, p1, p2)

        initial_distance = distance(p1, p2)

        # Run simulation
        simulate(kernel, config, num_steps=5)

        # The distance between points should remain approximately the same
        current_distance = distance(get_point(kernel, 0), get_point(kernel, 1))
        assert current_distance == pytest.approx(initial_distance, rel=0.01)
