import numpy as np


class Space3D:
    """Utilidades geométricas 3D puras, sin lógica de animación ni de vistas."""

    def __init__(self, observer_point_3d=(0.0, 0.0, 4.0)):
        self._observer_point_3d = self.as_point_3d(observer_point_3d, planar_axes="xy")

    def set_observer_point_3d(self, observer_point_3d):
        self._observer_point_3d = self.as_point_3d(observer_point_3d, planar_axes="xy")
        return self

    def get_observer_point_3d(self):
        return self._observer_point_3d.copy()

    @staticmethod
    def as_point_3d(point, planar_axes="xy"):
        point_3d = np.array(point, dtype=float).reshape(-1)
        if point_3d.size == 2:
            if planar_axes == "xy":
                return np.array([point_3d[0], point_3d[1], 0.0])
            if planar_axes == "xz":
                return np.array([point_3d[0], 0.0, point_3d[1]])
            raise ValueError("planar_axes debe ser 'xy' o 'xz'.")
        if point_3d.size != 3:
            raise ValueError("Cada punto debe tener 2 o 3 componentes.")
        return point_3d

    @classmethod
    def normalize_control_points_3d(cls, control_points_3d, planar_axes="xy"):
        if control_points_3d is None or len(control_points_3d) < 2:
            raise ValueError("Se requieren al menos dos puntos de control para la trayectoria.")
        return [cls.as_point_3d(point, planar_axes=planar_axes) for point in control_points_3d]

    @staticmethod
    def project_point_to_view_plane(point_3d):
        point_3d = np.array(point_3d, dtype=float)
        return np.array([point_3d[0], point_3d[1], 0.0])

    @staticmethod
    def catmull_rom_point(p0, p1, p2, p3, t):
        t2 = t * t
        t3 = t2 * t
        return 0.5 * (
            (2.0 * p1)
            + (-p0 + p2) * t
            + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
            + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
        )

    @classmethod
    def evaluate_smooth_path_point(cls, control_points_3d, alpha, planar_axes="xy"):
        points = cls.normalize_control_points_3d(control_points_3d, planar_axes=planar_axes)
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
        return cls.catmull_rom_point(p0, p1, p2, p3, local_t)

    def distance_scale_factor(self, current_point_3d, reference_point_3d, minimum_depth=1e-3):
        current_point_3d = self.as_point_3d(current_point_3d, planar_axes="xy")
        reference_point_3d = self.as_point_3d(reference_point_3d, planar_axes="xy")
        start_distance = np.linalg.norm(reference_point_3d - self._observer_point_3d)
        current_distance = np.linalg.norm(current_point_3d - self._observer_point_3d)
        safe_start = max(start_distance, minimum_depth)
        safe_current = max(current_distance, minimum_depth)
        return safe_start / safe_current

    @staticmethod
    def flatten_ground_point(point_3d):
        flattened = np.array(point_3d, dtype=float).copy()
        flattened[1] = 0.0
        return flattened

    def ground_distance_scale_factor(self, current_point_3d, reference_point_3d, minimum_depth=1e-3):
        start_ground_point = self.flatten_ground_point(self.as_point_3d(reference_point_3d, planar_axes="xy"))
        current_ground_point = self.flatten_ground_point(self.as_point_3d(current_point_3d, planar_axes="xy"))
        observer_ground_point = self.flatten_ground_point(self._observer_point_3d)
        start_distance = np.linalg.norm(start_ground_point - observer_ground_point)
        current_distance = np.linalg.norm(current_ground_point - observer_ground_point)
        safe_start = max(start_distance, minimum_depth)
        safe_current = max(current_distance, minimum_depth)
        return safe_start / safe_current

    @staticmethod
    def compute_penetrating_cone_state(
        body_axis_point_3d,
        altitude,
        max_altitude=4.0,
        apex_penetration=2.0,
    ):
        body_axis_point_3d = Space3D.as_point_3d(body_axis_point_3d, planar_axes="xy")
        altitude = max(float(altitude), 0.0)
        max_altitude = max(float(max_altitude), 1e-6)
        apex_penetration = max(float(apex_penetration), 1e-6)

        altitude_ratio = np.clip(altitude / max_altitude, 0.0, 1.0)
        ground_center_point_3d = np.array(
            [
                body_axis_point_3d[0],
                0.0,
                body_axis_point_3d[2],
            ],
            dtype=float,
        )
        apex_point_3d = ground_center_point_3d + np.array([0.0, -apex_penetration, 0.0])
        ground_radius_scale = apex_penetration / (apex_penetration + altitude)
        body_radius_scale = 1.0

        return {
            "body_axis_point_3d": body_axis_point_3d.copy(),
            "ground_center_point_3d": ground_center_point_3d,
            "apex_point_3d": apex_point_3d,
            "altitude_ratio": altitude_ratio,
            "ground_radius_scale": float(ground_radius_scale),
            "body_radius_scale": float(body_radius_scale),
            "apex_penetration": apex_penetration,
            "axis_depth_drift": 0.0,
            "axis_vector_3d": (ground_center_point_3d - body_axis_point_3d).copy(),
        }
