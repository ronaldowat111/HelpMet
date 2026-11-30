"""HelpMetPod: generator draft pod helm HelpMet (v0.2).

Jalankan dari Fusion: Utilities > Add-Ins > Scripts and Add-Ins > Scripts > Run.
Tiap run bikin dokumen baru. Ubah parameter di bawah, lalu run ulang.
Skematik: Ideation/Electrical Schematic.svg + Ideation/Electrical Design.md

Sumbu (mm):
  X = lebar (kiri-kanan helm), Y = tinggi (atas-bawah helm), Z = keluar dari shell helm.
  Z = 0 adalah sisi pod yang nempel ke shell (dibuat cekung ngikutin helm).
  -Y = dinding bawah (ngadep tengkuk / bibir helm).

Hasil:
  Pod Base      : housing elektronik. Dinding bawah: slot kabel (kiri), USB-C (tengah),
                  tombol (kanan), semua ngadep bawah biar air hujan gak langsung masuk.
                  Di dalam: rib penahan tombol, pedestal board pogo 3P.
                  Dinding kiri/kanan: pocket + jendela buat snap arm pack.
  Battery Pack  : Pack Shell (cangkang + 2 snap arm) + Pack Floor (tutup bawah + rim lidah
                  yang masuk ke base, jendela kontak pogo). Pack Floor di-lem setelah LiPo masuk.
                  Arm dipasang asimetris (ARM_Y), jadi pack cuma bisa masuk satu arah dan
                  polaritas pogo aman. Lepas pack: congkel ujung kedua arm ke luar (ada celah
                  di bawah ujung arm), lalu angkat pack.
  Ref Parts     : balok kasar ESP32-C3, IMU, LiPo, pogo, tombol, perfboard driver buat
                  ngecek muat/tabrakan. Bukan buat diprint.

Print: PETG (jangan PLA, snap arm bisa patah). Pack Shell dicetak dengan atap di bawah.
Ukuran part yang wajib dicek dulu: BATT, IMU, POGO_LEN, SW (tinggi total tactile 7 mm).
"""

import adsk.core
import adsk.fusion
import math
import traceback

MM = 0.1  # Fusion API pakai cm

# ===================== PARAMETER (mm) =====================
WALL = 2.0          # tebal dinding & lantai base
CORNER_R = 4.0      # radius sudut luar pod
SHELL_R = 110.0     # radius lengkung shell helm bagian belakang (kiri-kanan)
CLEAR = 0.15        # clearance fit per sisi

INNER_W = 32.0      # rongga dalam X (muat LiPo 30 mm)
INNER_H = 42.0      # rongga dalam Y (muat LiPo 35 mm + PCB proteksi)
BASE_H = 11.0       # tinggi total base (Z)
TONGUE_H = 2.0      # lidah pack yang masuk ke base
TONGUE_RIM = 1.6    # lidah dibikin rim (bingkai), tengahnya kosong buat pogo & komponen

PACK_WALL = 1.6     # dinding & atap pack
PACK_FLOOR = 1.2    # tebal tutup bawah pack
PACK_H = 8.5        # tinggi cangkang pack (Z)

# Snap arm (nempel di Pack Shell, nyangkut ke jendela di Pod Base)
ARM_T = 1.0         # tebal arm (X)
ARM_W = 8.0         # lebar arm (Y)
ARM_Y = 8.0         # posisi tengah arm di Y. Bukan 0 = key, pack gak bisa diputer 180 derajat
ARM_BOT = 3.0       # ujung bawah arm (Z)
ARM_INSET = 0.1     # muka luar arm masuk segini dari muka luar base
HOOK = 0.8          # kait ke arah dalam
HOOK_H = 1.4        # tinggi kait (Z)
HOOK_CHAMFER = 0.6  # bevel bawah kait biar pack bisa ditekan masuk
POCKET_CLR = 0.15   # clearance arm ke dasar pocket (X)
POCKET_BOT = 1.5    # dasar pocket (Z); celah di bawah ujung arm buat kuku / obeng kecil

# Pogo 3P (1=GND 2=VBAT 3=spare), dipasang di board kecil di atas pedestal
POGO_N = 3
POGO_PITCH = 2.54
POGO_LEN = 5.0              # tinggi ujung pin dari muka board, belum ketekan - VERIFY
POGO_PRELOAD = 0.6          # pin ketekan segini pas pack kepasang
POGO_BOARD = (10.0, 3.0, 1.6)

# Tombol: tactile 6x6, tinggi total 7 mm (body 3.5 + plunger 3.5), plunger nembus dinding bawah
SW = (6.0, 3.5, 6.0)        # (X, Y = kedalaman body, Z)
SW_RIB = 1.5                # tebal rib penahan di belakang tombol

# Reference parts (X, Y, Z)
BATT = (30.0, 38.0, 5.0)    # LiPo 503035 500 mAh + PCB proteksi - VERIFY
ESP = (18.0, 22.5, 4.2)     # ESP32-C3 Super Mini, termasuk USB-C
IMU = (21.0, 15.6, 3.0)     # GY-521 (MPU6050) - VERIFY
DRIVER = (6.0, 16.0, 3.0)   # perfboard: Q1, D1, D2, R1-R5, C1-C3

CONTACT_WIN = (10.0, 3.0)   # jendela kontak pogo di Pack Floor
BTN_HOLE = 4.5              # lubang plunger tombol (kotak)
USB_SLOT = (10.0, 4.5)      # slot USB-C buat flashing
CABLE_SLOT = (4.0, 3.0)     # kabel 6-core ke headband
# ==========================================================

OUT_W = INNER_W + 2 * WALL
OUT_H = INNER_H + 2 * WALL
SAG = SHELL_R - math.sqrt(SHELL_R ** 2 - (OUT_W / 2) ** 2)

# Geometri snap arm (|x|)
ARM_OUT = OUT_W / 2 - ARM_INSET           # muka luar arm
ARM_IN = ARM_OUT - ARM_T                  # muka dalam arm
HOOK_IN = ARM_IN - HOOK                   # muka dalam kait
POCKET_IN = ARM_IN - POCKET_CLR           # dasar pocket di base

NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation


def val(mm):
    return adsk.core.ValueInput.createByReal(mm * MM)


def concave_z(x):
    """Z permukaan belakang (yang nempel shell) di posisi x."""
    return SAG - (SHELL_R - math.sqrt(SHELL_R ** 2 - x ** 2))


def floor_top(x):
    return concave_z(x) + WALL


def xspan(side, a, b):
    """Rentang |x| [a, b] di sisi side (+1 / -1) -> (cx, lebar)."""
    return side * (a + b) / 2, b - a


def pt(sk, x, y, z):
    """Titik model (mm) -> koordinat sketch, biar gak pusing orientasi plane."""
    return sk.modelToSketchSpace(adsk.core.Point3D.create(x * MM, y * MM, z * MM))


def new_comp(root, name):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    return occ.component


def xy_plane(comp, z):
    if abs(z) < 1e-9:
        return comp.xYConstructionPlane
    inp = comp.constructionPlanes.createInput()
    inp.setByOffset(comp.xYConstructionPlane, val(z))
    pl = comp.constructionPlanes.add(inp)
    pl.isLightBulbOn = False
    return pl


def rect_sketch(comp, cx, cy, w, h, z):
    sk = comp.sketches.add(xy_plane(comp, z))
    sk.sketchCurves.sketchLines.addCenterPointRectangle(
        pt(sk, cx, cy, z), pt(sk, cx + w / 2, cy + h / 2, z))
    return sk


def extrude_up(comp, sk, height, op, bodies=None):
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(sk.profiles.item(0), op)
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(val(height)),
                         adsk.fusion.ExtentDirections.PositiveExtentDirection)
    if bodies:
        inp.participantBodies = bodies
    feat = ext.add(inp)
    sk.isVisible = False
    return feat


def fillet_vertical(comp, body, r):
    edges = adsk.core.ObjectCollection.create()
    for e in body.edges:
        if e.geometry.curveType != adsk.core.Curve3DTypes.Line3DCurveType:
            continue
        a, b = e.startVertex.geometry, e.endVertex.geometry
        if abs(a.x - b.x) < 1e-6 and abs(a.y - b.y) < 1e-6:
            edges.add(e)
    fl = comp.features.filletFeatures
    inp = fl.createInput()
    try:
        inp.edgeSetInputs.addConstantRadiusEdgeSet(edges, val(r), False)
    except AttributeError:  # API lama
        inp.addConstantRadiusEdgeSet(edges, val(r), False)
    fl.add(inp)


def chamfer_where(comp, body, pred, d):
    """Chamfer semua edge lurus yang kedua ujungnya memenuhi pred(x, y, z) dalam mm."""
    edges = adsk.core.ObjectCollection.create()
    for e in body.edges:
        if e.geometry.curveType != adsk.core.Curve3DTypes.Line3DCurveType:
            continue
        a, b = e.startVertex.geometry, e.endVertex.geometry
        if pred(a.x / MM, a.y / MM, a.z / MM) and pred(b.x / MM, b.y / MM, b.z / MM):
            edges.add(e)
    if edges.count == 0:
        raise RuntimeError('Edge buat chamfer gak ketemu di {}'.format(body.name))
    cf = comp.features.chamferFeatures
    try:
        inp = cf.createInput2()
        inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, val(d), False)
    except AttributeError:  # API lama
        inp = cf.createInput(edges, False)
        inp.setToEqualDistance(val(d))
    cf.add(inp)


def box(comp, name, cx, cy, w, h, z0, height, r=0.0):
    feat = extrude_up(comp, rect_sketch(comp, cx, cy, w, h, z0), height, NEW)
    body = feat.bodies.item(0)
    body.name = name
    if r > 0:
        fillet_vertical(comp, body, r)
    return comp.bRepBodies.itemByName(name)


def cut_box(comp, body, cx, cy, w, h, z0, height):
    extrude_up(comp, rect_sketch(comp, cx, cy, w, h, z0), height, CUT, [body])


def face_at_z(body, z):
    for f in body.faces:
        bb = f.boundingBox
        if abs(bb.minPoint.z - z * MM) < 1e-4 and abs(bb.maxPoint.z - z * MM) < 1e-4:
            return f
    raise RuntimeError('Face di z={} mm gak ketemu di {}'.format(z, body.name))


def shell_open(comp, body, open_face, t):
    faces = adsk.core.ObjectCollection.create()
    faces.add(open_face)
    sf = comp.features.shellFeatures
    inp = sf.createInput(faces, False)
    inp.insideThickness = val(t)
    sf.add(inp)


def join(comp, target, tool):
    tools = adsk.core.ObjectCollection.create()
    tools.add(tool)
    cf = comp.features.combineFeatures
    inp = cf.createInput(target, tools)
    inp.operation = JOIN
    cf.add(inp)


def layout():
    """Posisi komponen di rongga base. ESP di bawah (USB ngadep -Y), IMU di atas."""
    L = {}
    L['floor_z'] = SAG + WALL
    L['esp_cy'] = -INNER_H / 2 + 0.3 + ESP[1] / 2
    L['imu_cx'] = -INNER_W / 2 + 0.5 + IMU[0] / 2
    L['imu_cy'] = INNER_H / 2 - 0.5 - IMU[1] / 2
    L['gap_y'] = ((L['esp_cy'] + ESP[1] / 2) + (L['imu_cy'] - IMU[1] / 2)) / 2
    L['btn_x'] = INNER_W / 2 - 0.5 - SW[0] / 2
    L['btn_zc'] = floor_top(L['btn_x'] - SW[0] / 2) + SW[2] / 2 + 0.2
    L['rib_cy'] = -INNER_H / 2 + SW[1] + 0.1 + SW_RIB / 2
    L['drv_cx'] = INNER_W / 2 - 0.5 - DRIVER[0] / 2
    L['drv_cy'] = L['rib_cy'] + SW_RIB / 2 + 0.5 + DRIVER[1] / 2
    L['ped_top'] = BASE_H + POGO_PRELOAD - POGO_LEN - POGO_BOARD[2]
    return L


def build_base(root, L):
    comp = new_comp(root, 'Pod Base')
    body = box(comp, 'Base', 0, 0, OUT_W, OUT_H, 0, BASE_H, CORNER_R)

    # Belakang cekung ngikutin shell helm (silinder, sumbu Y)
    sk = comp.sketches.add(comp.xZConstructionPlane)
    sk.sketchCurves.sketchCircles.addByCenterRadius(pt(sk, 0, 0, SAG - SHELL_R), SHELL_R * MM)
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(sk.profiles.item(0), CUT)
    inp.setSymmetricExtent(val(OUT_H + 20), True)
    inp.participantBodies = [body]
    ext.add(inp)
    sk.isVisible = False

    # Hollow, buka bagian atas (tempat pack nancep)
    body = comp.bRepBodies.itemByName('Base')
    shell_open(comp, body, face_at_z(body, BASE_H), WALL)
    body = comp.bRepBodies.itemByName('Base')

    floor_z = L['floor_z']
    bottom_wall_y = -OUT_H / 2 + WALL / 2
    btn_x, btn_zc = L['btn_x'], L['btn_zc']

    # Dinding bawah: tombol (kanan), USB-C (tengah), kabel (kiri)
    cut_box(comp, body, btn_x, bottom_wall_y, BTN_HOLE, WALL + 2,
            btn_zc - BTN_HOLE / 2, BTN_HOLE)
    usb_zc = floor_z + 1.0 + 1.6
    cut_box(comp, body, 0, bottom_wall_y, USB_SLOT[0], WALL + 2,
            usb_zc - USB_SLOT[1] / 2, USB_SLOT[1])
    cut_box(comp, body, -btn_x, bottom_wall_y, CABLE_SLOT[0], WALL + 2,
            floor_z, CABLE_SLOT[1])

    # Rib penahan di belakang tombol (biar tombol gak kedorong masuk)
    rib_z0 = concave_z(btn_x - SW[0] / 2) + 0.3
    rib = box(comp, 'Rib', btn_x, L['rib_cy'], SW[0], SW_RIB,
              rib_z0, btn_zc + SW[2] / 2 - 0.5 - rib_z0)
    join(comp, comp.bRepBodies.itemByName('Base'), rib)

    # Pedestal buat board pogo (di celah antara ESP dan IMU)
    if L['ped_top'] > floor_z + 0.2:
        z0 = floor_z - 1.0
        ped = box(comp, 'Pedestal', 0, L['gap_y'], POGO_BOARD[0], POGO_BOARD[1],
                  z0, L['ped_top'] - z0)
        join(comp, comp.bRepBodies.itemByName('Base'), ped)

    # Pocket + jendela kait buat snap arm, kiri & kanan
    body = comp.bRepBodies.itemByName('Base')
    for side in (1, -1):
        cx, w = xspan(side, POCKET_IN, OUT_W / 2 + 1.0)
        cut_box(comp, body, cx, ARM_Y, w, ARM_W + 0.4,
                POCKET_BOT, BASE_H + 1.0 - POCKET_BOT)
        cx, w = xspan(side, INNER_W / 2 - 0.5, POCKET_IN + 0.5)
        cut_box(comp, body, cx, ARM_Y, w, ARM_W + 0.4,
                ARM_BOT - 0.2, HOOK_H + 0.4)


def build_pack(root, L):
    comp = new_comp(root, 'Battery Pack')
    z0 = BASE_H

    shell_body = box(comp, 'Pack Shell', 0, 0, OUT_W, OUT_H, z0, PACK_H, CORNER_R)
    shell_open(comp, shell_body, face_at_z(shell_body, z0), PACK_WALL)

    # Snap arm + kait, kiri & kanan
    for side in (1, -1):
        cx, w = xspan(side, ARM_IN, ARM_OUT)
        arm = box(comp, 'Arm', cx, ARM_Y, w, ARM_W, ARM_BOT, z0 + 0.5 - ARM_BOT)
        join(comp, comp.bRepBodies.itemByName('Pack Shell'), arm)
        cx, w = xspan(side, HOOK_IN, ARM_IN + 0.05)
        hook = box(comp, 'Hook', cx, ARM_Y, w, ARM_W, ARM_BOT, HOOK_H)
        join(comp, comp.bRepBodies.itemByName('Pack Shell'), hook)

    def hook_bottom_inner(x, y, z):
        return abs(abs(x) - HOOK_IN) < 1e-3 and abs(z - ARM_BOT) < 1e-3
    chamfer_where(comp, comp.bRepBodies.itemByName('Pack Shell'),
                  hook_bottom_inner, HOOK_CHAMFER)

    # Pack Floor: plate + rim lidah
    plate_r = CORNER_R - PACK_WALL - CLEAR
    box(comp, 'Pack Floor', 0, 0,
        OUT_W - 2 * (PACK_WALL + CLEAR), OUT_H - 2 * (PACK_WALL + CLEAR),
        z0, PACK_FLOOR, plate_r)

    tw, th = INNER_W - 2 * CLEAR, INNER_H - 2 * CLEAR
    tongue = box(comp, 'Tongue', 0, 0, tw, th, z0 - TONGUE_H, TONGUE_H,
                 CORNER_R - WALL - CLEAR)
    cut_box(comp, tongue, 0, 0, tw - 2 * TONGUE_RIM, th - 2 * TONGUE_RIM,
            z0 - TONGUE_H - 0.5, TONGUE_H + 0.5)
    join(comp, comp.bRepBodies.itemByName('Pack Floor'),
         comp.bRepBodies.itemByName('Tongue'))

    floor_body = comp.bRepBodies.itemByName('Pack Floor')
    # Coakan rim di atas tombol kalau tombolnya lebih tinggi dari bawah lidah
    if L['btn_zc'] + SW[2] / 2 > BASE_H - TONGUE_H - 0.2:
        y0 = -INNER_H / 2 - 0.5
        y1 = -INNER_H / 2 + CLEAR + TONGUE_RIM + 0.5
        cut_box(comp, floor_body, L['btn_x'], (y0 + y1) / 2, SW[0] + 1.0, y1 - y0,
                z0 - TONGUE_H - 0.5, TONGUE_H + 0.5)

    # Jendela kontak pogo
    cut_box(comp, floor_body, 0, L['gap_y'], CONTACT_WIN[0], CONTACT_WIN[1],
            z0 - TONGUE_H - 0.5, TONGUE_H + PACK_FLOOR + 1.0)


def build_refs(root, L):
    ref = new_comp(root, 'Ref Parts')
    fz = L['floor_z']
    box(ref, 'REF ESP32-C3', 0, L['esp_cy'], ESP[0], ESP[1], fz, ESP[2])
    box(ref, 'REF IMU', L['imu_cx'], L['imu_cy'], IMU[0], IMU[1], fz, IMU[2])
    box(ref, 'REF LiPo', 0, 0, BATT[0], BATT[1], BASE_H + PACK_FLOOR + 0.1, BATT[2])
    box(ref, 'REF Tactile', L['btn_x'], -INNER_H / 2 + SW[1] / 2, SW[0], SW[1],
        L['btn_zc'] - SW[2] / 2, SW[2])
    box(ref, 'REF Driver', L['drv_cx'], L['drv_cy'], DRIVER[0], DRIVER[1],
        floor_top(L['drv_cx'] - DRIVER[0] / 2), DRIVER[2])
    box(ref, 'REF Pogo Board', 0, L['gap_y'], POGO_BOARD[0], POGO_BOARD[1],
        L['ped_top'], POGO_BOARD[2])
    box(ref, 'REF Pogo Pins', 0, L['gap_y'], (POGO_N - 1) * POGO_PITCH + 1.5, 1.5,
        L['ped_top'] + POGO_BOARD[2], POGO_LEN)


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent

        L = layout()
        build_base(root, L)
        build_pack(root, L)
        build_refs(root, L)

        app.activeViewport.fit()
        catch = POCKET_IN - HOOK_IN
        strain = 3 * ARM_T * catch / (2 * (BASE_H - ARM_BOT) ** 2) * 100
        ui.messageBox(
            'HelpMet pod v0.2 jadi.\n\n'
            'Ukuran luar: {:.1f} x {:.1f} x {:.1f} mm (W x H x tebal)\n'
            'Lengkung belakang: R{:.0f} mm, sag {:.2f} mm\n'
            'Snap arm: kait nyangkut {:.2f} mm, regangan pas masuk ~{:.1f}% (PETG aman < 2%)\n'
            'Pogo: pedestal top z = {:.2f} mm, preload {:.1f} mm'.format(
                OUT_W, OUT_H, BASE_H + PACK_H, SHELL_R, SAG,
                catch, strain, L['ped_top'], POGO_PRELOAD))
    except Exception:
        if ui:
            ui.messageBox('Gagal:\n{}'.format(traceback.format_exc()))
