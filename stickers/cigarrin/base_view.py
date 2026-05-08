import numpy as np
from manim import VGroup

from stickers.lifecycle import LoopableStickerMixin
from stickers.cigarrin.ground_plane import GroundPlane
from stickers.svg_hierarchy_mobject import HierarchicalSVGMobject


class BaseCigarrinView(VGroup, LoopableStickerMixin):
    """Base class for SVG-backed Cigarrin views."""

    VIEW_NAME = "base"
    ASSET_PATH = None

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.ASSET_PATH is None:
            raise ValueError("ASSET_PATH must be defined in Cigarrin view subclasses.")

        self.svg = HierarchicalSVGMobject(str(self.ASSET_PATH))
        self._setup_elements()
        self._apply_styles()
        self._setup_dynamics()
        self._setup_shadow_projection()
        self.add(self.shadow, self.character_group)

    def _setup_elements(self):
        raise NotImplementedError

    def _apply_styles(self):
        self.reference_group.set_opacity(0)

    def _setup_dynamics(self):
        pass

    def _setup_shadow_projection(self):
        self.ground_plane = GroundPlane(self.shadow.get_center()[1])
        self._shadow_base_opacity = self.shadow.get_fill_opacity()
        self._shadow_reference_altitude = max(
            abs(self.character_group.get_bottom()[1] - self.ground_plane.ground_y),
            0.8,
        )

    def set_ground_y(self, ground_y: float):
        self.ground_plane.configure(ground_y=ground_y)
        self._shadow_reference_altitude = max(
            abs(self.character_group.get_bottom()[1] - self.ground_plane.ground_y),
            0.8,
        )
        self.shadow.shift(
            np.array([0.0, self.ground_plane.ground_y - self.shadow.get_center()[1], 0.0])
        )
        return self

    def get_ground_y(self) -> float:
        return self.ground_plane.ground_y

    def configure_ground_projection(
        self,
        ground_y=None,
        horizon_y=None,
        observer_point_3d=None,
        depth_near=None,
        depth_far=None,
        shadow_width_gain=None,
        shadow_height_loss=None,
        min_shadow_height_scale=None,
        shadow_opacity_falloff=None,
        min_shadow_opacity_factor=None,
        max_altitude_ratio=None,
    ):
        if ground_y is not None:
            self.set_ground_y(ground_y)
        self.ground_plane.configure(
            horizon_y=horizon_y,
            observer_point_3d=observer_point_3d,
            depth_near=depth_near,
            depth_far=depth_far,
            shadow_width_gain=shadow_width_gain,
            shadow_height_loss=shadow_height_loss,
            min_shadow_height_scale=min_shadow_height_scale,
            shadow_opacity_falloff=shadow_opacity_falloff,
            min_shadow_opacity_factor=min_shadow_opacity_factor,
            max_altitude_ratio=max_altitude_ratio,
        )
        return self

    def get_projected_ground_y(self, depth_z=None) -> float:
        return self.ground_plane.projected_y(depth_z)

    def get_shadow_anchor_x(self) -> float:
        return self.get_primary_anchor()[0]

    def get_ground_contact_point(self):
        return self.character_group.get_bottom()

    def get_altitude_above_ground(self) -> float:
        return max(self.get_ground_contact_point()[1] - self.ground_plane.ground_y, 0.0)

    def align_ground_contact_to_ground(self, depth_z=None):
        target_ground_y = self.get_projected_ground_y(depth_z)
        contact_point = self.get_ground_contact_point()
        self.character_group.shift(
            np.array([0.0, target_ground_y - contact_point[1], 0.0])
        )
        return self

    def compute_body_projection_state(
        self,
        body_axis_point_3d=None,
        anchor_x=None,
        altitude=None,
        depth_z=None,
        opacity_scale=1.0,
        ground_point_3d=None,
        reference_depth_z=None,
    ):
        from stickers.cigarrin.space_3d import Space3D

        if anchor_x is None:
            anchor_x = self.get_shadow_anchor_x()
        if altitude is None:
            altitude = self.get_altitude_above_ground()
        if depth_z is None:
            depth_z = 0.0

        if body_axis_point_3d is None:
            body_axis_point_3d = np.array([anchor_x, self.ground_plane.ground_y + altitude, depth_z])
        else:
            body_axis_point_3d = Space3D.as_point_3d(body_axis_point_3d)

        body_perspective_scale = 1.0
        if reference_depth_z is not None:
            observer = self.ground_plane.get_observer_point_3d()
            body_perspective_scale = Space3D(observer).distance_scale_factor(
                current_point_3d=body_axis_point_3d,
                reference_point_3d=np.array([body_axis_point_3d[0], body_axis_point_3d[1], reference_depth_z]),
            )

        cone_state = Space3D.compute_penetrating_cone_state(
            body_axis_point_3d=body_axis_point_3d,
            altitude=altitude,
            max_altitude=self._shadow_reference_altitude,
            apex_penetration=self._shadow_reference_altitude * 1.5,
        )

        shadow_info = self.ground_plane.shadow_projection(
            altitude=altitude,
            reference_altitude=self._shadow_reference_altitude,
            depth_z=body_axis_point_3d[2],
            opacity_scale=opacity_scale,
            anchor_x=anchor_x,
        )

        projected_body_point = self.ground_plane.project_ground_point(body_axis_point_3d)

        return {
            "projected_body_point": projected_body_point,
            "body_perspective_scale": body_perspective_scale,
            "cone": cone_state,
            "shadow": shadow_info,
        }

    def project_shadow(
        self,
        anchor_x=None,
        altitude=None,
        opacity_scale=1.0,
        depth_z=None,
        ground_point_3d=None,
        reference_depth_z=None,
    ):
        projection_state = self.compute_body_projection_state(
            anchor_x=anchor_x,
            altitude=altitude,
            depth_z=depth_z,
            opacity_scale=opacity_scale,
            ground_point_3d=ground_point_3d,
            reference_depth_z=reference_depth_z,
        )
        projection = projection_state["shadow"]
        shadow_center = self.shadow.get_center()
        
        # Usamos el punto proyectado calculado para alinear la sombra en X
        target_x = projection["projected_point"][0]

        self.shadow.shift(
            np.array(
                [
                    target_x - shadow_center[0],
                    projection["projected_y"] - shadow_center[1],
                    0.0,
                ]
            )
        )
        self.shadow.scale(
            projection["scale"],
            about_point=self.shadow.get_center(),
        )
        self.shadow.set_opacity(self._shadow_base_opacity * projection["opacity_factor"])
        return self

    def get_view_name(self) -> str:
        return self.VIEW_NAME

    def get_primary_anchor(self):
        if hasattr(self, "centro_torax"):
            return self.centro_torax.get_center()
        return self.get_center()

    def supports_ability(self, ability: str) -> bool:
        return hasattr(self, f"get_{ability}_animation")
