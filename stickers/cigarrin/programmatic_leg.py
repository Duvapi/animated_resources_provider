import numpy as np

from manim import Dot, VGroup


class ProgrammaticLeg(VGroup):
    """Articulated leg built from SVG segment templates and pivot references."""

    def __init__(self, upper_template, lower_template, hip_pivot, **kwargs):
        super().__init__(**kwargs)
        self.hip_pivot = hip_pivot
        self.upper_segment = upper_template.copy()
        self.lower_segment = lower_template.copy()

        segment_color = self.upper_segment.get_stroke_color()
        upper_length = np.linalg.norm(
            self.upper_segment.get_end() - self.upper_segment.get_start()
        )
        lower_length = np.linalg.norm(
            self.lower_segment.get_end() - self.lower_segment.get_start()
        )
        joint_radius = 0.13 * min(upper_length, lower_length)

        self.knee_cover = Dot(
            self.upper_segment.get_end(),
            radius=joint_radius,
            fill_color=segment_color,
            fill_opacity=1.0,
            stroke_width=0,
        )
        self.knee_cover.set_z_index(2)

        self.add(self.upper_segment, self.lower_segment, self.knee_cover)

    def apply_pose(self, upper_angle=0.0, lower_angle=0.0):
        hip_point = self.hip_pivot.get_center()
        self.upper_segment.shift(hip_point - self.upper_segment.get_start())
        self.upper_segment.rotate(upper_angle, about_point=hip_point)

        knee_point = self.upper_segment.get_end()
        self.lower_segment.shift(knee_point - self.lower_segment.get_start())
        self.lower_segment.rotate(lower_angle, about_point=knee_point)

        self.knee_cover.move_to(knee_point)
