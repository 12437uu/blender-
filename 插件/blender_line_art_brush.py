bl_info = {
    "name": "Line Art Suite (线描笔刷插件)",
    "author": "Antigravity",
    "version": (1, 0, 0),
    "blender": (2, 80, 0),
    "location": "3D Viewport / Image Editor (Texture Paint) > Sidebar (N) > Line Art & Brush Bar",
    "description": "Cross-version Line Art & Etching brushes for Texture Paint (2.8x - 5.3+): crisp G-pen, fine etching hatching, light sketch, dry ink, ink smudge, and ink swatches.",
    "category": "Paint",
}

import bpy
from bpy.types import Operator, Panel, PropertyGroup
from bpy.props import FloatProperty, PointerProperty, StringProperty


LA_TEX_NAME = "LA_Dry_Ink_Tex"


def get_or_create_ink_texture():
    """Create or return a subtle dry-ink paper texture."""
    tex = bpy.data.textures.get(LA_TEX_NAME)
    if tex is None:
        tex = bpy.data.textures.new(name=LA_TEX_NAME, type='STUCCI')
        try:
            tex.noise_scale = 0.03
            tex.noise_depth = 3
            tex.stucci_type = 'WALL_IN'
            tex.turbulence = 2.5
        except Exception:
            pass
    return tex


def set_la_falloff_curve(brush, mode="CRISP"):
    """Configure brush falloff curve for razor-sharp ink lines or soft ink wash."""
    try:
        brush.curve_preset = 'CUSTOM'
        curve = brush.curve.curves[0]
        points = curve.points

        while len(points) > 2:
            points.remove(points[-1])

        if mode == "CRISP":
            points[0].location = (0.0, 1.0)
            points[1].location = (1.0, 0.0)
            p_mid = points.new(0.85, 0.94)
            p_mid.handle_type = 'AUTO'
        else:  # SOFT
            points[0].location = (0.0, 1.0)
            points[1].location = (1.0, 0.0)
            p_mid = points.new(0.45, 0.55)
            p_mid.handle_type = 'AUTO'

        brush.curve.update()
    except Exception:
        pass


def set_brush_blend_safe(brush, blend):
    """Set brush blend mode safely across all Blender versions (MUL vs MULTIPLY)."""
    if not hasattr(brush, "blend"):
        return
    enum_items = brush.bl_rna.properties["blend"].enum_items
    if blend in enum_items:
        brush.blend = blend
    elif blend == 'MULTIPLY' and 'MUL' in enum_items:
        brush.blend = 'MUL'
    elif blend == 'MUL' and 'MULTIPLY' in enum_items:
        brush.blend = 'MULTIPLY'
    else:
        brush.blend = 'MIX'


def configure_la_brush(
    name,
    image_tool='DRAW',
    blend='MIX',
    strength=0.90,
    size=12,
    spacing=3,
    jitter=0.0,
    use_pressure_strength=True,
    use_pressure_size=True,
    falloff_mode="CRISP",
    use_dry_tex=False,
    color=(0.06, 0.06, 0.08),
):
    """Create or update a Texture Paint line art brush."""
    brush = bpy.data.brushes.get(name)
    if brush is None:
        brush = bpy.data.brushes.new(name=name, mode='TEXTURE_PAINT')

    brush.use_paint_image = True
    if hasattr(brush, "image_tool"):
        brush.image_tool = image_tool
    set_brush_blend_safe(brush, blend)

    brush.strength = strength
    brush.size = size
    brush.spacing = spacing
    brush.jitter = jitter
    brush.use_pressure_strength = use_pressure_strength
    brush.use_pressure_size = use_pressure_size
    brush.color = color
    if hasattr(brush, "use_alpha"):
        brush.use_alpha = True

    set_la_falloff_curve(brush, mode=falloff_mode)

    if use_dry_tex:
        tex = get_or_create_ink_texture()
        brush.texture_slot.texture = tex
        if hasattr(brush.texture_slot, "map_mode"):
            brush.texture_slot.map_mode = 'TILED'
        if hasattr(brush.texture_slot, "use_random"):
            brush.texture_slot.use_random = True
    else:
        brush.texture_slot.texture = None

    if hasattr(brush, "asset_mark"):
        try:
            brush.asset_mark()
        except Exception:
            pass
    brush.use_fake_user = True
    return brush


def create_all_la_brushes():
    """Create the full set of line art brushes in bpy.data.brushes."""
    brushes = [
        configure_la_brush(
            name="LA_G_Pen (线描G笔主轮廓)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.92,
            size=14,
            spacing=3,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=True,
            falloff_mode="CRISP",
            use_dry_tex=False,
            color=(0.06, 0.06, 0.08),
        ),
        configure_la_brush(
            name="LA_Fine_Etching (线描铜版细线)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.85,
            size=6,
            spacing=2,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=True,
            falloff_mode="CRISP",
            use_dry_tex=False,
            color=(0.12, 0.09, 0.07),
        ),
        configure_la_brush(
            name="LA_Sketch_Lead (线描淡墨起稿)",
            image_tool='DRAW',
            blend='MUL',
            strength=0.30,
            size=10,
            spacing=4,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=True,
            falloff_mode="CRISP",
            use_dry_tex=False,
            color=(0.35, 0.36, 0.40),
        ),
        configure_la_brush(
            name="LA_Dry_Ink (线描枯笔飞白)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.75,
            size=18,
            spacing=6,
            jitter=0.03,
            use_pressure_strength=True,
            use_pressure_size=True,
            falloff_mode="CRISP",
            use_dry_tex=True,
            color=(0.08, 0.08, 0.10),
        ),
        configure_la_brush(
            name="LA_Ink_Smudge (线描淡墨晕染)",
            image_tool='SMEAR',
            blend='MIX',
            strength=0.40,
            size=24,
            spacing=4,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=True,
            falloff_mode="SOFT",
            use_dry_tex=False,
            color=(0.5, 0.5, 0.5),
        ),
        configure_la_brush(
            name="LA_White_Correction (线描高光修正)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.95,
            size=10,
            spacing=3,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=True,
            falloff_mode="CRISP",
            use_dry_tex=False,
            color=(1.0, 1.0, 1.0),
        ),
    ]
    return brushes


def activate_brush_safe(context, brush):
    """Activate a brush in Texture Paint, compatible with both Blender <=4.2 and 4.3+/5.x."""
    ipaint = context.tool_settings.image_paint if context.tool_settings else None
    if not ipaint or not brush:
        return
    try:
        ipaint.brush = brush
    except AttributeError:
        active = ipaint.brush
        if active and active != brush:
            if hasattr(active, "image_tool") and hasattr(brush, "image_tool"):
                active.image_tool = brush.image_tool
            if hasattr(active, "blend") and hasattr(brush, "blend"):
                set_brush_blend_safe(active, brush.blend)
            active.strength = brush.strength
            active.size = brush.size
            active.spacing = brush.spacing
            active.jitter = brush.jitter
            active.use_pressure_strength = brush.use_pressure_strength
            active.use_pressure_size = brush.use_pressure_size
            if hasattr(active, "use_alpha"):
                active.use_alpha = brush.use_alpha
            active.texture_slot.texture = brush.texture_slot.texture
            if hasattr(active.texture_slot, "map_mode"):
                active.texture_slot.map_mode = brush.texture_slot.map_mode
            if hasattr(active.texture_slot, "use_random"):
                active.texture_slot.use_random = brush.texture_slot.use_random


class LA_OT_InitBrushes(Operator):
    """Initialize or reset all Line Art Brushes in Texture Paint"""
    bl_idname = "la.init_brushes"
    bl_label = "初始化/重置线描笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        brushes = create_all_la_brushes()
        activate_brush_safe(context, brushes[0])
        self.report({'INFO'}, f"已创建 {len(brushes)} 款线描笔刷，可在面板或笔刷栏中选用")
        return {'FINISHED'}


class LA_OT_SelectBrush(Operator):
    """Select a specific Line Art Brush"""
    bl_idname = "la.select_brush"
    bl_label = "选择线描笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    brush_name: StringProperty()

    def execute(self, context):
        brush = bpy.data.brushes.get(self.brush_name)
        if brush is None:
            create_all_la_brushes()
            brush = bpy.data.brushes.get(self.brush_name)

        activate_brush_safe(context, brush)
        return {'FINISHED'}


class LA_OT_SetInkColor(Operator):
    """Quickly set active line art brush ink color"""
    bl_idname = "la.set_ink_color"
    bl_label = "切换墨色"
    bl_options = {'REGISTER', 'UNDO'}

    r: FloatProperty()
    g: FloatProperty()
    b: FloatProperty()

    def execute(self, context):
        ipaint = context.tool_settings.image_paint if context.tool_settings else None
        if ipaint and ipaint.brush:
            ipaint.brush.color = (self.r, self.g, self.b)
        return {'FINISHED'}


def draw_la_panel(layout, context):
    ipaint = context.tool_settings.image_paint
    active_brush = ipaint.brush if ipaint else None

    row = layout.row()
    row.scale_y = 1.3
    row.operator("la.init_brushes", icon='BRUSH_DATA')

    box = layout.box()
    box.label(text="线描笔刷预设 (Line Art Presets):", icon='PRESET')
    preset_names = [
        ("LA_G_Pen (线描G笔主轮廓)", "G笔主轮廓 (G-Pen)"),
        ("LA_Fine_Etching (线描铜版细线)", "铜版细线 (Fine Etching)"),
        ("LA_Sketch_Lead (线描淡墨起稿)", "淡墨起稿 (Sketch Lead)"),
        ("LA_Dry_Ink (线描枯笔飞白)", "枯笔飞白 (Dry Ink)"),
        ("LA_Ink_Smudge (线描淡墨晕染)", "淡墨晕染 (Ink Smudge)"),
        ("LA_White_Correction (线描高光修正)", "高光修正 (White)"),
    ]
    for b_name, label in preset_names:
        is_active = active_brush and active_brush.name == b_name
        op = box.operator(
            "la.select_brush",
            text=label,
            depress=is_active,
            icon='RADIOBUT_ON' if is_active else 'RADIOBUT_OFF',
        )
        op.brush_name = b_name

    box_sw = layout.box()
    box_sw.label(text="经典墨色板 (Ink Swatches):", icon='COLOR')
    row_sw = box_sw.row(align=True)
    swatches = [
        ("墨黑", (0.06, 0.06, 0.08)),
        ("深褐", (0.18, 0.12, 0.09)),
        ("冷灰", (0.35, 0.36, 0.40)),
        ("青墨", (0.12, 0.18, 0.24)),
        ("白", (1.0, 1.0, 1.0)),
    ]
    for s_label, (r, g, b) in swatches:
        op = row_sw.operator("la.set_ink_color", text=s_label)
        op.r, op.g, op.b = r, g, b

    if active_brush:
        box2 = layout.box()
        box2.label(text="当前笔刷参数 (Active Brush):", icon='SETTINGS')
        box2.prop(active_brush, "size", text="笔尖粗细 (Size)")
        box2.prop(active_brush, "strength", text="墨色浓度 (Strength)")
        box2.prop(active_brush, "spacing", text="线条连贯度 (Spacing)")
        box2.prop(active_brush, "use_pressure_size", text="压感控制粗细 (Pressure)")
        if hasattr(active_brush, "use_smooth_stroke"):
            box2.prop(active_brush, "use_smooth_stroke", text="防抖稳线 (Stabilize)")
            if active_brush.use_smooth_stroke:
                box2.prop(active_brush, "smooth_stroke_radius", text="稳线半径 (Radius)")
                box2.prop(active_brush, "smooth_stroke_factor", text="稳线平滑度 (Factor)")


class LA_PT_Panel_3D(Panel):
    """Line Art Panel in 3D Viewport Texture Paint"""
    bl_label = "线描笔刷 (Line Art)"
    bl_idname = "LA_PT_panel_3d"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Line Art"
    bl_context = "imagepaint"

    def draw(self, context):
        draw_la_panel(self.layout, context)


class LA_PT_Panel_2D(Panel):
    """Line Art Panel in Image Editor Paint"""
    bl_label = "线描笔刷 (Line Art)"
    bl_idname = "LA_PT_panel_2d"
    bl_space_type = 'IMAGE_EDITOR'
    bl_region_type = 'UI'
    bl_category = "Line Art"
    bl_context = "paint"

    def draw(self, context):
        draw_la_panel(self.layout, context)


classes = (
    LA_OT_InitBrushes,
    LA_OT_SelectBrush,
    LA_OT_SetInkColor,
    LA_PT_Panel_3D,
    LA_PT_Panel_2D,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
