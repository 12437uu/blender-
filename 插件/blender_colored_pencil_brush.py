bl_info = {
    "name": "Colored Pencil Suite (彩铅笔刷插件)",
    "author": "Antigravity",
    "version": (1, 0, 0),
    "blender": (2, 80, 0),
    "location": "3D Viewport / Image Editor (Texture Paint) > Sidebar (N) > Colored Pencil & Brush Bar",
    "description": "Cross-version Colored Pencil brushes for Texture Paint (2.8x - 5.3+): fine hatching, wax/oil layering, burnish blending, stump soften, sharp detailing, and paper tooth.",
    "category": "Paint",
}

import bpy
from bpy.types import Operator, Panel, PropertyGroup
from bpy.props import FloatProperty, EnumProperty, PointerProperty, StringProperty


CP_TEX_NAME = "CP_Paper_Tooth_Tex"


def get_or_create_cp_texture(tooth_mode='FINE_TOOTH'):
    """Create or update a fine paper-tooth texture for colored pencil grain."""
    if tooth_mode == 'NONE':
        return None
    tex = bpy.data.textures.get(CP_TEX_NAME)
    if tex is None:
        tex = bpy.data.textures.new(name=CP_TEX_NAME, type='CLOUDS')
    try:
        if tooth_mode == 'FINE_TOOTH':
            tex.type = 'CLOUDS'
            tex.noise_scale = 0.025
            tex.noise_depth = 3
            tex.noise_type = 'HARD_NOISE'
        elif tooth_mode == 'MEDIUM_TOOTH':
            tex.type = 'STUCCI'
            tex.noise_scale = 0.045
            tex.noise_depth = 3
            tex.stucci_type = 'WALL_IN'
            tex.turbulence = 2.0
    except Exception:
        pass
    return tex


def set_cp_falloff_curve(brush, mode="PENCIL"):
    """Configure brush falloff curve for crisp pencil strokes or soft blending."""
    try:
        brush.curve_preset = 'CUSTOM'
        curve = brush.curve.curves[0]
        points = curve.points

        while len(points) > 2:
            points.remove(points[-1])

        if mode == "SHARP":
            points[0].location = (0.0, 1.0)
            points[1].location = (1.0, 0.0)
            p_mid = points.new(0.80, 0.90)
            p_mid.handle_type = 'AUTO'
        elif mode == "PENCIL":
            points[0].location = (0.0, 1.0)
            points[1].location = (1.0, 0.0)
            p_mid = points.new(0.60, 0.72)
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


def configure_cp_brush(
    name,
    image_tool='DRAW',
    blend='MIX',
    strength=0.40,
    size=28,
    spacing=6,
    jitter=0.02,
    use_pressure_strength=True,
    use_pressure_size=True,
    falloff_mode="PENCIL",
    use_paper_tex=True,
    color=(0.25, 0.52, 0.45),
):
    """Create or update a Texture Paint colored pencil brush."""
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

    set_cp_falloff_curve(brush, mode=falloff_mode)

    if use_paper_tex:
        tex = get_or_create_cp_texture('FINE_TOOTH')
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


def create_all_cp_brushes():
    """Create the full set of colored pencil brushes in bpy.data.brushes."""
    get_or_create_cp_texture('FINE_TOOTH')

    brushes = [
        configure_cp_brush(
            name="CP_Light_Hatch (彩铅轻盈排线)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.32,
            size=32,
            spacing=6,
            jitter=0.02,
            falloff_mode="PENCIL",
            use_paper_tex=True,
            color=(0.35, 0.62, 0.52),
        ),
        configure_cp_brush(
            name="CP_Rich_Layer (彩铅厚涂叠色)",
            image_tool='DRAW',
            blend='MUL',
            strength=0.38,
            size=26,
            spacing=5,
            jitter=0.01,
            falloff_mode="PENCIL",
            use_paper_tex=True,
            color=(0.78, 0.32, 0.28),
        ),
        configure_cp_brush(
            name="CP_Burnish_Blend (彩铅抛光融合)",
            image_tool='SMEAR',
            blend='MIX',
            strength=0.45,
            size=38,
            spacing=4,
            jitter=0.0,
            falloff_mode="SOFT",
            use_paper_tex=False,
            color=(0.5, 0.5, 0.5),
        ),
        configure_cp_brush(
            name="CP_Soften_Stump (彩铅纸擦笔柔化)",
            image_tool='SOFTEN',
            blend='MIX',
            strength=0.45,
            size=40,
            spacing=5,
            jitter=0.0,
            falloff_mode="SOFT",
            use_paper_tex=False,
            color=(0.5, 0.5, 0.5),
        ),
        configure_cp_brush(
            name="CP_Sharp_Detail (彩铅尖头刻画)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.80,
            size=8,
            spacing=3,
            jitter=0.0,
            falloff_mode="SHARP",
            use_paper_tex=False,
            color=(0.12, 0.14, 0.18),
        ),
        configure_cp_brush(
            name="CP_Highlight_Pencil (彩铅高光提亮)",
            image_tool='DRAW',
            blend='ADD',
            strength=0.55,
            size=12,
            spacing=4,
            jitter=0.0,
            falloff_mode="SHARP",
            use_paper_tex=False,
            color=(1.0, 0.98, 0.94),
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


class CP_OT_InitBrushes(Operator):
    """Initialize or reset all Colored Pencil Brushes in Texture Paint"""
    bl_idname = "cp.init_brushes"
    bl_label = "初始化/重置彩铅笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        brushes = create_all_cp_brushes()
        activate_brush_safe(context, brushes[0])
        self.report({'INFO'}, f"已创建 {len(brushes)} 款彩铅笔刷，可在面板或笔刷栏中选用")
        return {'FINISHED'}


class CP_OT_SelectBrush(Operator):
    """Select a specific Colored Pencil Brush"""
    bl_idname = "cp.select_brush"
    bl_label = "选择彩铅笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    brush_name: StringProperty()

    def execute(self, context):
        brush = bpy.data.brushes.get(self.brush_name)
        if brush is None:
            create_all_cp_brushes()
            brush = bpy.data.brushes.get(self.brush_name)

        activate_brush_safe(context, brush)
        return {'FINISHED'}


class CP_OT_SetSwatchColor(Operator):
    """Quickly set active colored pencil brush color from clean muted swatches"""
    bl_idname = "cp.set_swatch_color"
    bl_label = "切换彩铅色号"
    bl_options = {'REGISTER', 'UNDO'}

    r: FloatProperty()
    g: FloatProperty()
    b: FloatProperty()

    def execute(self, context):
        ipaint = context.tool_settings.image_paint if context.tool_settings else None
        if ipaint and ipaint.brush:
            ipaint.brush.color = (self.r, self.g, self.b)
        return {'FINISHED'}


class CP_OT_LoadCustomPaper(Operator):
    """Load an external paper-tooth image for colored pencil grain"""
    bl_idname = "cp.load_custom_paper"
    bl_label = "导入自定义纸纹图片"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: StringProperty(subtype="FILE_PATH")

    def execute(self, context):
        if not self.filepath:
            return {'CANCELLED'}
        img = bpy.data.images.load(self.filepath, check_existing=True)
        tex = get_or_create_cp_texture('FINE_TOOTH')
        tex.type = 'IMAGE'
        tex.image = img
        self.report({'INFO'}, f"已应用自定义纸纹: {img.name}")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class CP_Properties(PropertyGroup):
    def update_tooth_mode(self, context):
        tex = get_or_create_cp_texture(self.tooth_mode)
        ipaint = context.tool_settings.image_paint if context.tool_settings else None
        if ipaint and ipaint.brush:
            ipaint.brush.texture_slot.texture = tex

    def update_tooth_scale(self, context):
        tex = bpy.data.textures.get(CP_TEX_NAME)
        if tex and hasattr(tex, "noise_scale"):
            tex.noise_scale = self.tooth_scale

    tooth_mode: EnumProperty(
        name="纸纹粗细 (Paper Tooth)",
        items=[
            ('FINE_TOOTH', "细纹素描纸 (Fine)", "干净细腻的彩铅纸纹"),
            ('MEDIUM_TOOTH', "中粗彩铅纸 (Medium)", "颗粒感更明显的纸面"),
            ('NONE', "纯滑抛光 (Smooth)", "无颗粒，适合毛发/皮肤抛光"),
        ],
        default='FINE_TOOTH',
        update=update_tooth_mode,
    )

    tooth_scale: FloatProperty(
        name="纸纹颗粒大小 (Scale)",
        description="调整彩铅纸纹颗粒细腻度",
        default=0.025,
        min=0.005,
        max=0.2,
        update=update_tooth_scale,
    )


def draw_cp_panel(layout, context):
    scene = context.scene
    cp_props = scene.cp_props
    ipaint = context.tool_settings.image_paint
    active_brush = ipaint.brush if ipaint else None

    row = layout.row()
    row.scale_y = 1.3
    row.operator("cp.init_brushes", icon='BRUSH_DATA')

    box = layout.box()
    box.label(text="彩铅笔刷预设 (Pencil Presets):", icon='PRESET')
    preset_names = [
        ("CP_Light_Hatch (彩铅轻盈排线)", "轻盈排线 (Light Hatch)"),
        ("CP_Rich_Layer (彩铅厚涂叠色)", "厚涂叠色 (Rich Layer)"),
        ("CP_Burnish_Blend (彩铅抛光融合)", "抛光融合/涂抹 (Burnish)"),
        ("CP_Soften_Stump (彩铅纸擦笔柔化)", "纸擦笔柔化 (Stump)"),
        ("CP_Sharp_Detail (彩铅尖头刻画)", "尖头刻画 (Sharp Detail)"),
        ("CP_Highlight_Pencil (彩铅高光提亮)", "高光提亮 (Highlight)"),
    ]
    for b_name, label in preset_names:
        is_active = active_brush and active_brush.name == b_name
        op = box.operator(
            "cp.select_brush",
            text=label,
            depress=is_active,
            icon='RADIOBUT_ON' if is_active else 'RADIOBUT_OFF',
        )
        op.brush_name = b_name

    box_sw = layout.box()
    box_sw.label(text="高级彩铅常用色板 (Swatches):", icon='COLOR')
    row_sw = box_sw.row(align=True)
    swatches = [
        ("象牙", (0.98, 0.95, 0.88)),
        ("肉粉", (0.92, 0.75, 0.68)),
        ("暖灰", (0.58, 0.54, 0.50)),
        ("灰绿", (0.42, 0.56, 0.48)),
        ("熟褐", (0.45, 0.28, 0.20)),
        ("炭黑", (0.12, 0.13, 0.16)),
    ]
    for s_label, (r, g, b) in swatches:
        op = row_sw.operator("cp.set_swatch_color", text=s_label)
        op.r, op.g, op.b = r, g, b

    box_tex = layout.box()
    box_tex.label(text="纸纹与颗粒 (Paper Tooth):", icon='TEXTURE')
    box_tex.prop(cp_props, "tooth_mode", text="纸纹")
    box_tex.prop(cp_props, "tooth_scale")
    box_tex.operator("cp.load_custom_paper", icon='FILE_IMAGE')

    if active_brush:
        box2 = layout.box()
        box2.label(text="当前笔刷参数 (Active Brush):", icon='SETTINGS')
        box2.prop(active_brush, "size", text="笔尖大小 (Size)")
        box2.prop(active_brush, "strength", text="轻重/浓度 (Strength)")
        box2.prop(active_brush, "blend", text="叠色模式 (Blend)")
        box2.prop(active_brush, "spacing", text="排线间距 (Spacing)")
        box2.prop(active_brush, "use_pressure_strength", text="压感控制轻重 (Pressure)")


class CP_PT_Panel_3D(Panel):
    """Colored Pencil Panel in 3D Viewport Texture Paint"""
    bl_label = "彩铅笔刷 (Colored Pencil)"
    bl_idname = "CP_PT_panel_3d"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Colored Pencil"
    bl_context = "imagepaint"

    def draw(self, context):
        draw_cp_panel(self.layout, context)


class CP_PT_Panel_2D(Panel):
    """Colored Pencil Panel in Image Editor Paint"""
    bl_label = "彩铅笔刷 (Colored Pencil)"
    bl_idname = "CP_PT_panel_2d"
    bl_space_type = 'IMAGE_EDITOR'
    bl_region_type = 'UI'
    bl_category = "Colored Pencil"
    bl_context = "paint"

    def draw(self, context):
        draw_cp_panel(self.layout, context)


classes = (
    CP_Properties,
    CP_OT_InitBrushes,
    CP_OT_SelectBrush,
    CP_OT_SetSwatchColor,
    CP_OT_LoadCustomPaper,
    CP_PT_Panel_3D,
    CP_PT_Panel_2D,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.cp_props = PointerProperty(type=CP_Properties)


def unregister():
    del bpy.types.Scene.cp_props
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
