bl_info = {
    "name": "Oil Pastel Suite (油画棒笔刷插件)",
    "author": "Antigravity",
    "version": (1, 0, 0),
    "blender": (2, 80, 0),
    "location": "3D Viewport / Image Editor (Texture Paint) > Sidebar (N) > Oil Pastel & Brush Bar",
    "description": "Cross-version Oil Pastel brushes for Texture Paint (2.8x - 5.3+): creamy impasto, chalky grain, finger smudge, knife scrape, shadow glaze, and Zorn swatches.",
    "category": "Paint",
}

import bpy
from bpy.types import Operator, Panel, PropertyGroup
from bpy.props import FloatProperty, EnumProperty, PointerProperty, StringProperty


OP_TEX_NAME = "OP_Pastel_Grain_Tex"


def get_or_create_op_texture(grain_mode='COARSE'):
    """Create or update coarse pastel grain texture."""
    if grain_mode == 'NONE':
        return None
    tex = bpy.data.textures.get(OP_TEX_NAME)
    if tex is None:
        tex = bpy.data.textures.new(name=OP_TEX_NAME, type='STUCCI')
    try:
        if grain_mode == 'COARSE':
            tex.type = 'STUCCI'
            tex.noise_scale = 0.06
            tex.noise_depth = 3
            tex.stucci_type = 'WALL_IN'
            tex.turbulence = 3.0
        elif grain_mode == 'BROKEN':
            tex.type = 'MUSGRAVE'
            tex.noise_scale = 0.09
            tex.musgrave_type = 'MULTIFRACTAL'
            if hasattr(tex, "dimension_max"):
                tex.dimension_max = 1.0
            if hasattr(tex, "lacunarity"):
                tex.lacunarity = 2.5
    except Exception:
        pass
    return tex


def set_op_falloff_curve(brush, mode="CREAMY"):
    """Configure brush falloff curve for creamy impasto or crisp knife strokes."""
    try:
        brush.curve_preset = 'CUSTOM'
        curve = brush.curve.curves[0]
        points = curve.points

        while len(points) > 2:
            points.remove(points[-1])

        if mode == "CRISP":
            points[0].location = (0.0, 1.0)
            points[1].location = (1.0, 0.0)
            p_mid = points.new(0.80, 0.90)
            p_mid.handle_type = 'AUTO'
        elif mode == "CREAMY":
            points[0].location = (0.0, 1.0)
            points[1].location = (1.0, 0.0)
            p_mid = points.new(0.65, 0.78)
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


def configure_op_brush(
    name,
    image_tool='DRAW',
    blend='MIX',
    strength=0.85,
    size=55,
    spacing=6,
    jitter=0.04,
    use_pressure_strength=True,
    use_pressure_size=False,
    falloff_mode="CREAMY",
    use_grain=True,
    use_rake=False,
    color=(0.82, 0.36, 0.22),
):
    """Create or update a Texture Paint oil pastel brush."""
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

    set_op_falloff_curve(brush, mode=falloff_mode)

    if use_grain:
        tex = get_or_create_op_texture('COARSE')
        brush.texture_slot.texture = tex
        if hasattr(brush.texture_slot, "map_mode"):
            brush.texture_slot.map_mode = 'TILED'
        if hasattr(brush.texture_slot, "use_random"):
            brush.texture_slot.use_random = True
    else:
        brush.texture_slot.texture = None

    if hasattr(brush.texture_slot, "use_rake"):
        brush.texture_slot.use_rake = use_rake

    if hasattr(brush, "asset_mark"):
        try:
            brush.asset_mark()
        except Exception:
            pass
    brush.use_fake_user = True
    return brush


def create_all_op_brushes():
    """Create the full set of oil pastel brushes in bpy.data.brushes."""
    get_or_create_op_texture('COARSE')

    brushes = [
        configure_op_brush(
            name="OP_Creamy_Impasto (油画棒厚涂覆盖)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.88,
            size=65,
            spacing=5,
            jitter=0.03,
            falloff_mode="CREAMY",
            use_grain=True,
            color=(0.85, 0.38, 0.22),
        ),
        configure_op_brush(
            name="OP_Chalky_Grain (油画棒粗粒飞白)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.65,
            size=55,
            spacing=12,
            jitter=0.08,
            falloff_mode="CRISP",
            use_grain=True,
            color=(0.76, 0.56, 0.24),
        ),
        configure_op_brush(
            name="OP_Finger_Smudge (油画棒手指涂抹)",
            image_tool='SMEAR',
            blend='MIX',
            strength=0.55,
            size=60,
            spacing=4,
            jitter=0.0,
            falloff_mode="SOFT",
            use_grain=False,
            color=(0.5, 0.5, 0.5),
        ),
        configure_op_brush(
            name="OP_Knife_Scrape (油画棒刮刀平推)",
            image_tool='SMEAR',
            blend='MIX',
            strength=0.75,
            size=48,
            spacing=3,
            jitter=0.0,
            falloff_mode="CRISP",
            use_grain=False,
            use_rake=True,
            color=(0.5, 0.5, 0.5),
        ),
        configure_op_brush(
            name="OP_Glaze_Shadow (油画棒暗部叠色)",
            image_tool='DRAW',
            blend='MUL',
            strength=0.42,
            size=55,
            spacing=6,
            jitter=0.03,
            falloff_mode="CREAMY",
            use_grain=True,
            color=(0.24, 0.28, 0.36),
        ),
        configure_op_brush(
            name="OP_Highlight_Stick (油画棒高光点涂)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.95,
            size=24,
            spacing=4,
            jitter=0.02,
            falloff_mode="CRISP",
            use_grain=False,
            color=(0.98, 0.94, 0.86),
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
            if hasattr(active.texture_slot, "use_rake") and hasattr(brush.texture_slot, "use_rake"):
                active.texture_slot.use_rake = brush.texture_slot.use_rake


class OP_OT_InitBrushes(Operator):
    """Initialize or reset all Oil Pastel Brushes in Texture Paint"""
    bl_idname = "op.init_brushes"
    bl_label = "初始化/重置油画棒笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        brushes = create_all_op_brushes()
        activate_brush_safe(context, brushes[0])
        self.report({'INFO'}, f"已创建 {len(brushes)} 款油画棒笔刷，可在面板或笔刷栏中选用")
        return {'FINISHED'}


class OP_OT_SelectBrush(Operator):
    """Select a specific Oil Pastel Brush"""
    bl_idname = "op.select_brush"
    bl_label = "选择油画棒笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    brush_name: StringProperty()

    def execute(self, context):
        brush = bpy.data.brushes.get(self.brush_name)
        if brush is None:
            create_all_op_brushes()
            brush = bpy.data.brushes.get(self.brush_name)

        activate_brush_safe(context, brush)
        return {'FINISHED'}


class OP_OT_SetSwatchColor(Operator):
    """Quickly set active oil pastel brush color from Zorn-inspired swatches"""
    bl_idname = "op.set_swatch_color"
    bl_label = "切换油画棒色号"
    bl_options = {'REGISTER', 'UNDO'}

    r: FloatProperty()
    g: FloatProperty()
    b: FloatProperty()

    def execute(self, context):
        ipaint = context.tool_settings.image_paint if context.tool_settings else None
        if ipaint and ipaint.brush:
            ipaint.brush.color = (self.r, self.g, self.b)
        return {'FINISHED'}


class OP_OT_LoadCustomGrain(Operator):
    """Load an external grain texture for oil pastel"""
    bl_idname = "op.load_custom_grain"
    bl_label = "导入自定义肌理图片"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: StringProperty(subtype="FILE_PATH")

    def execute(self, context):
        if not self.filepath:
            return {'CANCELLED'}
        img = bpy.data.images.load(self.filepath, check_existing=True)
        tex = get_or_create_op_texture('COARSE')
        tex.type = 'IMAGE'
        tex.image = img
        self.report({'INFO'}, f"已应用自定义肌理: {img.name}")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class OP_Properties(PropertyGroup):
    def update_grain_mode(self, context):
        tex = get_or_create_op_texture(self.grain_mode)
        ipaint = context.tool_settings.image_paint if context.tool_settings else None
        if ipaint and ipaint.brush:
            ipaint.brush.texture_slot.texture = tex

    def update_grain_scale(self, context):
        tex = bpy.data.textures.get(OP_TEX_NAME)
        if tex and hasattr(tex, "noise_scale"):
            tex.noise_scale = self.grain_scale

    grain_mode: EnumProperty(
        name="蜡质肌理 (Grain)",
        items=[
            ('COARSE', "厚重蜡质 (Coarse)", "经典油画棒粗糙颗粒感"),
            ('BROKEN', "干扫飞白 (Broken)", "适合快速扫出透气飞白"),
            ('NONE', "纯滑奶油 (Creamy)", "无颗粒，适合顺滑厚涂"),
        ],
        default='COARSE',
        update=update_grain_mode,
    )

    grain_scale: FloatProperty(
        name="颗粒大小 (Scale)",
        description="调整油画棒颗粒粗细",
        default=0.06,
        min=0.01,
        max=0.3,
        update=update_grain_scale,
    )


def draw_op_panel(layout, context):
    scene = context.scene
    op_props = scene.op_props
    ipaint = context.tool_settings.image_paint
    active_brush = ipaint.brush if ipaint else None

    row = layout.row()
    row.scale_y = 1.3
    row.operator("op.init_brushes", icon='BRUSH_DATA')

    box = layout.box()
    box.label(text="油画棒笔刷预设 (Pastel Presets):", icon='PRESET')
    preset_names = [
        ("OP_Creamy_Impasto (油画棒厚涂覆盖)", "厚涂覆盖 (Impasto)"),
        ("OP_Chalky_Grain (油画棒粗粒飞白)", "粗粒飞白 (Chalky)"),
        ("OP_Finger_Smudge (油画棒手指涂抹)", "手指涂抹 (Smudge)"),
        ("OP_Knife_Scrape (油画棒刮刀平推)", "刮刀平推 (Knife)"),
        ("OP_Glaze_Shadow (油画棒暗部叠色)", "暗部叠色 (Shadow)"),
        ("OP_Highlight_Stick (油画棒高光点涂)", "高光点涂 (Highlight)"),
    ]
    for b_name, label in preset_names:
        is_active = active_brush and active_brush.name == b_name
        op = box.operator(
            "op.select_brush",
            text=label,
            depress=is_active,
            icon='RADIOBUT_ON' if is_active else 'RADIOBUT_OFF',
        )
        op.brush_name = b_name

    box_sw = layout.box()
    box_sw.label(text="佐恩高级色板 (Zorn Swatches):", icon='COLOR')
    row_sw = box_sw.row(align=True)
    swatches = [
        ("象牙", (0.98, 0.94, 0.86)),
        ("朱红", (0.82, 0.24, 0.18)),
        ("赭黄", (0.76, 0.56, 0.24)),
        ("冷灰", (0.28, 0.34, 0.42)),
        ("熟褐", (0.38, 0.22, 0.16)),
        ("炭黑", (0.10, 0.10, 0.12)),
    ]
    for s_label, (r, g, b) in swatches:
        op = row_sw.operator("op.set_swatch_color", text=s_label)
        op.r, op.g, op.b = r, g, b

    box_tex = layout.box()
    box_tex.label(text="蜡质肌理 (Pastel Grain):", icon='TEXTURE')
    box_tex.prop(op_props, "grain_mode", text="肌理")
    box_tex.prop(op_props, "grain_scale")
    box_tex.operator("op.load_custom_grain", icon='FILE_IMAGE')

    if active_brush:
        box2 = layout.box()
        box2.label(text="当前笔刷参数 (Active Brush):", icon='SETTINGS')
        box2.prop(active_brush, "size", text="笔刷大小 (Size)")
        box2.prop(active_brush, "strength", text="覆盖/力度 (Strength)")
        box2.prop(active_brush, "blend", text="混合模式 (Blend)")
        box2.prop(active_brush, "jitter", text="肌理抖动 (Jitter)")
        box2.prop(active_brush, "use_pressure_strength", text="压感控制力度 (Pressure)")
        if hasattr(active_brush.texture_slot, "use_rake"):
            box2.prop(active_brush.texture_slot, "use_rake", text="笔触随方向旋转 (Rake)")


class OP_PT_Panel_3D(Panel):
    """Oil Pastel Panel in 3D Viewport Texture Paint"""
    bl_label = "油画棒笔刷 (Oil Pastel)"
    bl_idname = "OP_PT_panel_3d"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Oil Pastel"
    bl_context = "imagepaint"

    def draw(self, context):
        draw_op_panel(self.layout, context)


class OP_PT_Panel_2D(Panel):
    """Oil Pastel Panel in Image Editor Paint"""
    bl_label = "油画棒笔刷 (Oil Pastel)"
    bl_idname = "OP_PT_panel_2d"
    bl_space_type = 'IMAGE_EDITOR'
    bl_region_type = 'UI'
    bl_category = "Oil Pastel"
    bl_context = "paint"

    def draw(self, context):
        draw_op_panel(self.layout, context)


classes = (
    OP_Properties,
    OP_OT_InitBrushes,
    OP_OT_SelectBrush,
    OP_OT_SetSwatchColor,
    OP_OT_LoadCustomGrain,
    OP_PT_Panel_3D,
    OP_PT_Panel_2D,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.op_props = PointerProperty(type=OP_Properties)


def unregister():
    del bpy.types.Scene.op_props
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
