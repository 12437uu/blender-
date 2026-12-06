bl_info = {
    "name": "Acrylic Brush Suite (丙烯笔刷插件)",
    "author": "Antigravity",
    "version": (1, 0, 0),
    "blender": (2, 80, 0),
    "location": "3D Viewport / Image Editor (Texture Paint) > Sidebar (N) > Acrylic & Brush Bar",
    "description": "Cross-version Acrylic brushes for Texture Paint (2.8x - 5.3+): canvas weave wash, opaque impasto, palette knife, wet blend, warm glaze, and highlight dab.",
    "category": "Paint",
}

import bpy
from bpy.types import Operator, Panel, PropertyGroup
from bpy.props import FloatProperty, EnumProperty, PointerProperty, StringProperty


AC_TEX_NAME = "AC_Canvas_Weave_Tex"


def get_or_create_canvas_texture(canvas_mode='LINEN'):
    """Create or update a canvas weave texture for acrylic painting."""
    if canvas_mode == 'NONE':
        return None
    tex = bpy.data.textures.get(AC_TEX_NAME)
    if tex is None:
        tex = bpy.data.textures.new(name=AC_TEX_NAME, type='STUCCI')
    try:
        if canvas_mode == 'LINEN':
            tex.type = 'STUCCI'
            tex.noise_scale = 0.04
            tex.noise_depth = 2
            tex.stucci_type = 'WALL_IN'
            tex.turbulence = 2.0
        elif canvas_mode == 'FINE_CANVAS':
            tex.type = 'CLOUDS'
            tex.noise_scale = 0.025
            tex.noise_depth = 2
            tex.noise_type = 'HARD_NOISE'
    except Exception:
        pass
    return tex


def set_ac_falloff_curve(brush, mode="CREAMY"):
    """Configure brush falloff curve for impasto, palette knife, or soft blend."""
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


def configure_ac_brush(
    name,
    image_tool='DRAW',
    blend='MIX',
    strength=0.80,
    size=60,
    spacing=6,
    jitter=0.03,
    use_pressure_strength=True,
    use_pressure_size=False,
    falloff_mode="CREAMY",
    use_canvas=True,
    use_rake=False,
    color=(0.18, 0.45, 0.72),
):
    """Create or update a Texture Paint acrylic brush."""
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

    set_ac_falloff_curve(brush, mode=falloff_mode)

    if use_canvas:
        tex = get_or_create_canvas_texture('LINEN')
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


def create_all_ac_brushes():
    """Create the full set of acrylic brushes in bpy.data.brushes."""
    get_or_create_canvas_texture('LINEN')

    brushes = [
        configure_ac_brush(
            name="AC_Canvas_Wash (丙烯画布铺底)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.55,
            size=85,
            spacing=6,
            jitter=0.03,
            falloff_mode="SOFT",
            use_canvas=True,
            color=(0.22, 0.48, 0.75),
        ),
        configure_ac_brush(
            name="AC_Impasto_Brush (丙烯厚涂覆盖)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.90,
            size=55,
            spacing=5,
            jitter=0.02,
            falloff_mode="CREAMY",
            use_canvas=True,
            color=(0.92, 0.68, 0.22),
        ),
        configure_ac_brush(
            name="AC_Palette_Knife (丙烯刮刀堆砌)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.95,
            size=45,
            spacing=4,
            jitter=0.02,
            falloff_mode="CRISP",
            use_canvas=False,
            use_rake=True,
            color=(0.95, 0.92, 0.85),
        ),
        configure_ac_brush(
            name="AC_Wet_Blend (丙烯湿润晕染)",
            image_tool='SMEAR',
            blend='MIX',
            strength=0.50,
            size=65,
            spacing=4,
            jitter=0.0,
            falloff_mode="SOFT",
            use_canvas=False,
            color=(0.5, 0.5, 0.5),
        ),
        configure_ac_brush(
            name="AC_Warm_Glaze (丙烯透明罩染)",
            image_tool='DRAW',
            blend='MUL',
            strength=0.35,
            size=70,
            spacing=6,
            jitter=0.02,
            falloff_mode="SOFT",
            use_canvas=True,
            color=(0.85, 0.45, 0.20),
        ),
        configure_ac_brush(
            name="AC_Highlight_Dab (丙烯高光点涂)",
            image_tool='DRAW',
            blend='ADD',
            strength=0.70,
            size=20,
            spacing=5,
            jitter=0.05,
            falloff_mode="CRISP",
            use_canvas=False,
            color=(1.0, 0.98, 0.92),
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


class AC_OT_InitBrushes(Operator):
    """Initialize or reset all Acrylic Brushes in Texture Paint"""
    bl_idname = "ac.init_brushes"
    bl_label = "初始化/重置丙烯笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        brushes = create_all_ac_brushes()
        activate_brush_safe(context, brushes[0])
        self.report({'INFO'}, f"已创建 {len(brushes)} 款丙烯笔刷，可在面板或笔刷栏中选用")
        return {'FINISHED'}


class AC_OT_SelectBrush(Operator):
    """Select a specific Acrylic Brush"""
    bl_idname = "ac.select_brush"
    bl_label = "选择丙烯笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    brush_name: StringProperty()

    def execute(self, context):
        brush = bpy.data.brushes.get(self.brush_name)
        if brush is None:
            create_all_ac_brushes()
            brush = bpy.data.brushes.get(self.brush_name)

        activate_brush_safe(context, brush)
        return {'FINISHED'}


class AC_OT_SetSwatchColor(Operator):
    """Quickly set active acrylic brush color"""
    bl_idname = "ac.set_swatch_color"
    bl_label = "切换丙烯色号"
    bl_options = {'REGISTER', 'UNDO'}

    r: FloatProperty()
    g: FloatProperty()
    b: FloatProperty()

    def execute(self, context):
        ipaint = context.tool_settings.image_paint if context.tool_settings else None
        if ipaint and ipaint.brush:
            ipaint.brush.color = (self.r, self.g, self.b)
        return {'FINISHED'}


class AC_OT_LoadCustomCanvas(Operator):
    """Load an external canvas texture image for acrylic painting"""
    bl_idname = "ac.load_custom_canvas"
    bl_label = "导入自定义画布纹理"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: StringProperty(subtype="FILE_PATH")

    def execute(self, context):
        if not self.filepath:
            return {'CANCELLED'}
        img = bpy.data.images.load(self.filepath, check_existing=True)
        tex = get_or_create_canvas_texture('LINEN')
        tex.type = 'IMAGE'
        tex.image = img
        self.report({'INFO'}, f"已应用自定义画布: {img.name}")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class AC_Properties(PropertyGroup):
    def update_canvas_mode(self, context):
        tex = get_or_create_canvas_texture(self.canvas_mode)
        ipaint = context.tool_settings.image_paint if context.tool_settings else None
        if ipaint and ipaint.brush:
            ipaint.brush.texture_slot.texture = tex

    def update_canvas_scale(self, context):
        tex = bpy.data.textures.get(AC_TEX_NAME)
        if tex and hasattr(tex, "noise_scale"):
            tex.noise_scale = self.canvas_scale

    canvas_mode: EnumProperty(
        name="画布肌理 (Canvas)",
        items=[
            ('LINEN', "亚麻粗布 (Linen)", "经典油画/丙烯亚麻布纹"),
            ('FINE_CANVAS', "细纹画布 (Fine)", "细腻平滑的画布颗粒"),
            ('NONE', "纯滑厚涂 (Smooth)", "无布纹，适合纯厚涂与刮刀"),
        ],
        default='LINEN',
        update=update_canvas_mode,
    )

    canvas_scale: FloatProperty(
        name="布纹颗粒大小 (Scale)",
        description="调整画布纹理细腻度",
        default=0.04,
        min=0.005,
        max=0.2,
        update=update_canvas_scale,
    )


def draw_ac_panel(layout, context):
    scene = context.scene
    ac_props = scene.ac_props
    ipaint = context.tool_settings.image_paint
    active_brush = ipaint.brush if ipaint else None

    row = layout.row()
    row.scale_y = 1.3
    row.operator("ac.init_brushes", icon='BRUSH_DATA')

    box = layout.box()
    box.label(text="丙烯笔刷预设 (Acrylic Presets):", icon='PRESET')
    preset_names = [
        ("AC_Canvas_Wash (丙烯画布铺底)", "画布铺底 (Canvas Wash)"),
        ("AC_Impasto_Brush (丙烯厚涂覆盖)", "厚涂覆盖 (Impasto)"),
        ("AC_Palette_Knife (丙烯刮刀堆砌)", "刮刀堆砌 (Palette Knife)"),
        ("AC_Wet_Blend (丙烯湿润晕染)", "湿润晕染 (Wet Blend)"),
        ("AC_Warm_Glaze (丙烯透明罩染)", "透明罩染 (Warm Glaze)"),
        ("AC_Highlight_Dab (丙烯高光点涂)", "高光点涂 (Highlight)"),
    ]
    for b_name, label in preset_names:
        is_active = active_brush and active_brush.name == b_name
        op = box.operator(
            "ac.select_brush",
            text=label,
            depress=is_active,
            icon='RADIOBUT_ON' if is_active else 'RADIOBUT_OFF',
        )
        op.brush_name = b_name

    box_sw = layout.box()
    box_sw.label(text="经典丙烯色板 (Swatches):", icon='COLOR')
    row_sw = box_sw.row(align=True)
    swatches = [
        ("钛白", (0.98, 0.97, 0.94)),
        ("群青", (0.14, 0.28, 0.65)),
        ("镉黄", (0.92, 0.68, 0.16)),
        ("朱红", (0.82, 0.24, 0.18)),
        ("熟褐", (0.36, 0.22, 0.15)),
        ("象牙黑", (0.08, 0.08, 0.10)),
    ]
    for s_label, (r, g, b) in swatches:
        op = row_sw.operator("ac.set_swatch_color", text=s_label)
        op.r, op.g, op.b = r, g, b

    box_tex = layout.box()
    box_tex.label(text="画布肌理 (Canvas Weave):", icon='TEXTURE')
    box_tex.prop(ac_props, "canvas_mode", text="画布")
    box_tex.prop(ac_props, "canvas_scale")
    box_tex.operator("ac.load_custom_canvas", icon='FILE_IMAGE')

    if active_brush:
        box2 = layout.box()
        box2.label(text="当前笔刷参数 (Active Brush):", icon='SETTINGS')
        box2.prop(active_brush, "size", text="笔刷大小 (Size)")
        box2.prop(active_brush, "strength", text="覆盖/浓度 (Strength)")
        box2.prop(active_brush, "blend", text="混合模式 (Blend)")
        box2.prop(active_brush, "spacing", text="笔触间距 (Spacing)")
        box2.prop(active_brush, "jitter", text="肌理抖动 (Jitter)")
        box2.prop(active_brush, "use_pressure_strength", text="压感控制力度 (Pressure)")
        if hasattr(active_brush.texture_slot, "use_rake"):
            box2.prop(active_brush.texture_slot, "use_rake", text="刮刀方向跟随 (Rake)")


class AC_PT_Panel_3D(Panel):
    """Acrylic Panel in 3D Viewport Texture Paint"""
    bl_label = "丙烯笔刷 (Acrylic)"
    bl_idname = "AC_PT_panel_3d"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Acrylic"
    bl_context = "imagepaint"

    def draw(self, context):
        draw_ac_panel(self.layout, context)


class AC_PT_Panel_2D(Panel):
    """Acrylic Panel in Image Editor Paint"""
    bl_label = "丙烯笔刷 (Acrylic)"
    bl_idname = "AC_PT_panel_2d"
    bl_space_type = 'IMAGE_EDITOR'
    bl_region_type = 'UI'
    bl_category = "Acrylic"
    bl_context = "paint"

    def draw(self, context):
        draw_ac_panel(self.layout, context)


classes = (
    AC_Properties,
    AC_OT_InitBrushes,
    AC_OT_SelectBrush,
    AC_OT_SetSwatchColor,
    AC_OT_LoadCustomCanvas,
    AC_PT_Panel_3D,
    AC_PT_Panel_2D,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.ac_props = PointerProperty(type=AC_Properties)


def unregister():
    del bpy.types.Scene.ac_props
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
