bl_info = {
    "name": "Watercolor Brush Suite (水彩笔刷插件)",
    "author": "Antigravity",
    "version": (1, 2, 0),
    "blender": (2, 80, 0),
    "location": "3D Viewport / Image Editor (Texture Paint) > Sidebar (N) > Watercolor & Brush Bar",
    "description": "Cross-version Watercolor brushes for Texture Paint (2.8x - 4.x+): translucent glazing, wet-on-wet blending/smudging, add-water soften, edge bloom, and switchable paper granulation.",
    "category": "Paint",
}

import bpy
from bpy.types import Operator, Panel, PropertyGroup
from bpy.props import FloatProperty, EnumProperty, PointerProperty, StringProperty


TEXTURE_NAME = "WC_Paper_Grain_Tex"


def get_or_create_paper_texture(paper_type='COLD_PRESS'):
    """Create or update a procedural paper-grain texture for watercolor granulation."""
    tex = bpy.data.textures.get(TEXTURE_NAME)
    if tex is None:
        tex = bpy.data.textures.new(name=TEXTURE_NAME, type='STUCCI')

    try:
        if paper_type == 'COLD_PRESS':
            tex.type = 'STUCCI'
            tex.noise_scale = 0.08
            tex.noise_depth = 3
            tex.stucci_type = 'WALL_IN'
            tex.turbulence = 2.5
        elif paper_type == 'HOT_PRESS':
            tex.type = 'CLOUDS'
            tex.noise_scale = 0.04
            tex.noise_depth = 2
            tex.noise_type = 'SOFT_NOISE'
        elif paper_type == 'GRANULATION':
            tex.type = 'MUSGRAVE'
            tex.noise_scale = 0.12
            tex.musgrave_type = 'MULTIFRACTAL'
            if hasattr(tex, "dimension_max"):
                tex.dimension_max = 1.2
            if hasattr(tex, "lacunarity"):
                tex.lacunarity = 2.2
    except Exception:
        pass
    return tex


def set_brush_falloff_curve(brush, mode="SOFT"):
    """Configure brush falloff curve for soft wash, dry brush, or watercolor edge bloom."""
    try:
        brush.curve_preset = 'CUSTOM'
        curve = brush.curve.curves[0]
        points = curve.points

        while len(points) > 2:
            points.remove(points[-1])

        if mode == "BLOOM":
            points[0].location = (0.0, 0.35)
            points[1].location = (1.0, 0.0)
            p_mid = points.new(0.65, 0.85)
            p_edge = points.new(0.85, 0.95)
            p_mid.handle_type = 'AUTO'
            p_edge.handle_type = 'AUTO'
        elif mode == "SOFT":
            points[0].location = (0.0, 1.0)
            points[1].location = (1.0, 0.0)
            p_mid = points.new(0.45, 0.55)
            p_mid.handle_type = 'AUTO'
        else:  # DRY
            points[0].location = (0.0, 1.0)
            points[1].location = (1.0, 0.0)
            p_mid = points.new(0.7, 0.75)
            p_mid.handle_type = 'AUTO'

        brush.curve.update()
    except Exception:
        pass


def configure_brush(
    name,
    image_tool='DRAW',
    blend='MIX',
    strength=0.35,
    size=65,
    spacing=8,
    jitter=0.05,
    use_pressure_strength=True,
    use_pressure_size=True,
    falloff_mode="SOFT",
    use_paper_tex=True,
    tex_map_mode='VIEW_PLANE',
    random_angle=True,
    color=(0.18, 0.42, 0.72),
):
    """Create or update a Texture Paint watercolor brush."""
    brush = bpy.data.brushes.get(name)
    if brush is None:
        brush = bpy.data.brushes.new(name=name, mode='TEXTURE_PAINT')

    brush.use_paint_image = True
    if hasattr(brush, "image_tool"):
        brush.image_tool = image_tool
    if hasattr(brush, "blend"):
        enum_items = brush.bl_rna.properties["blend"].enum_items
        if blend in enum_items:
            brush.blend = blend
        elif blend == 'MULTIPLY' and 'MUL' in enum_items:
            brush.blend = 'MUL'
        elif blend == 'MUL' and 'MULTIPLY' in enum_items:
            brush.blend = 'MULTIPLY'
        else:
            brush.blend = 'MIX'
    brush.strength = strength
    brush.size = size
    brush.spacing = spacing
    brush.jitter = jitter
    brush.use_pressure_strength = use_pressure_strength
    brush.use_pressure_size = use_pressure_size
    brush.color = color
    if hasattr(brush, "use_alpha"):
        brush.use_alpha = True

    set_brush_falloff_curve(brush, mode=falloff_mode)

    if use_paper_tex:
        tex = get_or_create_paper_texture()
        brush.texture_slot.texture = tex
        if hasattr(brush.texture_slot, "map_mode"):
            brush.texture_slot.map_mode = tex_map_mode
        if hasattr(brush.texture_slot, "use_random"):
            brush.texture_slot.use_random = random_angle
        if hasattr(brush.texture_slot, "use_rake"):
            brush.texture_slot.use_rake = False
    else:
        brush.texture_slot.texture = None

    if hasattr(brush, "asset_mark"):
        try:
            brush.asset_mark()
        except Exception:
            pass
    brush.use_fake_user = True
    return brush


def create_all_watercolor_brushes():
    """Create the full set of watercolor brushes in bpy.data.brushes."""
    get_or_create_paper_texture()

    brushes = [
        configure_brush(
            name="WC_Wet_Wash (水彩湿画大铺色)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.32,
            size=90,
            spacing=6,
            jitter=0.06,
            falloff_mode="SOFT",
            use_paper_tex=True,
            tex_map_mode='VIEW_PLANE',
            random_angle=True,
            color=(0.22, 0.50, 0.78),
        ),
        configure_brush(
            name="WC_Glaze_Layer (水彩透色叠涂)",
            image_tool='DRAW',
            blend='MULTIPLY',
            strength=0.28,
            size=60,
            spacing=7,
            jitter=0.03,
            falloff_mode="SOFT",
            use_paper_tex=True,
            tex_map_mode='TILED',
            random_angle=True,
            color=(0.78, 0.34, 0.26),
        ),
        configure_brush(
            name="WC_Wet_Blend (水彩湿润融合)",
            image_tool='SMEAR',
            blend='MIX',
            strength=0.45,
            size=70,
            spacing=5,
            jitter=0.04,
            falloff_mode="SOFT",
            use_paper_tex=False,
            color=(0.5, 0.5, 0.5),
        ),
        configure_brush(
            name="WC_Add_Water (水彩清水柔化)",
            image_tool='SOFTEN',
            blend='MIX',
            strength=0.50,
            size=65,
            spacing=6,
            jitter=0.03,
            falloff_mode="SOFT",
            use_paper_tex=False,
            color=(0.5, 0.5, 0.5),
        ),
        configure_brush(
            name="WC_Edge_Bloom (水彩水痕边缘)",
            image_tool='DRAW',
            blend='MULTIPLY',
            strength=0.35,
            size=55,
            spacing=10,
            jitter=0.08,
            falloff_mode="BLOOM",
            use_paper_tex=True,
            tex_map_mode='TILED',
            random_angle=True,
            color=(0.18, 0.35, 0.58),
        ),
        configure_brush(
            name="WC_Dry_Brush (水彩干画飞白)",
            image_tool='DRAW',
            blend='MIX',
            strength=0.65,
            size=45,
            spacing=14,
            jitter=0.10,
            falloff_mode="DRY",
            use_paper_tex=True,
            tex_map_mode='TILED',
            random_angle=False,
            color=(0.15, 0.18, 0.22),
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
        # Blender 4.3+/5.x: ipaint.brush is read-only; copy watercolor settings to active brush
        active = ipaint.brush
        if active and active != brush:
            if hasattr(active, "image_tool") and hasattr(brush, "image_tool"):
                active.image_tool = brush.image_tool
            if hasattr(active, "blend") and hasattr(brush, "blend"):
                active.blend = brush.blend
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


class WC_OT_InitBrushes(Operator):
    """Initialize or reset all Watercolor Brushes in Texture Paint"""
    bl_idname = "wc.init_brushes"
    bl_label = "初始化/重置水彩笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        brushes = create_all_watercolor_brushes()
        activate_brush_safe(context, brushes[0])
        self.report({'INFO'}, f"已创建 {len(brushes)} 款水彩笔刷，可在面板或笔刷栏中选用")
        return {'FINISHED'}


class WC_OT_SelectBrush(Operator):
    """Select a specific Watercolor Brush"""
    bl_idname = "wc.select_brush"
    bl_label = "选择水彩笔刷"
    bl_options = {'REGISTER', 'UNDO'}

    brush_name: StringProperty()

    def execute(self, context):
        brush = bpy.data.brushes.get(self.brush_name)
        if brush is None:
            create_all_watercolor_brushes()
            brush = bpy.data.brushes.get(self.brush_name)

        activate_brush_safe(context, brush)
        return {'FINISHED'}


class WC_OT_LoadCustomPaper(Operator):
    """Load an external image as the watercolor paper grain texture"""
    bl_idname = "wc.load_custom_paper"
    bl_label = "导入自定义纸纹图片"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: StringProperty(subtype="FILE_PATH")

    def execute(self, context):
        if not self.filepath:
            return {'CANCELLED'}
        img = bpy.data.images.load(self.filepath, check_existing=True)
        tex = get_or_create_paper_texture()
        tex.type = 'IMAGE'
        tex.image = img
        self.report({'INFO'}, f"已应用自定义纸纹: {img.name}")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class WC_Properties(PropertyGroup):
    def update_paper_type(self, context):
        get_or_create_paper_texture(self.paper_type)

    def update_paper_scale(self, context):
        tex = bpy.data.textures.get(TEXTURE_NAME)
        if tex and hasattr(tex, "noise_scale"):
            tex.noise_scale = self.paper_grain_scale

    paper_type: EnumProperty(
        name="纸张质感 (Paper)",
        items=[
            ('COLD_PRESS', "冷压粗纹 (Cold Press)", "经典水彩纸凹凸肌理"),
            ('HOT_PRESS', "热压细纹 (Hot Press)", "细腻平滑的晕染纸面"),
            ('GRANULATION', "颜料沉淀 (Granulation)", "模拟矿物颜料颗粒沉淀"),
        ],
        default='COLD_PRESS',
        update=update_paper_type,
    )

    paper_grain_scale: FloatProperty(
        name="纸纹颗粒大小 (Scale)",
        description="调整水彩纸纹的颗粒细腻度",
        default=0.08,
        min=0.01,
        max=0.5,
        update=update_paper_scale,
    )


def draw_watercolor_panel(layout, context):
    scene = context.scene
    wc_props = scene.wc_props
    ipaint = context.tool_settings.image_paint
    active_brush = ipaint.brush if ipaint else None

    row = layout.row()
    row.scale_y = 1.3
    row.operator("wc.init_brushes", icon='BRUSH_DATA')

    box = layout.box()
    box.label(text="水彩笔刷预设 (Brush Presets):", icon='PRESET')
    preset_names = [
        ("WC_Wet_Wash (水彩湿画大铺色)", "湿画大铺色 (Wet Wash)"),
        ("WC_Glaze_Layer (水彩透色叠涂)", "透色叠涂 (Glaze)"),
        ("WC_Wet_Blend (水彩湿润融合)", "湿润融合/涂抹 (Smear)"),
        ("WC_Add_Water (水彩清水柔化)", "清水柔化 (Add Water)"),
        ("WC_Edge_Bloom (水彩水痕边缘)", "水痕边缘 (Edge Bloom)"),
        ("WC_Dry_Brush (水彩干画飞白)", "干画飞白 (Dry Brush)"),
    ]
    for b_name, label in preset_names:
        is_active = active_brush and active_brush.name == b_name
        op = box.operator(
            "wc.select_brush",
            text=label,
            depress=is_active,
            icon='RADIOBUT_ON' if is_active else 'RADIOBUT_OFF',
        )
        op.brush_name = b_name

    box_tex = layout.box()
    box_tex.label(text="纸纹与肌理 (Paper Texture):", icon='TEXTURE')
    box_tex.prop(wc_props, "paper_type", text="纸张")
    box_tex.prop(wc_props, "paper_grain_scale")
    box_tex.operator("wc.load_custom_paper", icon='FILE_IMAGE')

    if active_brush:
        box2 = layout.box()
        box2.label(text="当前笔刷参数 (Active Brush):", icon='SETTINGS')
        box2.prop(active_brush, "size", text="笔刷大小 (Size)")
        box2.prop(active_brush, "strength", text="水分/透明度 (Strength)")
        box2.prop(active_brush, "blend", text="透色混合模式 (Blend)")
        box2.prop(active_brush, "jitter", text="水彩抖动 (Jitter)")


class WC_PT_Panel_3D(Panel):
    """Watercolor Brush Panel in 3D Viewport Texture Paint"""
    bl_label = "水彩笔刷 (Watercolor)"
    bl_idname = "WC_PT_panel_3d"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Watercolor"
    bl_context = "imagepaint"

    def draw(self, context):
        draw_watercolor_panel(self.layout, context)


class WC_PT_Panel_2D(Panel):
    """Watercolor Brush Panel in Image Editor Paint"""
    bl_label = "水彩笔刷 (Watercolor)"
    bl_idname = "WC_PT_panel_2d"
    bl_space_type = 'IMAGE_EDITOR'
    bl_region_type = 'UI'
    bl_category = "Watercolor"
    bl_context = "paint"

    def draw(self, context):
        draw_watercolor_panel(self.layout, context)


classes = (
    WC_Properties,
    WC_OT_InitBrushes,
    WC_OT_SelectBrush,
    WC_OT_LoadCustomPaper,
    WC_PT_Panel_3D,
    WC_PT_Panel_2D,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.wc_props = PointerProperty(type=WC_Properties)


def unregister():
    del bpy.types.Scene.wc_props
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
