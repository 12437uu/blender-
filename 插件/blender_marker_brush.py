bl_info = {
    "name": "Marker Brush Suite (马克笔笔刷插件)",
    "author": "Antigravity",
    "version": (1, 1, 0),
    "blender": (2, 80, 0),
    "location": "3D Viewport / Image Editor (Texture Paint) > Sidebar (N) > Marker & Brush Bar",
    "description": "Cross-version Alcohol Marker brushes for Texture Paint (2.8x - 5.3+): broad chisel layering, translucent glazing, alcohol blending, edge soften, fine tip, highlight, rake nib, and marker swatches.",
    "category": "Paint",
}

import bpy
from bpy.types import Operator, Panel, PropertyGroup
from bpy.props import BoolProperty, FloatProperty, EnumProperty, PointerProperty, StringProperty


MARKER_TEX_NAME = "MK_Paper_Tooth_Tex"


def get_or_create_marker_texture(paper_mode='SMOOTH'):
    """Create or update subtle marker paper tooth texture."""
    tex = bpy.data.textures.get(MARKER_TEX_NAME)
    if paper_mode == 'NONE':
        return None
    if tex is None:
        tex = bpy.data.textures.new(name=MARKER_TEX_NAME, type='CLOUDS')
    try:
        if paper_mode == 'SMOOTH':
            tex.type = 'CLOUDS'
            tex.noise_scale = 0.03
            tex.noise_depth = 1
            tex.noise_type = 'SOFT_NOISE'
        elif paper_mode == 'TOOTH':
            tex.type = 'STUCCI'
            tex.noise_scale = 0.05
            tex.noise_depth = 2
            tex.stucci_type = 'WALL_IN'
            tex.turbulence = 1.5
    except Exception:
        pass
    return tex


def set_marker_falloff_curve(brush, mode="CRISP"):
    """Configure brush falloff curve for crisp marker edges or soft alcohol blending."""
    try:
        brush.curve_preset = 'CUSTOM'
        curve = brush.curve.curves[0]
        points = curve.points

        while len(points) > 2:
            points.remove(points[-1])

        if mode == "CRISP":
            points[0].location = (0.0, 1.0)
            points[1].location = (1.0, 0.0)
            p_mid = points.new(0.82, 0.92)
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


def configure_marker_brush(
    name,
    image_tool='DRAW',
    blend='MIX',
    strength=0.55,
    size=60,
    spacing=5,
    jitter=0.0,
    use_pressure_strength=True,
    use_pressure_size=False,
    falloff_mode="CRISP",
    use_rake=False,
    color=(0.15, 0.45, 0.85),
):
    """Create or update a Texture Paint marker brush."""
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

    set_marker_falloff_curve(brush, mode=falloff_mode)

    if hasattr(brush.texture_slot, "use_rake"):
        brush.texture_slot.use_rake = use_rake

    if hasattr(brush, "asset_mark"):
        try:
            brush.asset_mark()
        except Exception:
            pass
    brush.use_fake_user = True
    return brush


def create_all_marker_brushes():
    """Create the full set of alcohol marker brushes in bpy.data.brushes."""
    brushes = [
        configure_marker_brush(
            name="MK_Broad_Chisel (马克笔宽头平涂)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.60,
            size=80,
            spacing=4,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=False,
            falloff_mode="CRISP",
            use_rake=True,
            color=(0.20, 0.55, 0.88),
        ),
        configure_marker_brush(
            name="MK_Glaze_Layer (马克笔透色叠涂)",
            image_tool='DRAW',
            blend='MUL',
            strength=0.38,
            size=65,
            spacing=5,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=False,
            falloff_mode="CRISP",
            use_rake=True,
            color=(0.75, 0.30, 0.45),
        ),
        configure_marker_brush(
            name="MK_Alcohol_Blend (马克笔酒精融合)",
            image_tool='SMEAR',
            blend='MIX',
            strength=0.50,
            size=60,
            spacing=4,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=True,
            falloff_mode="SOFT",
            use_rake=False,
            color=(0.5, 0.5, 0.5),
        ),
        configure_marker_brush(
            name="MK_Soften_Edge (马克笔边缘柔化)",
            image_tool='SOFTEN',
            blend='MIX',
            strength=0.45,
            size=55,
            spacing=5,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=True,
            falloff_mode="SOFT",
            use_rake=False,
            color=(0.5, 0.5, 0.5),
        ),
        configure_marker_brush(
            name="MK_Fine_Tip (马克笔细头勾线)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.85,
            size=16,
            spacing=3,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=True,
            falloff_mode="CRISP",
            use_rake=False,
            color=(0.10, 0.12, 0.18),
        ),
        configure_marker_brush(
            name="MK_Highlight (马克笔高光提亮)",
            image_tool='DRAW',
            blend='ADD',
            strength=0.65,
            size=24,
            spacing=4,
            jitter=0.0,
            use_pressure_strength=True,
            use_pressure_size=True,
            falloff_mode="CRISP",
            use_rake=False,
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
            if hasattr(active.texture_slot, "use_rake") and hasattr(brush.texture_slot, "use_rake"):
                active.texture_slot.use_rake = brush.texture_slot.use_rake


class MK_OT_InitBrushes(Operator):
    """Initialize or reset all Marker Brushes in Texture Paint"""
    bl_idname = "mk.init_brushes"
    bl_label = "初始化/重置马克笔笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        brushes = create_all_marker_brushes()
        activate_brush_safe(context, brushes[0])
        self.report({'INFO'}, f"已创建 {len(brushes)} 款马克笔笔刷，可在面板或笔刷栏中选用")
        return {'FINISHED'}


class MK_OT_SelectBrush(Operator):
    """Select a specific Marker Brush"""
    bl_idname = "mk.select_brush"
    bl_label = "选择马克笔笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    brush_name: StringProperty()

    def execute(self, context):
        brush = bpy.data.brushes.get(self.brush_name)
        if brush is None:
            create_all_marker_brushes()
            brush = bpy.data.brushes.get(self.brush_name)

        activate_brush_safe(context, brush)
        return {'FINISHED'}


class MK_OT_SetSwatchColor(Operator):
    """Quickly set active marker brush color from Copic-style swatches"""
    bl_idname = "mk.set_swatch_color"
    bl_label = "切换马克笔色号"
    bl_options = {'REGISTER', 'UNDO'}

    r: FloatProperty()
    g: FloatProperty()
    b: FloatProperty()

    def execute(self, context):
        ipaint = context.tool_settings.image_paint if context.tool_settings else None
        if ipaint and ipaint.brush:
            ipaint.brush.color = (self.r, self.g, self.b)
        return {'FINISHED'}


class MK_OT_LoadCustomNib(Operator):
    """Load an external chisel/marker nib or paper texture image"""
    bl_idname = "mk.load_custom_nib"
    bl_label = "导入自定义笔尖/纸纹"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: StringProperty(subtype="FILE_PATH")

    def execute(self, context):
        if not self.filepath:
            return {'CANCELLED'}
        img = bpy.data.images.load(self.filepath, check_existing=True)
        tex = bpy.data.textures.get(MARKER_TEX_NAME)
        if tex is None:
            tex = bpy.data.textures.new(name=MARKER_TEX_NAME, type='IMAGE')
        tex.type = 'IMAGE'
        tex.image = img
        ipaint = context.tool_settings.image_paint if context.tool_settings else None
        if ipaint and ipaint.brush:
            ipaint.brush.texture_slot.texture = tex
        self.report({'INFO'}, f"已应用自定义笔尖/纸纹: {img.name}")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class MK_Properties(PropertyGroup):
    def update_paper_mode(self, context):
        tex = get_or_create_marker_texture(self.paper_mode)
        ipaint = context.tool_settings.image_paint if context.tool_settings else None
        if ipaint and ipaint.brush:
            ipaint.brush.texture_slot.texture = tex

    paper_mode: EnumProperty(
        name="纸面肌理 (Paper)",
        items=[
            ('NONE', "纯平顺滑 (None)", "无颗粒，适合动漫/工业设计平涂"),
            ('SMOOTH', "平滑马克纸 (Smooth)", "微弱纸纹，适合酒精晕染"),
            ('TOOTH', "微粒卡纸 (Tooth)", "轻微纸面颗粒感"),
        ],
        default='NONE',
        update=update_paper_mode,
    )


def draw_marker_panel(layout, context):
    scene = context.scene
    mk_props = scene.mk_props
    ipaint = context.tool_settings.image_paint
    active_brush = ipaint.brush if ipaint else None

    row = layout.row()
    row.scale_y = 1.3
    row.operator("mk.init_brushes", icon='BRUSH_DATA')

    box = layout.box()
    box.label(text="马克笔笔刷预设 (Marker Presets):", icon='PRESET')
    preset_names = [
        ("MK_Broad_Chisel (马克笔宽头平涂)", "宽头平涂 (Broad Chisel)"),
        ("MK_Glaze_Layer (马克笔透色叠涂)", "透色叠涂 (Glaze)"),
        ("MK_Alcohol_Blend (马克笔酒精融合)", "酒精融合/涂抹 (Blend)"),
        ("MK_Soften_Edge (马克笔边缘柔化)", "边缘柔化 (Soften)"),
        ("MK_Fine_Tip (马克笔细头勾线)", "细头勾线 (Fine Tip)"),
        ("MK_Highlight (马克笔高光提亮)", "高光提亮 (Highlight)"),
    ]
    for b_name, label in preset_names:
        is_active = active_brush and active_brush.name == b_name
        op = box.operator(
            "mk.select_brush",
            text=label,
            depress=is_active,
            icon='RADIOBUT_ON' if is_active else 'RADIOBUT_OFF',
        )
        op.brush_name = b_name

    box_sw = layout.box()
    box_sw.label(text="常用马克笔色板 (Swatches):", icon='COLOR')
    row_sw = box_sw.row(align=True)
    swatches = [
        ("肤", (0.96, 0.80, 0.72)),
        ("冷灰", (0.55, 0.58, 0.62)),
        ("暖灰", (0.62, 0.58, 0.54)),
        ("天蓝", (0.20, 0.55, 0.88)),
        ("线黑", (0.10, 0.12, 0.16)),
        ("高光", (1.0, 1.0, 1.0)),
    ]
    for s_label, (r, g, b) in swatches:
        op = row_sw.operator("mk.set_swatch_color", text=s_label)
        op.r, op.g, op.b = r, g, b

    box_tex = layout.box()
    box_tex.label(text="纸面与笔尖 (Paper & Nib):", icon='TEXTURE')
    box_tex.prop(mk_props, "paper_mode", text="纸面")
    box_tex.operator("mk.load_custom_nib", icon='FILE_IMAGE')

    if active_brush:
        box2 = layout.box()
        box2.label(text="当前笔刷参数 (Active Brush):", icon='SETTINGS')
        box2.prop(active_brush, "size", text="笔头大小 (Size)")
        box2.prop(active_brush, "strength", text="出墨/透明度 (Strength)")
        box2.prop(active_brush, "blend", text="透色混合模式 (Blend)")
        box2.prop(active_brush, "spacing", text="排线间距 (Spacing)")
        if hasattr(active_brush.texture_slot, "use_rake"):
            box2.prop(active_brush.texture_slot, "use_rake", text="方头随笔触旋转 (Rake)")


class MK_PT_Panel_3D(Panel):
    """Marker Brush Panel in 3D Viewport Texture Paint"""
    bl_label = "马克笔笔刷 (Marker)"
    bl_idname = "MK_PT_panel_3d"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Marker"
    bl_context = "imagepaint"

    def draw(self, context):
        draw_marker_panel(self.layout, context)


class MK_PT_Panel_2D(Panel):
    """Marker Brush Panel in Image Editor Paint"""
    bl_label = "马克笔笔刷 (Marker)"
    bl_idname = "MK_PT_panel_2d"
    bl_space_type = 'IMAGE_EDITOR'
    bl_region_type = 'UI'
    bl_category = "Marker"
    bl_context = "paint"

    def draw(self, context):
        draw_marker_panel(self.layout, context)


classes = (
    MK_Properties,
    MK_OT_InitBrushes,
    MK_OT_SelectBrush,
    MK_OT_SetSwatchColor,
    MK_OT_LoadCustomNib,
    MK_PT_Panel_3D,
    MK_PT_Panel_2D,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.mk_props = PointerProperty(type=MK_Properties)


def unregister():
    del bpy.types.Scene.mk_props
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
