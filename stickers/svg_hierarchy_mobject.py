from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable

import numpy as np
import svgelements as se
from manim import DOWN, LEFT, RIGHT, SVGMobject, UP, VGroup, VMobject, logger
from manim.utils.color import ManimColor, rgb_to_color


class HierarchicalSVGMobject(SVGMobject):
    """SVGMobject variant that preserves SVG <g> hierarchy and ids."""

    def __init__(self, *args, **kwargs):
        self._id_map: dict[str, VMobject] = {}
        self._gradient_map = self._load_gradient_map(
            kwargs.get("file_name") or (args[0] if args else None)
        )
        super().__init__(*args, **kwargs)
        self._rebuild_id_map()

    def get_by_id(self, element_id: str) -> VMobject:
        """Return a converted mobject by SVG id."""
        if element_id not in self._id_map:
            available = ", ".join(sorted(self._id_map))
            raise KeyError(
                f"SVG id '{element_id}' not found. Available ids: {available}"
            )
        return self._id_map[element_id]

    def list_ids(self) -> list[str]:
        """Return all registered SVG ids."""
        return sorted(self._id_map)

    def get_mobjects_from(self, svg: se.SVG | se.Group) -> list[VMobject]:
        result: list[VMobject] = []
        for shape in svg:
            if isinstance(shape, se.Group):
                child_mobjects = self.get_mobjects_from(shape)
                if not child_mobjects:
                    continue
                mob = VGroup(*child_mobjects)
                if isinstance(shape, se.Transformable) and shape.apply:
                    self.handle_transform(mob, shape.transform)
                self._register_shape_id(mob, shape)
                result.append(mob)
                continue

            if isinstance(shape, se.Path):
                mob = self.path_to_mobject(shape)
            elif isinstance(shape, se.SimpleLine):
                mob = self.line_to_mobject(shape)
            elif isinstance(shape, se.Rect):
                mob = self.rect_to_mobject(shape)
            elif isinstance(shape, (se.Circle, se.Ellipse)):
                mob = self.ellipse_to_mobject(shape)
            elif isinstance(shape, se.Polygon):
                mob = self.polygon_to_mobject(shape)
            elif isinstance(shape, se.Polyline):
                mob = self.polyline_to_mobject(shape)
            elif isinstance(shape, se.Text):
                mob = self.text_to_mobject(shape)
            elif isinstance(shape, se.Use) or type(shape) is se.SVGElement:
                continue
            else:
                logger.warning(f"Unsupported element type: {type(shape)}")
                continue

            if mob is None or not mob.has_points():
                continue

            self.apply_style_to_mobject(mob, shape)
            if isinstance(shape, se.Transformable) and shape.apply:
                self.handle_transform(mob, shape.transform)
            self._register_shape_id(mob, shape)
            result.append(mob)

        return result

    def _register_shape_id(self, mob: VMobject, shape: se.SVGElement) -> None:
        shape_id = getattr(shape, "id", None)
        if shape_id:
            setattr(mob, "svg_id", shape_id)
            self._id_map[shape_id] = mob

    def _iter_all_submobjects(self, mobjects: Iterable[VMobject]):
        for mob in mobjects:
            yield mob
            if mob.submobjects:
                yield from self._iter_all_submobjects(mob.submobjects)

    def _rebuild_id_map(self) -> None:
        self._id_map = {}
        for mob in self._iter_all_submobjects(self.submobjects):
            shape_id = getattr(mob, "svg_id", None)
            if shape_id:
                self._id_map[shape_id] = mob

    def apply_style_to_mobject(self, mob: VMobject, shape: se.GraphicObject) -> VMobject:
        """Apply SVG style information, approximating unsupported gradients."""
        fill_ref = shape.values.get("fill")
        stroke_ref = shape.values.get("stroke")
        stroke_color = self._resolve_color_value(stroke_ref, shape.stroke.hexrgb)
        fill_color = self._resolve_color_value(fill_ref, shape.fill.hexrgb)

        mob.set_style(
            stroke_width=shape.stroke_width,
            stroke_color=stroke_color,
            stroke_opacity=shape.stroke.opacity,
            fill_color=fill_color,
            fill_opacity=shape.fill.opacity,
        )

        gradient_id = self._extract_url_id(fill_ref)
        gradient_data = self._gradient_map.get(gradient_id)
        if gradient_data:
            mob.set_fill(
                color=gradient_data["mid_color"],
                opacity=gradient_data["mid_opacity"],
            )
            mob.set_sheen(
                gradient_data["sheen_factor"],
                direction=gradient_data["direction"],
                family=False,
            )
        return mob

    @staticmethod
    def _extract_url_id(value: str | None) -> str | None:
        if not value:
            return None
        match = re.fullmatch(r"url\(#([^)]+)\)", value.strip())
        return match.group(1) if match else None

    @staticmethod
    def _parse_style_attr(style: str | None) -> dict[str, str]:
        if not style:
            return {}
        result = {}
        for chunk in style.split(";"):
            if ":" not in chunk:
                continue
            key, value = chunk.split(":", 1)
            result[key.strip()] = value.strip()
        return result

    @classmethod
    def _resolve_stop_color(cls, element: ET.Element) -> str | None:
        style = cls._parse_style_attr(element.attrib.get("style"))
        return (
            element.attrib.get("stop-color")
            or style.get("stop-color")
            or element.attrib.get("fill")
            or style.get("fill")
        )

    @classmethod
    def _resolve_stop_opacity(cls, element: ET.Element) -> float:
        style = cls._parse_style_attr(element.attrib.get("style"))
        raw = element.attrib.get("stop-opacity") or style.get("stop-opacity") or "1"
        try:
            return float(raw)
        except ValueError:
            return 1.0

    @staticmethod
    def _gradient_direction(x1: str, y1: str, x2: str, y2: str):
        def parse_coord(raw: str) -> float:
            raw = raw.strip()
            if raw.endswith("%"):
                return float(raw[:-1]) / 100.0
            return float(raw)

        try:
            dx = parse_coord(x2) - parse_coord(x1)
            dy = parse_coord(y2) - parse_coord(y1)
        except ValueError:
            return DOWN

        if abs(dx) >= abs(dy):
            return RIGHT if dx >= 0 else LEFT
        return UP if dy >= 0 else DOWN

    @staticmethod
    def _blend_colors(start: str, end: str, weight: float):
        start_rgb = ManimColor(start).to_rgb()
        end_rgb = ManimColor(end).to_rgb()
        mixed = (1.0 - weight) * start_rgb + weight * end_rgb
        return rgb_to_color(np.clip(mixed, 0.0, 1.0))

    @classmethod
    def _build_gradient_data(cls, element: ET.Element) -> dict[str, object] | None:
        stops = []
        for stop in element.findall(".//{*}stop"):
            color = cls._resolve_stop_color(stop)
            if not color:
                continue
            stops.append((color, cls._resolve_stop_opacity(stop)))

        if len(stops) < 2:
            return None

        start_color, start_opacity = stops[0]
        end_color, end_opacity = stops[-1]
        start_rgb = ManimColor(start_color).to_rgb()
        end_rgb = ManimColor(end_color).to_rgb()
        contrast = float(np.linalg.norm(end_rgb - start_rgb))
        return {
            "mid_color": cls._blend_colors(start_color, end_color, 0.45),
            "mid_opacity": 0.5 * (start_opacity + end_opacity),
            "direction": cls._gradient_direction(
                element.attrib.get("x1", "0%"),
                element.attrib.get("y1", "0%"),
                element.attrib.get("x2", "0%"),
                element.attrib.get("y2", "100%"),
            ),
            "sheen_factor": min(0.35, max(0.08, 0.55 * contrast)),
        }

    @classmethod
    def _load_gradient_map(cls, file_name: str | Path | None) -> dict[str, dict[str, object]]:
        if not file_name:
            return {}

        try:
            root = ET.parse(Path(file_name)).getroot()
        except (ET.ParseError, OSError):
            return {}

        gradient_map: dict[str, dict[str, object]] = {}
        for gradient in root.findall(".//{*}linearGradient"):
            gradient_id = gradient.attrib.get("id")
            gradient_data = cls._build_gradient_data(gradient)
            if gradient_id and gradient_data:
                gradient_map[gradient_id] = gradient_data
        return gradient_map

    def _resolve_color_value(self, raw_value: str | None, fallback_hex: str):
        gradient_id = self._extract_url_id(raw_value)
        if gradient_id and gradient_id in self._gradient_map:
            return self._gradient_map[gradient_id]["mid_color"]
        return fallback_hex
