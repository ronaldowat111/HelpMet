"""HelpMet: model 3D helm + pod buat visual proposal / video (Blender 4.x).

Jalankan:
  - Dari Blender: tab Scripting > Open file ini > Run Script
  - Headless + render:  blender -b -P helpmet_blender.py -- --render

Hasil (folder yang sama dengan script):
  HelpMet_helmet.blend, textures/aruco_07.png, renders/*.png

Isi:
  Helm generik (shell + brim), suspension (headband + strap), pod v0.2 (ukuran sama dengan
  hardware/fusion/HelpMetPod/HelpMetPod.py) + battery pack + snap arm, tombol, USB-C,
  kabel 6-core lewat bawah bibir helm ke clip headband (motor + VCNL4040), stiker ArUco
  DICT_4X4_50 (pola asli) di atas + kiri + kanan.

Ini model visual, bukan CAD buat print. Ukuran helm generik: ganti SHELL_* sesuai helm asli.
Sumbu: X = kanan helm (dari belakang: kiri), -Y = depan, Z = atas. Unit 1 BU = 1 m.
"""

import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

MM = 0.001
HERE = os.path.dirname(os.path.abspath(__file__))

# ===================== PARAMETER (mm) =====================
HELMET_ID = 7
ARUCO_BITS = {  # DICT_4X4_50, 4x4 bit dalam border hitam, baris atas -> bawah, 1 = putih
    0: '1011010100110010', 1: '0000111110011010', 2: '0011001100101101',
    3: '1001100101000110', 4: '0101010010011110', 5: '0111100111001101',
    6: '1001111000101110', 7: '1100010011110010', 8: '1111111011011010',
    9: '1100111101010110', 10: '1111100110010001', 11: '0001000110100111',
}

SHELL_A, SHELL_B, SHELL_C = 105.0, 135.0, 125.0   # setengah lebar X, setengah panjang Y, tinggi Z
SHELL_T = 3.0
BRIM_FRONT, BRIM_SIDE, BRIM_BACK = 55.0, 15.0, 12.0
BRIM_T = 3.0
BRIM_DROOP = 0.22                                 # turun Z per mm lebar brim

BAND_A, BAND_B = 80.0, 100.0                      # headband (kepala ±160 x 200)
BAND_Z0, BAND_Z1 = -12.0, 12.0
STRAP_TOP_Z = 95.0
CLIP_SIZE = (38.0, 8.0, 27.5)                     # forehead clip (X, tebal, Z)
CLIP_FRONT = True                                 # False = clip di tengkuk

# Pod v0.2 (sama dengan HelpMetPod.py)
POD_W, POD_H = 36.0, 46.0
BASE_H, PACK_H = 11.0, 8.5
CORNER_R = 4.0
POD_SHELL_R = 110.0
SADDLE = 1.5                                      # VHB / saddle antara pod dan shell
POD_ELEV_DEG = 20.0                               # posisi pod di belakang, derajat di atas rim
ARM_Y, ARM_W, ARM_T, ARM_BOT = 8.0, 8.0, 1.0, 3.0
BTN_X, BTN_Z, BTN_D = 12.5, 6.27, 3.5
USB = (10.0, 4.5, 6.08)                           # lebar, tinggi, z tengah
CABLE_X, CABLE_Z = -12.5, 4.98

MARKERS = [('top', 133.0), ('left', 80.0), ('right', 80.0)]   # (posisi, ukuran total incl. border putih)
MARKER_SIDE_ARC = 48.0                            # jarak tengah marker samping dari rim (sepanjang shell)
# ==========================================================

POD_SAG = POD_SHELL_R - math.sqrt(POD_SHELL_R ** 2 - (POD_W / 2) ** 2)


# ---------------------------------------------------------------- util
def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in (parent or bpy.context.scene.collection).children:
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def mat(name, color, rough=0.5, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = coat
    m.diffuse_color = (*color, 1)
    return m


def obj_from_bm(name, bm, c, material=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    if material:
        me.materials.append(material)
    return ob


def bake(ob):
    """Apply semua modifier (tanpa bpy.ops)."""
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = new
    for m in old.materials:
        if m and m.name not in [x.name for x in new.materials if x]:
            new.materials.append(m)
    bpy.data.meshes.remove(old)


def parent(ob, par, loc=(0, 0, 0)):
    ob.parent = par
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.location = Vector(loc)


def frame(origin, x, y, z):
    return Matrix(((x.x, y.x, z.x, origin.x),
                   (x.y, y.y, z.y, origin.y),
                   (x.z, y.z, z.z, origin.z),
                   (0, 0, 0, 1)))


def empty(name, c, m=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.01
    c.objects.link(e)
    if m is not None:
        e.matrix_world = m
    return e


# ------------------------------------------------------------- shapes (mm)
def rounded_prism(name, c, w, h, z0, z1, r, material=None, seg=8, cx=0.0, cy=0.0):
    bm = bmesh.new()
    pts = []
    for (ox, oy, a0) in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0),
                         (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + ox + r * math.cos(a), cy + oy + r * math.sin(a)))
    bot = [bm.verts.new((x * MM, y * MM, z0 * MM)) for x, y in pts]
    top = [bm.verts.new((x * MM, y * MM, z1 * MM)) for x, y in pts]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    return obj_from_bm(name, bm, c, material)


def box(name, c, cx, cy, cz, sx, sy, sz, material=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, cz + v.co.z * sz)) * MM
    return obj_from_bm(name, bm, c, material)


def cylinder(name, c, r, depth, m, material=None, seg=48):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r * MM, radius2=r * MM,
                          depth=depth * MM, matrix=m)
    return obj_from_bm(name, bm, c, material, smooth=True)


def cut(target, cutter):
    md = target.modifiers.new('cut', 'BOOLEAN')
    md.operation = 'DIFFERENCE'
    md.object = cutter
    md.solver = 'EXACT'
    bake(target)
    bpy.data.objects.remove(cutter)


def bevel(ob, width_mm, seg=3, angle=40):
    md = ob.modifiers.new('bevel', 'BEVEL')
    md.width = width_mm * MM
    md.segments = seg
    md.limit_method = 'ANGLE'
    md.angle_limit = math.radians(angle)
    md.harden_normals = False


# ------------------------------------------------------------ helmet math
def surf(phi_deg, alpha_deg):
    """Titik di permukaan luar shell (mm). phi: 0 = +X, 90 = belakang (+Y). alpha: elevasi."""
    p, a = math.radians(phi_deg), math.radians(alpha_deg)
    return Vector((SHELL_A * math.cos(a) * math.cos(p), SHELL_B * math.cos(a) * math.sin(p),
                   SHELL_C * math.sin(a)))


def normal_at(v):
    return Vector((v.x / SHELL_A ** 2, v.y / SHELL_B ** 2, v.z / SHELL_C ** 2)).normalized()


def brim_w(phi):
    s = math.sin(math.radians(phi))
    return BRIM_SIDE + (BRIM_FRONT - BRIM_SIDE) * max(0.0, -s) ** 2 + (BRIM_BACK - BRIM_SIDE) * max(0.0, s) ** 2


def elev_for_arc(phi, arc_mm):
    s, prev = 0.0, surf(phi, 0)
    for i in range(1, 901):
        a = i * 0.1
        cur = surf(phi, a)
        s += (cur - prev).length
        prev = cur
        if s >= arc_mm:
            return a
    return 90.0


# ------------------------------------------------------------------ build
def build():
    # reset scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.images,
                bpy.data.cameras, bpy.data.lights):
        for x in list(blk):
            blk.remove(x)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)

    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.length_unit = 'MILLIMETERS'

    C_HELM = coll('Helmet')
    C_SUSP = coll('Suspension')
    C_POD = coll('Pod')
    C_MARK = coll('Markers')
    C_CAM = coll('Studio')

    M = dict(
        shell=mat('Shell kuning', (0.95, 0.62, 0.02), 0.32, coat=0.4),
        pod=mat('Pod PETG abu', (0.045, 0.048, 0.055), 0.55),
        pack=mat('Pack PETG oranye', (0.95, 0.30, 0.03), 0.45),
        button=mat('Tombol merah', (0.75, 0.04, 0.03), 0.4),
        metal=mat('Metal USB', (0.75, 0.75, 0.78), 0.25, metal=1.0),
        band=mat('Suspension hitam', (0.015, 0.015, 0.017), 0.7),
        strap=mat('Strap webbing', (0.05, 0.05, 0.06), 0.85),
        clip=mat('Clip TPU', (0.02, 0.02, 0.025), 0.6),
        ir=mat('Jendela IR', (0.12, 0.0, 0.02), 0.05, coat=1.0),
        cable=mat('Kabel', (0.01, 0.01, 0.01), 0.45),
        text=mat('Teks emboss', (0.9, 0.9, 0.88), 0.5),
    )

    # ---------- shell
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-6], context='VERTS')
    for v in bm.verts:
        v.co = Vector((v.co.x * SHELL_A, v.co.y * SHELL_B, v.co.z * SHELL_C)) * MM
    shell = obj_from_bm('Shell', bm, C_HELM, M['shell'], smooth=True)
    sub = shell.modifiers.new('subsurf', 'SUBSURF')
    sub.levels = sub.render_levels = 1
    sol = shell.modifiers.new('solidify', 'SOLIDIFY')
    sol.thickness = SHELL_T * MM
    sol.offset = -1

    # ---------- brim
    N = 192
    bm = bmesh.new()
    inner, outer = [], []
    for k in range(N):
        phi = 360.0 * k / N
        p = math.radians(phi)
        ix, iy = (SHELL_A - 2) * math.cos(p), (SHELL_B - 2) * math.sin(p)
        n = Vector((math.cos(p) / SHELL_A, math.sin(p) / SHELL_B, 0)).normalized()
        w = brim_w(phi) + 2
        inner.append(bm.verts.new((ix * MM, iy * MM, 2 * MM)))
        outer.append(bm.verts.new(((ix + n.x * w) * MM, (iy + n.y * w) * MM, -w * BRIM_DROOP * MM)))
    for k in range(N):
        j = (k + 1) % N
        bm.faces.new((inner[k], outer[k], outer[j], inner[j]))
    brim = obj_from_bm('Brim', bm, C_HELM, M['shell'], smooth=True)
    sol = brim.modifiers.new('solidify', 'SOLIDIFY')
    sol.thickness = BRIM_T * MM
    sol.offset = -1
    bevel(brim, 1.0, 2, 60)

    # ---------- suspension
    N = 128
    bm = bmesh.new()
    lo, hi = [], []
    for k in range(N):
        p = 2 * math.pi * k / N
        x, y = BAND_A * math.cos(p), BAND_B * math.sin(p)
        lo.append(bm.verts.new((x * MM, y * MM, BAND_Z0 * MM)))
        hi.append(bm.verts.new((x * MM, y * MM, BAND_Z1 * MM)))
    for k in range(N):
        j = (k + 1) % N
        bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    band = obj_from_bm('Headband', bm, C_SUSP, M['band'], smooth=True)
    sol = band.modifiers.new('solidify', 'SOLIDIFY')
    sol.thickness = 2 * MM
    sol.offset = -1

    def band_pt(phi_deg, z, dr=0.0):
        p = math.radians(phi_deg)
        return Vector(((BAND_A + dr) * math.cos(p), (BAND_B + dr) * math.sin(p), z))

    for i, (a0, a1) in enumerate(((45, 225), (135, 315))):
        p0, p1 = band_pt(a0, BAND_Z1 - 2), band_pt(a1, BAND_Z1 - 2)
        cu = bpy.data.curves.new('Strap{}'.format(i + 1), 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = 2.0 * MM
        cu.bevel_resolution = 2
        sp = cu.splines.new('POLY')
        pts = []
        for t in [i / 32 for i in range(33)]:
            v = p0.lerp(p1, t)
            v.z = p0.z + (STRAP_TOP_Z - p0.z) * math.sin(math.pi * t)
            pts.append(v)
        sp.points.add(len(pts) - 1)
        for pt, v in zip(sp.points, pts):
            pt.co = (*(v * MM), 1)
        ob = bpy.data.objects.new(cu.name, cu)
        C_SUSP.objects.link(ob)
        cu.materials.append(M['strap'])

    # forehead / nape clip
    clip_y = -(BAND_B - 2) + 4.5 if CLIP_FRONT else (BAND_B - 2) - 4.5
    clip = rounded_prism('Clip (motor + VCNL4040)', C_SUSP, CLIP_SIZE[0], CLIP_SIZE[1],
                         -CLIP_SIZE[2] / 2, CLIP_SIZE[2] / 2, 3.0, M['clip'], cy=clip_y)
    bevel(clip, 1.0, 3)
    face_y = clip_y + (CLIP_SIZE[1] / 2 if CLIP_FRONT else -CLIP_SIZE[1] / 2)
    box('Jendela IR', C_SUSP, 6, face_y, 4, 6, 0.6, 4, M['ir'])
    box('Motor bump', C_SUSP, -8, face_y, -3, 11, 0.8, 11, M['clip'])

    # ---------- pod frame
    p = surf(90, POD_ELEV_DEG)
    n = normal_at(p)
    xl = Vector((-1, 0, 0))
    yl = n.cross(xl).normalized()
    xl = yl.cross(n).normalized()
    origin = (p + n * (SADDLE - POD_SAG)) * MM
    pod_root = empty('Pod (v0.2)', C_POD, frame(origin, xl, yl, n))

    # base
    base = rounded_prism('Pod Base', C_POD, POD_W, POD_H, 0, BASE_H, CORNER_R, M['pod'])
    parent(base, pod_root)
    cyl = cylinder('cut_shell', C_POD, POD_SHELL_R, POD_H + 20,
                   Matrix.Translation((0, 0, (POD_SAG - POD_SHELL_R) * MM)) @ Matrix.Rotation(math.pi / 2, 4, 'X'),
                   seg=192)
    parent(cyl, pod_root)
    cut(base, cyl)
    for s in (1, -1):   # pocket snap arm
        cb = box('cut_pocket', C_POD, s * (POD_W / 2 - ARM_T - 0.25 + 1.25), ARM_Y, 7.0, 2.5, ARM_W + 0.4, 11.0)
        parent(cb, pod_root)
        cut(base, cb)
    yb = -POD_H / 2
    for (cx, cz, sx, sz, d) in ((0, USB[2], USB[0], USB[1], 2.2), (CABLE_X, CABLE_Z, 4.0, 3.0, 2.5),
                               (BTN_X, BTN_Z, 4.5, 4.5, 1.0)):
        cb = box('cut_slot', C_POD, cx, yb, cz, sx, d * 2, sz)
        parent(cb, pod_root)
        cut(base, cb)
    bevel(base, 0.6, 2, 50)

    usb = box('USB-C', C_POD, 0, yb + 2.6, USB[2], 8.9, 1.0, 3.2, M['metal'])
    parent(usb, pod_root)
    usb_hole = box('USB-C dalam', C_POD, 0, yb + 2.1, USB[2], 7.0, 0.4, 1.4, M['band'])
    parent(usb_hole, pod_root)
    btn = cylinder('Tombol', C_POD, BTN_D / 2, 3.0,
                   Matrix.Translation((BTN_X * MM, (yb - 0.5) * MM, BTN_Z * MM)) @ Matrix.Rotation(math.pi / 2, 4, 'X'),
                   M['button'], seg=32)
    parent(btn, pod_root)

    # battery pack
    pack_root = empty('Battery Pack', C_POD)
    parent(pack_root, pod_root)
    pack = rounded_prism('Pack Shell', C_POD, POD_W, POD_H, BASE_H + 0.2, BASE_H + PACK_H, CORNER_R, M['pack'])
    parent(pack, pack_root)
    bevel(pack, 0.9, 3, 50)
    for s in (1, -1):
        arm = box('Snap arm', C_POD, s * (POD_W / 2 - 0.1 - ARM_T / 2), ARM_Y, (ARM_BOT + BASE_H + 0.5) / 2,
                  ARM_T, ARM_W, BASE_H + 0.5 - ARM_BOT, M['pack'])
        parent(arm, pack_root)
    cu = bpy.data.curves.new('Nomor helm', 'FONT')
    cu.body = '{:02d}'.format(HELMET_ID)
    cu.size = 12 * MM
    cu.extrude = 0.35 * MM
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    try:
        cu.font = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf', check_existing=True)
    except Exception:
        pass
    txt = bpy.data.objects.new('Nomor helm', cu)
    C_POD.objects.link(txt)
    cu.materials.append(M['text'])
    parent(txt, pack_root, (0, 4 * MM, (BASE_H + PACK_H + 0.3) * MM))

    # ---------- kabel 6-core: pod -> bawah brim -> headband -> clip
    pw = pod_root.matrix_world
    phi_c = 90 - math.degrees(math.asin(abs(CABLE_X) / SHELL_A))
    pts = [pw @ (Vector((CABLE_X, yb - 1.0, CABLE_Z)) * MM)]
    pts[0] = pts[0] / MM
    s0 = surf(phi_c, 4)
    pts.append(s0 + normal_at(s0) * 2.5)
    pr = math.radians(phi_c)
    rim = Vector((SHELL_A * math.cos(pr), SHELL_B * math.sin(pr), 0))
    rn = Vector((math.cos(pr) / SHELL_A, math.sin(pr) / SHELL_B, 0)).normalized()
    w = brim_w(phi_c)
    pts.append(rim + rn * (w + 3) + Vector((0, 0, -w * BRIM_DROOP - 4)))
    pts.append(rim + rn * (w * 0.4) + Vector((0, 0, -w * BRIM_DROOP - 7)))
    pts.append(rim - rn * 10 + Vector((0, 0, -6)))
    end_phi = -70 if CLIP_FRONT else 60
    for ph in range(int(phi_c) - 10, end_phi - 1, -12):
        pts.append(band_pt(ph, 0, 2.5))
    pts.append(Vector((CLIP_SIZE[0] / 2 + 2, clip_y, 0)))
    cu = bpy.data.curves.new('Kabel 6-core', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 1.5 * MM
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, v in zip(sp.bezier_points, pts):
        bp.co = v * MM
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    ob = bpy.data.objects.new(cu.name, cu)
    C_SUSP.objects.link(ob)
    cu.materials.append(M['cable'])

    # ---------- ArUco
    bake(shell)
    img = aruco_image(HELMET_ID)
    mm_ = bpy.data.materials.new('ArUco {:02d}'.format(HELMET_ID))
    mm_.use_nodes = True
    nt = mm_.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.interpolation = 'Closest'
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.75
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    for where, size in MARKERS:
        if where == 'top':
            o, z, y = Vector((0, 0, SHELL_C)), Vector((0, 0, 1)), Vector((0, -1, 0))
        else:
            phi = 180 if where == 'left' else 0
            a = elev_for_arc(phi, MARKER_SIDE_ARC)
            o = surf(phi, a)
            z = normal_at(o)
            y = (surf(phi, a + 0.5) - o).normalized()
        x = y.cross(z).normalized()
        y = z.cross(x).normalized()
        decal(where, size, o, x, y, z, shell, mm_, C_MARK)

    return dict(pod_root=pod_root, pack_root=pack_root, shell=shell, C_CAM=C_CAM)


def aruco_image(mid):
    bits = ARUCO_BITS[mid]
    os.makedirs(os.path.join(HERE, 'textures'), exist_ok=True)
    img = bpy.data.images.new('aruco_{:02d}'.format(mid), 8, 8, alpha=False)
    px = []
    for yy in range(8):            # Blender: baris bawah dulu
        r = 7 - yy
        for c in range(8):
            if r in (0, 7) or c in (0, 7):
                v = 1.0
            elif r in (1, 6) or c in (1, 6):
                v = 0.0
            else:
                v = 1.0 if bits[(r - 2) * 4 + (c - 2)] == '1' else 0.0
            px += [v, v, v, 1.0]
    img.pixels = px
    img.filepath_raw = os.path.join(HERE, 'textures', 'aruco_{:02d}.png'.format(mid))
    img.file_format = 'PNG'
    img.save()
    img.pack()
    return img


def decal(name, size, o, x, y, z, target, material, c):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    bmesh.ops.create_grid(bm, x_segments=24, y_segments=24, size=1.0, calc_uvs=True)
    xs = [v.co.x for v in bm.verts]
    half = (max(xs) - min(xs)) / 2
    for v in bm.verts:
        v.co = v.co / half * (size / 2) * MM
    ob = obj_from_bm('ArUco {} ({:.0f} mm)'.format(name, size), bm, c, material, smooth=True)
    ob.matrix_world = frame((o + z * 15) * MM, x, y, z)
    sw = ob.modifiers.new('wrap', 'SHRINKWRAP')
    sw.target = target
    sw.wrap_method = 'PROJECT'          # proyeksi lurus ke -Z lokal, pola gak melar ke samping
    sw.use_project_z = True
    sw.use_negative_direction = True
    sw.use_positive_direction = False
    sw.wrap_mode = 'ABOVE_SURFACE'
    sw.offset = 0.4 * MM
    return ob


# ------------------------------------------------------------------ studio
def studio(C):
    w = bpy.data.worlds.get('Studio') or bpy.data.worlds.new('Studio')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.86, 0.88, 0.91, 1)
    bg.inputs['Strength'].default_value = 0.35

    target = empty('Target', C)
    for name, loc, power, size in (('Key', (0.55, 0.55, 0.75), 40, 0.8),
                                   ('Fill', (-0.7, 0.2, 0.35), 14, 1.0),
                                   ('Rim', (0.1, -0.8, 0.45), 22, 0.6),
                                   ('Bawah', (0.0, 0.0, -0.6), 6, 1.0)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = power
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        C.objects.link(lo)
        lo.location = loc
        tc = lo.constraints.new('TRACK_TO')
        tc.target = target

    cd = bpy.data.cameras.new('Camera')
    cd.lens = 60
    cd.clip_start = 0.005
    cam = bpy.data.objects.new('Camera', cd)
    C.objects.link(cam)
    tc = cam.constraints.new('TRACK_TO')
    tc.target = target
    bpy.context.scene.camera = cam
    return cam, target


def shoot(cam, target, loc, look, name, lens=60):
    cam.location = Vector(loc)
    target.location = Vector(look)
    cam.data.lens = lens
    sc = bpy.context.scene
    os.makedirs(os.path.join(HERE, 'renders'), exist_ok=True)
    sc.render.filepath = os.path.join(HERE, 'renders', name + '.png')
    bpy.ops.render.render(write_still=True)
    print('render ->', sc.render.filepath)


def render_all(parts, cam, target):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1200
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass

    pr = parts['pod_root'].matrix_world
    pod_c = pr @ Vector((0, 0, 0.010))
    pn = pr.to_3x3() @ Vector((0, 0, 1))
    py = pr.to_3x3() @ Vector((0, 1, 0))
    px = pr.to_3x3() @ Vector((1, 0, 0))

    shoot(cam, target, (0.50, 0.62, 0.36), (0, 0.01, 0.045), '1_helm_belakang_3q', 55)
    shoot(cam, target, (0.78, -0.05, 0.10), (0, 0, 0.05), '2_helm_samping', 55)
    shoot(cam, target, (-0.38, -0.62, 0.30), (0, 0, 0.04), '3_helm_depan_3q', 55)
    shoot(cam, target, tuple(pod_c + pn * 0.17 - py * 0.09 + px * 0.06), tuple(pod_c), '4_pod_closeup', 70)
    parts['pack_root'].location.z = 0.022
    shoot(cam, target, tuple(pod_c + pn * 0.16 + px * 0.13 + py * 0.02), tuple(pod_c + pn * 0.01), '5_pod_lepas_pack', 70)
    parts['pack_root'].location.z = 0.0
    shoot(cam, target, (0.06, 0.10, -0.55), (0, 0, 0.03), '6_dalam_suspension', 45)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parts = build()
    cam, target = studio(parts['C_CAM'])
    shoot_loc = (0.50, 0.62, 0.36)
    cam.location = Vector(shoot_loc)
    target.location = Vector((0, 0.01, 0.045))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'HelpMet_helmet.blend'))
    print('saved ->', os.path.join(HERE, 'HelpMet_helmet.blend'))
    if '--render' in argv:
        render_all(parts, cam, target)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'HelpMet_helmet.blend'))


if __name__ == '__main__':
    main()
