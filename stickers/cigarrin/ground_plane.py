import numpy as np


class GroundPlane:
    """Encapsulates the 2D projection of a horizontal ground plane."""

    def __init__(
        self,
        ground_y: float,
        horizon_y: float | None = None,
        observer_point_3d=None,
        shadow_width_gain: float = 0.22,
        shadow_height_loss: float = 0.28,
        min_shadow_height_scale: float = 0.62,
        shadow_opacity_falloff: float = 0.5,
        min_shadow_opacity_factor: float = 0.14,
        max_altitude_ratio: float = 1.6,
    ):
        self.ground_y = float(ground_y)
        self.horizon_y = float(horizon_y if horizon_y is not None else ground_y)
        self._observer_point_3d = None if observer_point_3d is None else self._as_observer_point(observer_point_3d)
        self.depth_near = None
        self.depth_far = None
        self.shadow_width_gain = float(shadow_width_gain)
        self.shadow_height_loss = float(shadow_height_loss)
        self.min_shadow_height_scale = float(min_shadow_height_scale)
        self.shadow_opacity_falloff = float(shadow_opacity_falloff)
        self.min_shadow_opacity_factor = float(min_shadow_opacity_factor)
        self.max_altitude_ratio = float(max_altitude_ratio)

    def configure(
        self,
        ground_y: float | None = None,
        horizon_y: float | None = None,
        observer_point_3d=None,
        depth_near: float | None = None,
        depth_far: float | None = None,
        shadow_width_gain: float | None = None,
        shadow_height_loss: float | None = None,
        min_shadow_height_scale: float | None = None,
        shadow_opacity_falloff: float | None = None,
        min_shadow_opacity_factor: float | None = None,
        max_altitude_ratio: float | None = None,
    ):
        if ground_y is not None:
            self.ground_y = float(ground_y)
        if horizon_y is not None:
            self.horizon_y = float(horizon_y)
        if observer_point_3d is not None:
            self._observer_point_3d = self._as_observer_point(observer_point_3d)
        if depth_near is not None:
            self.depth_near = float(depth_near)
        if depth_far is not None:
            self.depth_far = float(depth_far)
        if shadow_width_gain is not None:
            self.shadow_width_gain = float(shadow_width_gain)
        if shadow_height_loss is not None:
            self.shadow_height_loss = float(shadow_height_loss)
        if min_shadow_height_scale is not None:
            self.min_shadow_height_scale = float(min_shadow_height_scale)
        if shadow_opacity_falloff is not None:
            self.shadow_opacity_falloff = float(shadow_opacity_falloff)
        if min_shadow_opacity_factor is not None:
            self.min_shadow_opacity_factor = float(min_shadow_opacity_factor)
        if max_altitude_ratio is not None:
            self.max_altitude_ratio = float(max_altitude_ratio)
        return self

    @staticmethod
    def _as_observer_point(point):
        point_3d = np.array(point, dtype=float).reshape(-1)
        if point_3d.size != 3:
            raise ValueError("observer_point_3d debe tener exactamente 3 componentes.")
        return point_3d

    def get_observer_point_3d(self):
        if self._observer_point_3d is not None:
            return self._observer_point_3d.copy()
        return np.array([0.0, self.horizon_y, 4.0])

    def _projected_y_linear(self, depth_z=None) -> float:
        if (
            depth_z is None
            or self.depth_near is None
            or self.depth_far is None
            or abs(self.depth_near - self.depth_far) <= 1e-8
        ):
            return self.ground_y
        progress = np.clip(
            (float(depth_z) - self.depth_far)
            / (self.depth_near - self.depth_far),
            0.0,
            1.0,
        )
        return self.horizon_y + progress * (self.ground_y - self.horizon_y)

    def _get_raw_projection_factor(self, point_z: float):
        observer = self.get_observer_point_3d()
        denominator = float(point_z) - observer[2]
        if abs(denominator) <= 1e-8:
            return None
        return -observer[2] / denominator

    def _project_point_raw_to_view_plane(self, point_3d):
        observer = self.get_observer_point_3d()
        point_3d = np.array(point_3d, dtype=float)
        factor = self._get_raw_projection_factor(point_3d[2])
        if factor is None:
            return None
        return observer + factor * (point_3d - observer)

    def _get_vertical_projection_transform(self):
        if self.depth_near is None:
            return None
        observer = self.get_observer_point_3d()
        far_raw = observer[1]
        near_projection = self._project_point_raw_to_view_plane(np.array([0.0, 0.0, self.depth_near]))
        if near_projection is None:
            return None
        near_raw = near_projection[1]
        if abs(near_raw - far_raw) <= 1e-8:
            return None
        y_scale = (self.ground_y - self.horizon_y) / (near_raw - far_raw)
        y_offset = self.horizon_y - y_scale * far_raw
        return y_scale, y_offset

    def supports_perspective_projection(self) -> bool:
        transform = self._get_vertical_projection_transform()
        return transform is not None

    def projected_y(self, depth_z=None) -> float:
        if depth_z is None:
            return self.ground_y
        projected = self.project_ground_point([0.0, 0.0, depth_z])
        return float(projected[1])

    def shadow_projection(
        self,
        altitude: float,
        reference_altitude: float,
        depth_z=None,
        opacity_scale: float = 1.0,
        ground_point_3d=None,
        anchor_x=None,
    ):
        # Modelo de cono penetrante: ground_radius_scale = h_p / (h_p + altitude)
        # h_p es la profundidad del vértice del cono bajo el suelo.
        apex_penetration = reference_altitude * 1.5
        ground_radius_scale = apex_penetration / (apex_penetration + max(altitude, 0.0))

        altitude_ratio = np.clip(altitude / max(reference_altitude, 1e-6), 0.0, self.max_altitude_ratio)

        if ground_point_3d is None:
            ground_x = 0.0 if anchor_x is None else float(anchor_x)
            ground_depth = 0.0 if depth_z is None else float(depth_z)
            ground_point_3d = np.array([ground_x, 0.0, ground_depth])
        projected_point = self.project_ground_point(ground_point_3d)
        return {
            "projected_point": projected_point,
            "projected_y": float(projected_point[1]),
            "scale": np.array(
                [
                    ground_radius_scale * (1.0 + self.shadow_width_gain * altitude_ratio),
                    max(self.min_shadow_height_scale, ground_radius_scale * (1.0 - self.shadow_height_loss * altitude_ratio)),
                    1.0,
                ]
            ),
            "opacity_factor": opacity_scale
            * max(
                self.min_shadow_opacity_factor,
                ground_radius_scale**self.shadow_opacity_falloff,
            ),
            "altitude_ratio": altitude_ratio,
        }

    @staticmethod
    def _as_point_3d(point):
        point_3d = np.array(point, dtype=float).reshape(-1)
        if point_3d.size == 2:
            return np.array([point_3d[0], 0.0, point_3d[1]])
        if point_3d.size != 3:
            raise ValueError("Cada punto debe tener 2 o 3 componentes.")
        return point_3d

    @classmethod
    def _normalize_control_points_3d(cls, control_points_3d):
        if control_points_3d is None or len(control_points_3d) < 2:
            raise ValueError("Se requieren al menos dos puntos de control para la trayectoria.")
        return [cls._as_point_3d(point) for point in control_points_3d]

    @staticmethod
    def _catmull_rom_point(p0, p1, p2, p3, t):
        t2 = t * t
        t3 = t2 * t
        return 0.5 * (
            (2.0 * p1)
            + (-p0 + p2) * t
            + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
            + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
        )

    @classmethod
    def evaluate_smooth_path_point(cls, control_points_3d, alpha):
        points = cls._normalize_control_points_3d(control_points_3d)
        if len(points) == 2:
            return points[0] + np.clip(alpha, 0.0, 1.0) * (points[1] - points[0])

        clamped_alpha = float(np.clip(alpha, 0.0, 1.0))
        segment_count = len(points) - 1
        scaled_alpha = clamped_alpha * segment_count
        segment_index = min(int(np.floor(scaled_alpha)), segment_count - 1)
        local_t = scaled_alpha - segment_index
        if clamped_alpha >= 1.0:
            local_t = 1.0

        extended = [points[0], *points, points[-1]]
        p0 = extended[segment_index]
        p1 = extended[segment_index + 1]
        p2 = extended[segment_index + 2]
        p3 = extended[segment_index + 3]
        return cls._catmull_rom_point(p0, p1, p2, p3, local_t)

    def project_ground_point(self, point_3d):
        point_3d = self._as_point_3d(point_3d)
        raw_projection = self._project_point_raw_to_view_plane(point_3d)
        transform = self._get_vertical_projection_transform()
        if raw_projection is None or transform is None:
            return np.array([point_3d[0], self._projected_y_linear(point_3d[2]), 0.0])
        y_scale, y_offset = transform
        return np.array([raw_projection[0], y_scale * raw_projection[1] + y_offset, 0.0])

    def build_grid_mobject(
        self,
        x_range=(-7.0, 7.0),
        depth_range=None,
        x_step=1.0,
        depth_step=1.0,
        line_color=None,
        line_opacity=0.35,
        line_width=1.5,
        outline_color=None,
        outline_opacity=0.55,
        outline_width=2.0,
    ):
        from manim import BLUE_D, GRAY_B, Line, VGroup

        line_color = GRAY_B if line_color is None else line_color
        outline_color = BLUE_D if outline_color is None else outline_color

        x_min, x_max = sorted((float(x_range[0]), float(x_range[1])))
        if depth_range is None:
            if self.depth_far is not None and self.depth_near is not None:
                depth_min, depth_max = sorted((self.depth_far, self.depth_near))
            else:
                depth_min, depth_max = -6.0, 0.0
        else:
            depth_min, depth_max = sorted((float(depth_range[0]), float(depth_range[1])))

        x_values = np.arange(x_min, x_max + 0.5 * x_step, x_step)
        depth_values = np.arange(depth_min, depth_max + 0.5 * depth_step, depth_step)

        grid = VGroup()

        for x_value in x_values:
            start = self.project_ground_point([x_value, 0.0, depth_min])
            end = self.project_ground_point([x_value, 0.0, depth_max])
            grid.add(
                Line(start, end).set_stroke(
                    color=line_color,
                    opacity=line_opacity,
                    width=line_width,
                )
            )

        for depth_value in depth_values:
            start = self.project_ground_point([x_min, 0.0, depth_value])
            end = self.project_ground_point([x_max, 0.0, depth_value])
            grid.add(
                Line(start, end).set_stroke(
                    color=line_color,
                    opacity=line_opacity,
                    width=line_width,
                )
            )

        corners = [
            self.project_ground_point([x_min, 0.0, depth_min]),
            self.project_ground_point([x_max, 0.0, depth_min]),
            self.project_ground_point([x_max, 0.0, depth_max]),
            self.project_ground_point([x_min, 0.0, depth_max]),
            self.project_ground_point([x_min, 0.0, depth_min]),
        ]
        outline = VGroup()
        for start, end in zip(corners, corners[1:]):
            outline.add(
                Line(start, end).set_stroke(
                    color=outline_color,
                    opacity=outline_opacity,
                    width=outline_width,
                )
            )

        return VGroup(grid, outline)

    def build_path_mobject(
        self,
        control_points_3d,
        sample_count=120,
        path_color=None,
        path_width=4.0,
        path_opacity=0.9,
        show_control_points=True,
        control_point_color=None,
        control_point_radius=0.05,
        control_polygon_opacity=0.35,
    ):
        from manim import Dot, Line, VGroup, VMobject, YELLOW_D

        path_color = YELLOW_D if path_color is None else path_color
        control_point_color = path_color if control_point_color is None else control_point_color

        normalized_points = self._normalize_control_points_3d(control_points_3d)
        sample_alphas = np.linspace(0.0, 1.0, max(int(sample_count), 2))
        sampled_points = [
            self.project_ground_point(self.evaluate_smooth_path_point(normalized_points, alpha))
            for alpha in sample_alphas
        ]

        path = VMobject()
        path.set_points_as_corners(sampled_points)
        path.set_stroke(color=path_color, width=path_width, opacity=path_opacity)

        if not show_control_points:
            return path

        control_polygon = VGroup()
        control_markers = VGroup()
        projected_controls = [self.project_ground_point(point) for point in normalized_points]

        for start, end in zip(projected_controls, projected_controls[1:]):
            control_polygon.add(
                Line(start, end).set_stroke(
                    color=control_point_color,
                    opacity=control_polygon_opacity,
                    width=max(path_width * 0.5, 1.0),
                )
            )

        for index, point in enumerate(projected_controls):
            radius = control_point_radius * (1.3 if index in (0, len(projected_controls) - 1) else 1.0)
            opacity = min(path_opacity + 0.1, 1.0) if index in (0, len(projected_controls) - 1) else 0.85
            control_markers.add(
                Dot(point, radius=radius).set_fill(control_point_color, opacity=opacity).set_stroke(width=0)
            )

        return VGroup(path, control_polygon, control_markers)
