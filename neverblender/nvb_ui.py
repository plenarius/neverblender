"""TODO: DOC."""

import os

import bpy

from . import nvb_ops
from . import nvb_ops_set
from . import nvb_ops_anim
from . import nvb_ops_variants

from . import nvb_def
from . import nvb_utils
from . import nvb_mtr
from .nvb_materialnode import Materialnode


class NVB_UL_lensflares(bpy.types.UIList):
    """UI List for displaying lensflares."""

    def draw_item(self, context, layout, data, item, icon,
                  active_data, active_propname, index):
        """Draw a single lensflare."""

        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(text=item.texture, icon='NONE')
        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.label(text='', icon='PARTICLE_DATA')


class NVB_UL_anims(bpy.types.UIList):
    """UI List for displaying animations."""

    def draw_item(self, context, layout, data, item, icon,
                  active_data, active_propname, index):
        """Draw a single animation."""

        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.prop(item, 'name', text='', emboss=False)
            icn = 'CHECKBOX_DEHLT' if item.mute else 'CHECKBOX_HLT'
            layout.prop(item, 'mute', text='', icon=icn, emboss=False)
        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.label(text='', icon='POSE_DATA')


class NVB_UL_anim_events(bpy.types.UIList):
    """UI List for displaying animation events."""

    def draw_item(self, context, layout, data, item, icon,
                  active_data, active_propname, index):
        """Draw a single animation event."""

        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            split = layout.split(factor=0.7)
            split.prop(item, 'name', text='', emboss=False)
            row = split.row(align=True)
            row.prop(item, 'frame', text='', emboss=False)
        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.label(text='', icon='LIGHT')


class NVB_UL_amt_events(bpy.types.UIList):
    """UI List for displaying (armature) animation events."""

    def draw_item(self, context, layout, data, item, icon,
                  active_data, active_propname, index):
        """TODO: DOC."""

        # Supports all 3 layout types
        icn = 'LIGHT'
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            if index < len(nvb_def.animation_event_names):
                layout.label(text=item.name, translate=False, icon='NONE')
            else:
                layout.prop(item, 'name', text='', emboss=False)
            layout.prop(item, 'fire', text='', icon=icn, emboss=False)
        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.prop(item, 'fire', text='', icon=icn, emboss=False)


class NVB_UL_mtr_params(bpy.types.UIList):
    """TODO: DOC."""

    def draw_item(self, context, layout, data, item, icon,
                  active_data, active_propname, index):
        """TODO: DOC."""
        custom_icon = 'NONE'

        # Supports all 3 layout types
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(text=item.pname, icon=custom_icon)
            layout.label(text=item.ptype)
            layout.label(text=item.pvalue)
        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.label(text='', icon=custom_icon)


class NVB_UL_set_element(bpy.types.UIList):
    """TODO: DOC."""

    def draw_item(self, context, layout, data, item, icon,
                  active_data, active_propname, index):
        """TODO: DOC."""
        custom_icon = 'NONE'

        # Supports all 3 layout types
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(text=item.el_name, icon=custom_icon)
            layout.label(text=item.el_size)
        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.label(text='', icon=custom_icon)


class NVB_PT_aurorabase(bpy.types.Panel):
    """Property panel for additional properties needed for the mdl file.

    This is only visible if there is an aurora base present.
    """

    bl_label = 'Aurora Base Properties'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'object'

    @classmethod
    def poll(cls, context):
        """Only visible if there is an aurora base present."""
        mdl_base = nvb_utils.get_obj_mdl_base(context.object)
        return mdl_base is not None

    def draw(self, context):
        """Drwa the panel."""
        layout = self.layout
        mdl_base = nvb_utils.get_obj_mdl_base(context.object)

        split = layout.split(factor=0.33)
        col = split.column()
        col.label(text='Classification:')
        col.label(text='Supermodel:')
        col.label(text='Animation Scale:')
        col = split.column()
        col.prop(mdl_base.nvb, 'classification', text='')
        row = col.row(align=True)
        row.prop(mdl_base.nvb, 'supermodel', text='')
        row.operator('scene.nvb_superimport', icon='FILEBROWSER', text='')
        col.prop(mdl_base.nvb, 'animscale', text='')


class NVB_PT_dummy(bpy.types.Panel):
    """Property panel for additional properties needed for the mdl file.

    This is only available for EMPTY objects with a parent.
    It is located under the object panel in the properties window,
    """

    bl_label = 'Aurora Dummy Properties'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'object'

    @classmethod
    def poll(cls, context):
        """Render only when of EMTPY-type and has parent."""
        obj = context.object
        return (obj and (obj.type == 'EMPTY') and obj.parent is not None)

    def draw(self, context):
        """TODO: DOC."""
        obj = context.object
        layout = self.layout

        # Common properties for all types of Dummies
        box = layout.box()
        box.prop(obj.nvb, 'emptytype', text='Type')
        box.row().prop(obj.nvb, 'imporder')

        # Display properties depending on type of the empty
        if (obj.nvb.emptytype == nvb_def.Emptytype.REFERENCE):
            layout.separator()
            box = layout.box()
            box.prop(obj.nvb, 'refmodel')
            box.prop(obj.nvb, 'reattachable')


class NVB_PT_bone(bpy.types.Panel):
    """Property panel for bone properties.

    Holds additional bone properties used by the pseudo bone helper.
    """

    bl_label = 'Aurora Bone Properties'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'bone'

    @classmethod
    def poll(cls, context):
        """only visible if a bone is selected."""
        return context.object and (context.bone or context.edit_bone)

    def draw(self, context):
        """Draw the panel."""
        layout = self.layout
        obj = context.object
        bone = context.bone
        # Disabled in edit mode: Property is not properly saved
        layout.enabled = context.bone is not None
        # Get bone - independent of mode
        if not bone:
            edit_bone = context.edit_bone
            bone = obj.data.bones[edit_bone.name]
        # Settings for conversion to pseudo-bones
        box = layout.box()
        box.label(text='Conversion Settings')
        row = box.row()
        row.prop(bone.nvb, 'psd_bone_shape')


class NVB_PT_armature(bpy.types.Panel):
    """Property panel for armature properties.

    Tools for auto-generating armatures from a models skinmesh and copying
    animation from a models meshes.
    """

    bl_label = 'Aurora Armature Utilities'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'data'

    @classmethod
    def poll(cls, context):
        """Only visible for armatures."""
        return (context.object and context.object.type == 'ARMATURE')

    def draw(self, context):
        """Draw the panel."""
        obj = context.object
        addon = context.preferences.addons[__package__]
        layout = self.layout

        # Armature Helper
        box = layout.box()
        box.label(text='Generate Pseudo Bones')
        row = box.row()
        row.prop(addon.preferences, 'util_psb_anim_mode')
        row = box.row()
        sub = row.row()
        sub.enabled = (addon.preferences.util_psb_anim_mode == 'NONE') or \
                      (addon.preferences.util_psb_anim_mode == 'ACTION')
        sub.prop(addon.preferences, 'util_psb_insert_base')
        row.prop(addon.preferences, 'util_psb_insert_root')

        box.operator('nvb.amt_amt2psb', icon='BONE_DATA').use_existing = False
        layout.separator()

        box = layout.box()
        box.label(text='Apply Restpose')
        box.operator('nvb.amt_apply_pose', icon='UV_DATA')
        layout.separator()

        box = layout.box()
        box.label(text='Animation Transfer')
        box.prop(addon.preferences, 'util_psb_anim_mode')
        box.prop(obj.nvb, 'util_psb_anim_target')
        box.prop(obj.nvb, 'util_psb_anim_overwrite_anims')
        box.operator('nvb.amt_amt2psb', text='Copy Animations',
                     icon='UV_DATA').use_existing = True
        
        # Update single animation in-place
        box.separator()
        sub = box.column()
        target = obj.nvb.util_psb_anim_target
        if target and len(target.nvb.animList) > 0:
            anim = target.nvb.animList[target.nvb.animListIdx]
            sub.label(text=f'Update: "{anim.name}" ({anim.frameStart}-{anim.frameEnd})')
        else:
            sub.label(text='Update: (select target with animations)')
        sub.operator('nvb.amt_update_anim', text='Update Selected Animation',
                     icon='FILE_REFRESH')
        layout.separator()


class NVB_PT_set(bpy.types.Panel):
    """Property panel for loading set files.

    Tools for batch loading models with the data from a set file
    """

    bl_label = 'Aurora Set File'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'scene'

    @classmethod
    def poll(cls, context):
        """Draw panel in the scene properties."""
        return context.scene is not None

    def draw(self, context):
        """Draw the panel."""
        scene = context.scene
        layout = self.layout

        row = layout.row(align=True)
        row.prop(scene.nvb, 'set_filepath', text='')
        row.operator(nvb_ops_set.NVB_OT_set_open.bl_idname,
                     icon='FILE_FOLDER', text='')
        row.operator(nvb_ops_set.NVB_OT_set_reload.bl_idname,
                     icon='FILE_REFRESH', text='')

        layout.separator()
        row = layout.row()
        row.prop(scene.nvb, 'set_mode', expand=True)

        layout.separator()
        box = layout.box()
        row = box.row()
        if scene.nvb.set_mode == 'GP':
            row.template_list('NVB_UL_set_element', 'TheGroupList',
                              scene.nvb, 'set_group_list',
                              scene.nvb, 'set_group_list_idx')
        elif scene.nvb.set_mode == 'TR':
            row.template_list('NVB_UL_set_element', 'TheTerrainList',
                              scene.nvb, 'set_terrain_list',
                              scene.nvb, 'set_terrain_list_idx')
        elif scene.nvb.set_mode == 'CR':
            row.template_list('NVB_UL_set_element', 'TheCrosserList',
                              scene.nvb, 'set_crosser_list',
                              scene.nvb, 'set_crosser_list_idx')
        row = box.row()
        row.operator(nvb_ops_set.NVB_OT_set_massimport.bl_idname,
                     icon='IMPORT', text='Mass Import')


class NVB_PT_mtr(bpy.types.Panel):
    """Property panel for additional material properties (mtr files).


    """
    bl_label = 'Aurora MTR File'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'material'

    @classmethod
    def poll(cls, context):
        """TODO: DOC."""
        return (context.object and context.material is not None)

    def draw_header(self, context):
        mat = context.material

        self.layout.prop(mat.nvb.mtr, 'use', text="")

    def draw(self, context):
        """TODO: DOC."""
        layout = self.layout
        mat = context.material

        layout.enabled = mat.nvb.mtr.use

        if mat.nvb.mtr.use:
            # Say when the export writes no MTR (Mtr.is_needed)
            try:
                tex_list = [t if t else nvb_def.null for t in Materialnode.get_texture_list(mat)]
                if not nvb_mtr.Mtr.is_needed(mat, tex_list):
                    layout.label(text="Diffuse texture only: written into the MDL, no MTR", icon='INFO')
            except Exception:
                pass

        layout.separator()
        box = layout.box()
        box.prop(mat.nvb.mtr, 'mdl_bitmap')
        box.prop(mat.nvb.mtr, 'mdl_materialname')
        box.prop(mat.nvb.mtr, 'renderhint')
        box.prop(mat.nvb.mtr, 'shader_vs')
        box.prop(mat.nvb.mtr, 'shader_fs')

        layout.separator()
        box = layout.box()
        box.label(text="Parameters")
        row = box.row()
        row.template_list('NVB_UL_mtr_params', 'TheParamList',
                          mat.nvb.mtr, 'param_list',
                          mat.nvb.mtr, 'param_list_idx')
        col = row.column(align=True)
        col.operator('nvb.mtrparam_new', icon='ADD', text="")
        col.operator('nvb.mtrparam_delete', icon='REMOVE', text="")
        col.separator()
        if mat.nvb.mtr.param_list_idx >= 0 and \
           len(mat.nvb.mtr.param_list) > 0:
            plist = mat.nvb.mtr.param_list[mat.nvb.mtr.param_list_idx]
            row = box.row(align=True)
            row.prop(plist, 'pname', text="")
            row.prop(plist, 'ptype', text="")
            row = box.row()
            row.prop(plist, 'pvalue')


class NVB_PT_lamp_data(bpy.types.Panel):
    """Property panel for additional light or lamp properties.

    This holds all properties not supported by blender,
    but used by the aurora engine. This is only available for LIGHT objects.
    It is located under the object panel in the properties window.
    """

    bl_label = 'Aurora Light Properties'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'data'

    @classmethod
    def poll(cls, context):
        """Draw only ia a lamp object is selected."""
        return (context.object and context.object.type == 'LIGHT')

    def draw(self, context):
        """Draw the panel."""
        obj = context.object
        data = obj.data
        layout = self.layout
        layout.prop(data.nvb, 'lightpriority', text='Lightpriority')
        split = layout.split()
        col = split.column(align=True)
        col.prop(data.nvb, 'ambientonly', text='Ambient Only')
        col.prop(data.nvb, 'shadow', text='Shadows')
        col = split.column(align=True)
        col.prop(data.nvb, 'fadinglight', text='Fading')
        col.prop(data.nvb, 'isdynamic', text='Is dynamic')
        col.prop(data.nvb, 'affectdynamic', text='Affect dynamic')


class NVB_PT_lamp_lensflares(bpy.types.Panel):
    """Property panel for additional light or lamp properties.

    This holds all properties not supported by blender,
    but used by the aurora engine. This is only available for LIGHT objects.
    It is located under the object panel in the properties window.
    """

    bl_label = 'Aurora Lensflares'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'data'

    @classmethod
    def poll(cls, context):
        """Draw only ia a lamp object is selected."""
        return (context.object and context.object.type == 'LIGHT')

    def draw(self, context):
        """Draw the panel."""
        obj = context.object
        data = obj.data
        layout = self.layout
        # Lens flares
        row = layout.row()
        row.prop(data.nvb, 'uselensflares')
        sub = row.row(align=True)
        sub.enabled = data.nvb.uselensflares
        sub.prop(data.nvb, 'flareradius', text='Radius')

        row = layout.row()
        row.enabled = data.nvb.uselensflares
        row.template_list('NVB_UL_lensflares', 'TheFlareList',
                          data.nvb, 'flareList',
                          data.nvb, 'flareListIdx')
        col = row.column(align=True)
        col.operator('nvb.lightflare_new', icon='ADD', text='')
        col.operator('nvb.lightflare_delete', icon='REMOVE', text='')
        col.separator()
        col.operator('nvb.lightflare_move',
                     icon='TRIA_UP', text='').direction = 'UP'
        col.operator('nvb.lightflare_move',
                     icon='TRIA_DOWN', text='').direction = 'DOWN'
        flare_idx = data.nvb.flareListIdx
        if flare_idx >= 0 and len(data.nvb.flareList) > flare_idx:
            item = data.nvb.flareList[flare_idx]
            sub = layout.column()
            sub.enabled = data.nvb.uselensflares
            sub.prop(item, 'texture')
            sub.row().prop(item, 'colorshift')
            row = sub.row()
            row.prop(item, 'size')
            row.prop(item, 'position')


class NVB_PT_mesh_object(bpy.types.Panel):
    """Property panel for additional mesh properties.

    This holds all properties not supported by blender,
    but used by the aurora engine. This is only available for MESH objects.
    It is located under the object panel in the properties window.
    """

    bl_label = 'Aurora Mesh Properties'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'object'

    @classmethod
    def poll(cls, context):
        """Draw only ia a mesh object is selected."""
        return (context.object and context.object.type == 'MESH')

    def draw(self, context):
        """Draw the panel."""
        obj = context.object
        layout = self.layout
        # Common properties for all types of meshes
        box = layout.box()
        split = box.split(factor=0.33)
        col = split.column()
        col.label(text='Type:')
        col.label(text='Wirecolor:')
        col = split.column()
        col.prop(obj.nvb, 'meshtype', text='')
        col.prop(obj, 'color', text='')
        box.row().prop(obj.nvb, 'imporder')

        # Additional props for emitters
        if (obj.nvb.meshtype == nvb_def.Meshtype.EMITTER):
            layout.separator()

        # Additional props for aabb walkmeshes
        elif obj.nvb.meshtype == nvb_def.Meshtype.AABB:
            layout.separator()
            box = layout.box()
            box.label(text='AABB Properties')

            box.operator('nvb.util_genwok',
                         text='Setup Materials', icon='MATERIAL')
            box.label(text='(Warning: Removes current materials)')
        # Trimesh, danglymesh, skin
        else:
            layout.separator()
            box = layout.box()
            box.label(text='Trimesh Properties')

            row = box.row()
            box.prop(obj.nvb, 'shininess', text='Shininess')
            box.prop(obj.nvb, 'alpha', text='Alpha')

            split = box.split(factor=0.33)
            col = split.column()
            col.label(text='Ambient:')
            col.label(text='Diffuse:')
            col.label(text='Specular:')
            col.label(text='Self-Illumination:')
            col = split.column()
            col.prop(obj.nvb, 'ambient', text='')
            col.prop(obj.nvb, 'diffuse', text='')
            col.prop(obj.nvb, 'specular', text='')
            col.prop(obj.nvb, 'selfillum', text='')

            box.prop(obj.nvb, 'tilefade', text='Tilefade')
            split = box.split()
            col = split.column()
            col.prop(obj.nvb, 'render', text='Render')
            col.prop(obj.nvb, 'shadow', text='Shadow')
            col = split.column()
            col.prop(obj.nvb, 'beaming', text='Beaming')
            col.prop(obj.nvb, 'inheritcolor', text='Inherit Color')
            col.prop(obj.nvb, 'rotatetexture', text='Rotate Texture')

            box.prop(obj.nvb, 'transparencyhint', text='Transparency Hint')
            row = box.row()
            row.label(text='Smoothgroups')
            row.prop(obj.nvb, 'smoothgroup', text='Smooth Group', expand=True)

            # Additional props for danglymeshes
            if (obj.nvb.meshtype == nvb_def.Meshtype.DANGLYMESH):
                layout.separator()
                box = layout.box()
                box.label(text='Danglymesh Properties')

                box.prop_search(obj.nvb, 'constraints', obj, 'vertex_groups',
                                text='Constraints')
                box.prop(obj.nvb, 'period', text='Period')
                box.prop(obj.nvb, 'tightness', text='Tightness')
                box.prop(obj.nvb, 'displacement', text='Displacement')

            # Additional props for skins
            elif (obj.nvb.meshtype == nvb_def.Meshtype.SKIN):
                pass

            # Additional props for Animmeshes
            elif (obj.nvb.meshtype == nvb_def.Meshtype.ANIMMESH):
                pass
                # layout.separator()
                # box = layout.box()
                # box.label(text='Animmesh Properties')


class NVB_PT_collection(bpy.types.Panel):
    """Property panel for additional setfile.

    This holds all properties neede for tileset set files
    """

    bl_label = 'Aurora Properties'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'collection'

    @classmethod
    def poll(cls, context):
        """Always draw."""
        return bool(context.collection)

    def draw(self, context):
        """Draw the panel."""
        collection = context.collection
        layout = self.layout

        box = layout.box()
        box.label(text='Tileset Group')
        split = box.split(factor=0.5)
        col = split.column()
        col.label(text='Rows')
        col.label(text='Columns')
        col = split.column()
        col.prop(collection.nvb.nfo, 'tile_group_dim', text="")


class NVB_PT_object_nfo(bpy.types.Panel):
    """Property panel for additional setfile.

    This holds all properties neede for tileset set files
    """

    bl_label = 'Aurora Tileset'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'object'

    @classmethod
    def poll(cls, context):
        """Draw only if part of a valid mdl is selected."""
        aurora_base = nvb_utils.get_obj_mdl_base(context.object)
        return aurora_base is not None

    def draw(self, context):
        """Draw the panel."""
        aurora_base = nvb_utils.get_obj_mdl_base(context.object)
        layout = self.layout

        # General Properties
        box = layout.box()
        box.label(text='General')
        box.prop(aurora_base.nvb.nfo, 'tile_id')
        split = box.split(factor=0.66)
        col = split.column()
        col.prop(aurora_base.nvb.nfo, 'tile_pathnode', text="Path")
        col.prop(aurora_base.nvb.nfo, 'tile_visnode', text="Visibility")
        col = split.column()
        col.prop(aurora_base.nvb.nfo, 'tile_pathnode_orientation', text="")
        col.prop(aurora_base.nvb.nfo, 'tile_visnode_orientation', text="")
        box.prop(aurora_base.nvb.nfo, 'tile_doors')
        box.prop(aurora_base.nvb.nfo, 'tile_imagemap2d')

        # Crosser Properties
        box = layout.box()
        box.label(text='Crosser')
        box.prop(aurora_base.nvb.nfo, 'tile_crosser_top')
        box.prop(aurora_base.nvb.nfo, 'tile_crosser_right')
        box.prop(aurora_base.nvb.nfo, 'tile_crosser_bottom')
        box.prop(aurora_base.nvb.nfo, 'tile_crosser_left')

        # Terrain properties
        box = layout.box()
        box.label(text='Terrain')
        split = box.split(factor=0.66)
        col = split.column()
        col.prop(aurora_base.nvb.nfo, 'tile_terrain_topright')
        col.prop(aurora_base.nvb.nfo, 'tile_terrain_bottomright')
        col.prop(aurora_base.nvb.nfo, 'tile_terrain_bottomleft')
        col.prop(aurora_base.nvb.nfo, 'tile_terrain_topleft')
        col = split.column()
        col.prop(aurora_base.nvb.nfo, 'tile_terrain_topright_height')
        col.prop(aurora_base.nvb.nfo, 'tile_terrain_bottomright_height')
        col.prop(aurora_base.nvb.nfo, 'tile_terrain_bottomleft_height')
        col.prop(aurora_base.nvb.nfo, 'tile_terrain_topleft_height')


class NVB_MT_animlist_specials(bpy.types.Menu):
    """Animation List Specials."""

    bl_label = "Animation List Specials"

    def draw(self, context):
        """Draw the panel."""
        layout = self.layout
        layout.operator(nvb_ops_anim.NVB_OT_anim_moveback.bl_idname,
                        icon='LOOP_FORWARDS')
        layout.operator(nvb_ops_anim.NVB_OT_anim_pad.bl_idname,
                        icon='FULLSCREEN_ENTER')
        layout.operator(nvb_ops_anim.NVB_OT_anim_crop.bl_idname,
                        icon='FULLSCREEN_EXIT')
        layout.operator(nvb_ops_anim.NVB_OT_anim_scale.bl_idname,
                        icon='SORTSIZE')
        layout.operator(nvb_ops_anim.NVB_OT_anim_clone.bl_idname,
                        icon='NODETREE')


class NVB_PT_animlist(bpy.types.Panel):
    """Property panel for animationslist.

    Property panel for additional properties needed for the mdl file
    format. This is only available for EMPTY objects.
    It is located under the object data panel in the properties window
    """

    bl_label = 'Aurora Animations'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'object'

    @classmethod
    def poll(cls, context):
        """Draw only if part of a valid mdl is selected."""
        mdl_base = nvb_utils.get_obj_mdl_base(context.object)
        return mdl_base is not None

    def draw(self, context):
        """Draw the panel."""
        layout = self.layout
        mdl_base = nvb_utils.get_obj_mdl_base(context.object)
        if mdl_base:
            # Display and add/remove animations
            row = layout.row()
            row.template_list('NVB_UL_anims', 'TheAnimList',
                              mdl_base.nvb, 'animList',
                              mdl_base.nvb, 'animListIdx',
                              rows=7)
            col = row.column(align=True)
            col.operator('nvb.anim_new', icon='ADD', text='')
            col.operator('nvb.anim_delete', icon='REMOVE', text='')
            col.separator()
            col.operator('nvb.anim_move',
                         icon='TRIA_UP', text='').direction = 'UP'
            col.operator('nvb.anim_move',
                         icon='TRIA_DOWN', text='').direction = 'DOWN'
            col.separator()
            col.operator('nvb.anim_focus',
                         icon='PREVIEW_RANGE', text='')
            col.menu('NVB_MT_animlist_specials',
                     icon='PLUS', text="")
            anim_list = mdl_base.nvb.animList
            anim_list_idx = mdl_base.nvb.animListIdx
            if anim_list_idx >= 0 and len(anim_list) > anim_list_idx:
                anim = anim_list[anim_list_idx]
                row = layout.row()
                row.prop(anim, 'name')
                row = layout.row()
                row.prop(anim, 'root_obj')
                row = layout.row()
                row.prop(anim, 'transtime')
                row = layout.row()
                split = row.split()
                col = split.column(align=True)
                col.prop(anim, 'frameStart')
                col.prop(anim, 'frameEnd')

                # Event Helper. Display and add/remove events.
                box = layout.box()
                box.label(text='Events')

                row = box.row()
                row.template_list('NVB_UL_anim_events', 'TheEventList',
                                  anim, 'eventList',
                                  anim, 'eventListIdx')
                col = row.column(align=True)
                col.operator('nvb.anim_event_new', text='', icon='ADD')
                col.operator('nvb.anim_event_delete', text='', icon='REMOVE')
                col.separator()
                col.operator('nvb.anim_event_move',
                             icon='TRIA_UP', text='').direction = 'UP'
                col.operator('nvb.anim_event_move',
                             icon='TRIA_DOWN', text='').direction = 'DOWN'
            layout.separator()


class NVB_PT_amt_events(bpy.types.Panel):
    """Property panel for armature animation events.

    Property panel for additional properties needed for the mdl file
    format.
    """

    bl_label = 'Aurora Armature Events'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'object'

    @classmethod
    def poll(cls, context):
        """Draw only if an armature is selected."""
        return context.object and context.object.type == 'ARMATURE'

    def draw_header(self, context):
        """Draw a header with integrated activate button."""
        amt = context.object
        self.layout.prop(amt.nvb, 'use_amt_events', text='')

    def draw(self, context):
        """Draw the panel."""
        layout = self.layout
        amt = context.object

        layout.enabled = amt.nvb.use_amt_events

        # Display and add/remove events.
        row = layout.row()
        row.template_list('NVB_UL_amt_events', 'TheAmtEventList',
                          amt.nvb, 'amt_event_list',
                          amt.nvb, 'amt_event_list_idx',
                          rows=7)
        col = row.column(align=True)
        col.operator('nvb.amt_event_new', icon='ADD', text='')
        col.operator('nvb.amt_event_delete', icon='REMOVE', text='')


class NVB_PT_utils(bpy.types.Panel):
    """Property panel for Tools.

    Property panel with utilities
    """

    bl_label = 'Aurora Utilities'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'object'

    @classmethod
    def poll(cls, context):
        """Draw only if part of a valid mdl is selected."""
        return True
        # aurora_base = nvb_utils.get_obj_mdl_base(context.object)
        # return aurora_base is not None

    def draw(self, context):
        """Draw the panel."""
        layout = self.layout
        aurora_base = nvb_utils.get_obj_mdl_base(context.object)
        addon = context.preferences.addons[__package__]
        addon_prefs = addon.preferences
        render = context.scene.render
        if aurora_base:
            # Armature Helper
            box = layout.box()
            box.label(text='Armature Helper')

            split = box.split(factor=0.33)
            col = split.column()
            col.label(text='Source: ')
            col.label(text='Animations: ')
            col = split.column()
            row = col.row()
            row.prop(addon_prefs, 'util_amt_src', expand=True)
            col.prop(addon_prefs, 'util_amt_anim_mode', text='')
            row = box.row()
            row.prop(addon_prefs, 'util_amt_connect')
            row.prop(addon_prefs, 'util_amt_strip_name')
            row = box.row()
            row.prop(addon_prefs, 'util_amt_ignore_invisible')
            row.prop(addon_prefs, 'util_amt_hook_skinmeshes')
            row = box.row()
            row.prop(addon_prefs, 'util_amt_use_world_coords')
            box.operator('nvb.amt_psb2amt', icon='BONE_DATA')
            layout.separator()

            # Transform Helper
            box = layout.box()
            box.label(text='Transform Helper')

            row = box.row()
            row.column().prop(aurora_base, 'location')
            row.column().prop(aurora_base, 'scale')
            box.operator('nvb.util_transform', icon='SORTSIZE')
            layout.separator()

            # Node Setup Helper
            box = layout.box()
            box.label(text='Node Setup Helper')

            row = box.row()
            row.prop(addon_prefs, 'util_nodes_type', expand=True)
            if addon_prefs.util_nodes_type == nvb_def.Walkmeshtype.PWK:
                box.prop(addon_prefs, 'util_nodes_pwk_mode')
                split = box.split(factor=0.33)
                col = split.column()
                col = split.column()
                col.row().prop(addon_prefs, 'util_nodes_pwk_detect_islands')
                box.operator('nvb.util_nodes_pwk', icon='QUESTION')
            elif addon_prefs.util_nodes_type == nvb_def.Walkmeshtype.DWK:
                box.prop(addon_prefs, 'util_nodes_dwk_mode')
                box.label(text='')
                box.operator('nvb.util_nodes_dwk', icon='QUESTION')
            elif addon_prefs.util_nodes_type == nvb_def.Walkmeshtype.WOK:
                box.label(text='')
                box.label(text='')
                box.operator('nvb.util_nodes_tile', icon='QUESTION')
            layout.separator()

            # Shadowbox Helper
            box = layout.box()
            box.label(text='Shadowbox Helper')
            box.operator('nvb.util_shadowbox', icon='MESH_CUBE')
            layout.separator()

            # Minimap Helper
            box = layout.box()
            box.label(text='Minimap Helper')

            split = box.split(factor=0.33)
            col = split.column()
            col.label(text='Size:')
            col = split.column()
            col.prop(render, 'resolution_y', text='')

            row = box.row(align=True)
            row.operator(nvb_ops.NVB_OT_util_minimap.bl_idname,text='Render Minimap', icon='RENDER_STILL')
            layout.separator()

            # NFO Helper
            box = layout.box()
            box.label(text='Setfile Helper')

            layout.separator()

       # Tileslicer
        box = layout.box()
        box.label(text='Tileslicer')

        box.operator('nvb.util_tileslicer', icon='SORTSIZE')
        layout.separator()

        layout.separator()


class NVB_PT_emitter(bpy.types.Panel):
    """Property panel for emitter properties.

    Property holding additional propeties for particle systems
    """
    bl_label = 'Aurora Emitter'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'particle'
    COMPAT_ENGINES = {'BLENDER_RENDER', 'BLENDER_EEVEE', 'BLENDER_WORKBENCH'}

    @classmethod
    def particle_panel_poll(cls, context):
        """Get particle settings status."""
        engine = context.engine
        psys_settings = cls.particle_get_settings(context)

        if psys_settings:
            return psys_settings.is_fluid is False and (engine in cls.COMPAT_ENGINES)
        return False

    @classmethod
    def particle_get_settings(cls, context):
        """Get particle settings from context."""
        if context.particle_system:
            return context.particle_system.settings
        elif isinstance(context.space_data.pin_id, bpy.types.ParticleSettings):
            return context.space_data.pin_id
        return None

    @classmethod
    def particle_panel_enabled(cls, context, psys):
        """Determine if the particle panel is enabled."""
        if psys is None:
            return True
        phystype = psys.settings.physics_type
        if psys.settings.type in {'EMITTER', 'REACTOR'} and \
           phystype in {'NO', 'KEYED'}:
            return True
        else:
            return (psys.point_cache.is_baked is False) and \
                   (not psys.is_edited) and \
                   (not context.particle_system_editable)

    @classmethod
    def poll(cls, context):
        """Draw only if a particle system is selected."""
        part = NVB_PT_emitter.particle_get_settings(context)
        if part:
            return not part.is_fluid
        return False

    def draw(self, context):
        """Draw the panel."""
        layout = self.layout
        part_system = context.particle_system
        part_settings = NVB_PT_emitter.particle_get_settings(context)

        layout.enabled = \
            NVB_PT_emitter.particle_panel_enabled(context, part_system) and \
            (part_system is None or not part_system.has_multiple_caches) and \
            part_settings.type == 'EMITTER'

        box = layout.box()
        box.label(text="Particle Style")
        split = box.split(factor=0.25)
        col = split.column()
        col.label(text="Update:")
        col.label(text="")
        col.label(text="Render:")
        col.label(text="Blend:")
        col.label(text="Spawn:")
        col = split.column()
        col.prop(part_settings.nvb, "update", text="")
        sub = col.row()
        sub.enabled = part_settings.nvb.update == 'single'
        sub.prop(part_settings.nvb, "loop")
        col.prop(part_settings.nvb, "render", text="")
        col.prop(part_settings.nvb, "blend", text="")
        col.prop(part_settings.nvb, "spawntype", text="")
        box.prop(part_settings.nvb, "renderorder")
        layout.separator()

        box = layout.box()
        box.label(text="Particle Settings")
        split = box.split()
        col = split.column()
        col.prop(part_settings.nvb, "birthrate")
        col.prop(part_settings.nvb, "lifeexp")
        col.prop(part_settings.nvb, "spread")
        col.prop(part_settings.nvb, "mass")
        col = split.column()
        col.prop(part_settings, "normal_factor", text="Velocity")
        col.prop(part_settings, "factor_random", text="Rand. Velocity")
        col.label(text="")
        col.prop(part_settings, "angular_velocity_factor", text="Rotation")

        row = box.row()
        row.prop(part_settings.nvb, "affectedbywind")
        row.prop(part_settings.nvb, "splat")

        split = box.split(factor=0.25)
        col = split.column()
        col.label(text="Color:")
        col.label(text="Alpha:")
        col.label(text="Size X:")
        col.label(text="Size Y:")
        col.separator()
        col.label(text="Bounce:")
        col = split.column()
        row = col.row(align=True)
        row.prop(part_settings.nvb, "colorstart", text="")
        row.prop(part_settings.nvb, "colorend", text="")
        row = col.row(align=True)
        row.prop(part_settings.nvb, "alphastart", text="Start")
        row.prop(part_settings.nvb, "alphaend", text="End")
        row = col.row(align=True)
        row.prop(part_settings.nvb, "sizestart", text="Start")
        row.prop(part_settings.nvb, "sizeend", text="End")
        row = col.row(align=True)
        row.prop(part_settings.nvb, "sizestart_y", text="Start")
        row.prop(part_settings.nvb, "sizeend_y", text="End")
        col.separator()
        row = col.row(align=True)
        row.prop(part_settings.nvb, "bounce", text="")
        sub = row.row()
        sub.enabled = part_settings.nvb.bounce is True
        sub.prop(part_settings.nvb, "bounce_co", text="")
        box.prop(part_settings.nvb, "blurlength")
        box.prop(part_settings.nvb, "deadspace")
        layout.separator()

        box = layout.box()
        box.label(text="Texture")
        box.row().prop(part_settings.nvb, "particletype", expand=True)
        if part_settings.nvb.particletype == 'chunk':
            split = box.split(factor=0.25)
            col = split.column()
            col.label(text="Chunk:")
            col = split.column()
            col.prop(part_settings.nvb, "chunkname", text="")
        else:
            split = box.split(factor=0.25)
            col = split.column()
            col.label(text="Texture:")
            col.label()
            col.label()
            col.separator()
            col.label(text="Grid:")
            col.label(text="Frame:")

            col = split.column()
            col.prop(part_settings.nvb, "texture", text="")
            col.prop(part_settings.nvb, "twosidedtex")
            col.prop(part_settings.nvb, "m_istinted")
            col.separator()
            row = col.row(align=True)
            row.prop(part_settings.nvb, "xgrid", text="X")
            row.prop(part_settings.nvb, "ygrid", text="Y")
            row = col.row(align=True)
            row.prop(part_settings.nvb, "framestart", text="Start")
            row.prop(part_settings.nvb, "frameend", text="End")
            col.prop(part_settings.nvb, "random")
            col.prop(part_settings.nvb, "fps")
        layout.separator()

        box = layout.box()
        box.prop(part_settings.nvb, "p2p", text="Point to Point")
        sub = box.column()
        sub.enabled = part_settings.nvb.p2p is True
        sub.row().prop(part_settings.nvb, "p2p_sel", expand=True)
        sub.separator()
        if part_settings.nvb.p2p_sel == '2':  # Gravity type p2p
            sub.prop(part_settings.nvb, "grav")
            sub.prop(part_settings.nvb, "drag")
            sub.prop(part_settings.nvb, "threshold")
        else:  # Bezier type p2p
            sub.prop(part_settings.nvb, "p2p_src")
            sub.prop(part_settings.nvb, "p2p_target")
            sub.prop(part_settings.nvb, "combinetime")
        layout.separator()

        box = layout.box()
        box.label(text="Blast Properties")
        box.enabled = part_settings.nvb.update == 'explosion'
        row = box.row()
        row.prop(part_settings.nvb, "blastradius")
        row.prop(part_settings.nvb, "blastlength")
        layout.separator()

        box = layout.box()
        box.label(text="Lightning Properties")
        box.enabled = part_settings.nvb.update == 'lightning'
        box.prop(part_settings.nvb, "lightningdelay")
        box.prop(part_settings.nvb, "lightningradius")
        box.prop(part_settings.nvb, "lightningscale")
        layout.separator()

        box = layout.box()
        box.label(text="Inheritance")
        split = box.split()
        col = split.column()
        col.prop(part_settings.nvb, "inherit")
        col.prop(part_settings.nvb, "inheritvel")
        col = split.column()
        col.prop(part_settings.nvb, "inherit_local")
        col.prop(part_settings.nvb, "inherit_part")
        layout.separator()


class NVB_UL_cmfindings(bpy.types.UIList):
    """List of cleanmodels findings from the last export."""

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        icons = {"fatal": 'CANCEL', "error": 'ERROR', "warning": 'ERROR', "info": 'INFO'}
        row = layout.row(align=True)
        row.label(text="{}: {}".format(item.check, item.node or os.path.basename(item.file)),
                  icon=icons.get(item.severity, 'INFO'))
        if item.node:
            op = row.operator("nvb.cm_select_node", text="", icon='RESTRICT_SELECT_OFF')
            op.node = item.node


class NVB_PT_cleanmodels(bpy.types.Panel):
    """cleanmodels findings of the last export (Scene properties)."""

    bl_label = "cleanmodels"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'scene'

    @classmethod
    def poll(cls, context):
        return len(context.scene.nvb_cm_findings) > 0

    def draw(self, context):
        scene = context.scene
        layout = self.layout
        layout.template_list("NVB_UL_cmfindings", "", scene, "nvb_cm_findings",
                             scene, "nvb_cm_findings_index", rows=6)
        if 0 <= scene.nvb_cm_findings_index < len(scene.nvb_cm_findings):
            item = scene.nvb_cm_findings[scene.nvb_cm_findings_index]
            box = layout.box()
            col = box.column(align=True)
            col.label(text="{} ({})".format(item.check, item.severity))
            # wrap the message over several lines
            words, line = item.message.split(), ""
            for w in words:
                if len(line) + len(w) > 70:
                    col.label(text=line)
                    line = ""
                line += w + " "
            if line:
                col.label(text=line)
        layout.operator("nvb.cm_clear_findings", icon='X')


class NVB_UL_cm_bodies(bpy.types.UIList):
    """Bodies cleanmodels can make variants for."""

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        # Fixed columns: body, same shape, fit, existing file
        split = layout.split(factor=0.45)
        row = split.row(align=True)
        row.prop(item, "use", text="")
        row.label(text="{}  {} {}".format(item.name, item.race, item.phenotype_name))
        split = split.split(factor=0.3)
        split.label(text="= " + item.same_shape if item.same_shape else "")
        split = split.split(factor=0.55)
        if item.learned_from > 0:
            split.label(text="learned ({})".format(item.learned_from))
        elif item.learned_from == 0:
            split.label(text="measured")
        else:
            split.label(text="")
        split.label(text="exists" if item.exists else "", icon='FILE_TICK' if item.exists else 'NONE')


class NVB_PT_cm_variants(bpy.types.Panel):
    """Make a robe's, cloak's or armour part's variants with cleanmodels."""

    bl_label = "cleanmodels Variants"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'scene'
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        settings = context.scene.nvb_cm_variants
        mdl_base = nvb_ops_variants.get_model(context)
        cm_path, error = nvb_ops_variants.get_cleanmodels(context)
        if not cm_path:
            layout.label(text=error, icon='INFO')
            return

        # Resources: used by every list and by Make Variants
        box = layout.box()
        box.label(text="Resources (custom bodies, 2da tables)")
        row = box.row()
        row.template_list("NVB_UL_cm_resources", "", settings, "resources",
                          settings, "resources_index", rows=2)
        col = row.column(align=True)
        col.operator("nvb.cm_resource_add", icon='ADD', text="")
        col.operator("nvb.cm_resource_remove", icon='REMOVE', text="")

        if not mdl_base:
            layout.label(text="Select a robe, cloak or armour part to make variants", icon='INFO')
            return
        layout.label(text="Model: " + mdl_base.name, icon='OUTLINER_OB_ARMATURE')

        # Bodies
        box = layout.box()
        row = box.row()
        row.label(text="Bodies")
        row.operator("nvb.cm_variants_bodies", icon='FILE_REFRESH')
        if settings.bodies and settings.bodies_model == mdl_base.name:
            if nvb_ops_variants.body_list_stale(context):
                box.label(text="Output folder or resources changed: Find Bodies again", icon='ERROR')
            box.template_list("NVB_UL_cm_bodies", "", settings, "bodies",
                              settings, "bodies_index", rows=6)
            row = box.row(align=True)
            row.operator("nvb.cm_variants_select", text="All").action = 'ALL'
            row.operator("nvb.cm_variants_select", text="None").action = 'NONE'
        else:
            box.label(text="Every body of the model's gender (Find Bodies to choose)")

        # Fit
        box = layout.box()
        box.label(text="Fit")
        # Settings that change none of the chosen variants are greyed out (cleanmodels 4.8.0+)
        adjusts = nvb_ops_variants.active_adjusts(settings) \
            if settings.bodies_model == mdl_base.name else None
        row = box.row(align=True)
        for name in ("width", "length"):
            sub = row.row(align=True)
            sub.active = adjusts is None or name in adjusts
            sub.prop(settings, name)
        col = box.column(align=True)
        for region in ("shoulders", "chest", "waist", "hips", "hem"):
            sub = col.row(align=True)
            sub.active = adjusts is None or region in adjusts
            sub.prop(settings, region)
        if adjusts is not None and len(adjusts) < 7:
            box.label(text="Greyed out: no effect on the chosen variants", icon='INFO')

        # Output
        box = layout.box()
        box.label(text="Output")
        box.prop(settings, "output_dir")
        row = box.row()
        row.prop(settings, "compile_binary")
        row.prop(settings, "overwrite")
        box.prop(settings, "previews")

        layout.operator("nvb.cm_variants", icon='MOD_CLOTH')
        if settings.last_result:
            layout.label(text=settings.last_result, icon='INFO')


class NVB_UL_cm_resources(bpy.types.UIList):
    """Folders and haks cleanmodels searches."""

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        row = layout.row(align=True)
        row.prop(item, "use", text="")
        row.prop(item, "path", text="")


class NVB_UL_cm_all_bodies(bpy.types.UIList):
    """Every body in the game install and the resources."""

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        split = layout.split(factor=0.12)
        split.label(text=item.name, icon='FILE_NEW' if item.custom else 'NONE')
        split = split.split(factor=0.2)
        split.label(text=item.race)
        split = split.split(factor=0.3)
        split.label(text="{} {}".format(item.phenotype, item.phenotype_name).strip())
        split = split.split(factor=0.15)
        split.label(text="{} parts".format(item.parts))
        split.label(text=item.notes)

    def filter_items(self, context, data, propname):
        """Search by prefix, race or phenotype name; keep the list's order."""
        items = getattr(data, propname)
        flags = [self.bitflag_filter_item] * len(items)
        if self.filter_name:
            needle = self.filter_name.lower()
            flags = [self.bitflag_filter_item if needle in " ".join(
                (b.name, b.race, b.phenotype_name, str(b.phenotype), "custom" if b.custom else "")).lower()
                else 0 for b in items]
        if self.use_filter_invert:
            flags = [self.bitflag_filter_item & ~f for f in flags]
        return flags, []


class NVB_PT_cm_all_bodies(bpy.types.Panel):
    """Every body cleanmodels finds in the game install and the resources."""

    bl_label = "All Bodies"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'scene'
    bl_parent_id = 'NVB_PT_cm_variants'
    bl_options = {'DEFAULT_CLOSED'}

    @classmethod
    def poll(cls, context):
        return nvb_ops_variants.get_cleanmodels(context)[0] is not None

    def draw(self, context):
        layout = self.layout
        settings = context.scene.nvb_cm_variants
        row = layout.row()
        if settings.all_bodies:
            custom = sum(1 for b in settings.all_bodies if b.custom)
            text = "{} bodies".format(len(settings.all_bodies))
            if custom:
                text += ", {} only in the resources".format(custom)
            row.label(text=text)
        else:
            row.label(text="Bodies in the game install and the resources")
        row.operator("nvb.cm_all_bodies", icon='FILE_REFRESH')
        if settings.all_bodies:
            layout.template_list("NVB_UL_cm_all_bodies", "", settings, "all_bodies",
                                 settings, "all_bodies_index", rows=10)
