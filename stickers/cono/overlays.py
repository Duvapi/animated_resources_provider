from manim import GRAY_B, LEFT, MathTex, UP, VGroup, always_redraw, DashedLine


class ConeDimensionOverlay(VGroup):
    def __init__(
        self,
        cone,
        show_outer_height=True,
        show_outer_radius=True,
        show_inner_height=True,
        show_inner_radius=True,
        scale_factor=0.5,
        buff=0.08,
        outer_color=GRAY_B,
        outer_dash_length=0.06,
        outer_height_gap=0.18,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.cone = cone
        self.buff = buff
        self.outer_color = outer_color
        self.outer_dash_length = outer_dash_length
        self.outer_height_gap = outer_height_gap

        self.cone.show_internal_labels = False

        self.outer_height_line = None
        self.outer_radius_line = None
        self.label_H = None
        self.label_R = None
        self.label_h = None
        self.label_r = None

        if show_outer_height:
            self.outer_height_line = always_redraw(self._build_outer_height_line)
            self.label_H = MathTex("H=4").scale(scale_factor)
            self.label_H.add_updater(self._update_outer_height_label)
            self.add(self.outer_height_line, self.label_H)

        if show_outer_radius:
            self.outer_radius_line = always_redraw(self._build_outer_radius_line)
            self.label_R = MathTex("R=2").scale(scale_factor)
            self.label_R.add_updater(self._update_outer_radius_label)
            self.add(self.outer_radius_line, self.label_R)

        if show_inner_height:
            self.label_h = MathTex("h").scale(scale_factor)
            self.label_h.add_updater(self._update_inner_height_label)
            self.add(self.label_h)

        if show_inner_radius:
            self.label_r = MathTex("r").scale(scale_factor)
            self.label_r.add_updater(self._update_inner_radius_label)
            self.add(self.label_r)

    def _build_outer_height_line(self):
        start, end = self.cone.get_outer_height_segment()
        x_coord = self.cone.contorno.get_left()[0] - self.outer_height_gap
        start[0] = x_coord
        end[0] = x_coord
        line = DashedLine(
            start,
            end,
            color=self.outer_color,
            dash_length=self.outer_dash_length,
            stroke_width=2.2,
        )
        line.set_stroke(opacity=self.cone.get_dimension_overlay_opacity())
        return line

    def _build_outer_radius_line(self):
        start, end = self.cone.get_outer_radius_segment()
        line = DashedLine(
            start,
            end,
            color=self.outer_color,
            dash_length=self.outer_dash_length,
            stroke_width=2.2,
        )
        line.set_stroke(opacity=self.cone.get_dimension_overlay_opacity())
        return line

    def _update_outer_height_label(self, mob):
        if self.outer_height_line is None:
            return
        mob.next_to(self.outer_height_line, LEFT, buff=self.buff)
        mob.set_opacity(self.cone.get_dimension_overlay_opacity())

    def _update_outer_radius_label(self, mob):
        if self.outer_radius_line is None:
            return
        mob.next_to(self.outer_radius_line, UP, buff=self.buff)
        mob.set_opacity(self.cone.get_dimension_overlay_opacity())

    def _update_inner_height_label(self, mob):
        mob.next_to(self.cone.altura, LEFT, buff=self.buff)
        mob.set_opacity(self.cone.get_dimension_overlay_opacity())

    def _update_inner_radius_label(self, mob):
        mob.next_to(self.cone.radio, UP, buff=self.buff)
        mob.set_opacity(self.cone.get_dimension_overlay_opacity())
