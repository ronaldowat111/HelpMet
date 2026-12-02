"""Generate HelpMet.sch (format EAGLE 9, bisa dibuka Fusion Electronics).

    python make_schematic.py

Rev 0.2 (1 Des 2026): D1 B5819W -> LM66100 ideal diode (Audit 01 C5), tombol gak ada soft-off
(tahan 3 s = SOS), I2C 100 kHz. Ideation/Electrical Schematic.svg masih rev 0.1. Semua komponen ada di
library "helpmet" yang ke-embed di file, tanpa package (schematic-only). Kalau nanti mau
bikin PCB, tinggal ganti device ke library Fusion yang punya footprint.

Koordinat dalam mm, semua pin di grid 2.54 mm (0.1 in).
"""

import os
import xml.etree.ElementTree as ET
from collections import defaultdict

G = 2.54
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'HelpMet.sch')

ROT = {'R0': 0, 'R90': 90, 'R180': 180, 'R270': 270}


def rot(v, r):
    x, y = v
    r %= 360
    if r == 0:
        return (x, y)
    if r == 90:
        return (-y, x)
    if r == 180:
        return (-x, -y)
    return (y, -x)


def rnd(v):
    return (round(v[0], 3), round(v[1], 3))


def f(v):
    s = '{:.4f}'.format(v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


# ======================= SYMBOLS =======================
class Sym:
    def __init__(self, name):
        self.name = name
        self.wires = []      # (x1,y1,x2,y2,width)
        self.circles = []    # (x,y,r,width)
        self.polys = []      # [(x,y),...]
        self.texts = []      # (x,y,text,size,layer,align)
        self.pins = []       # (name,x,y,rot,length,visible,direction)

    def w(self, x1, y1, x2, y2, width=0.254):
        self.wires.append((x1, y1, x2, y2, width))

    def box(self, x1, y1, x2, y2, width=0.254):
        self.w(x1, y1, x2, y1, width)
        self.w(x2, y1, x2, y2, width)
        self.w(x2, y2, x1, y2, width)
        self.w(x1, y2, x1, y1, width)

    def t(self, x, y, s, size=1.778, layer=94, align=None):
        self.texts.append((x, y, s, size, layer, align))

    def pin(self, name, x, y, r='R0', length='short', visible='off', direction='pas'):
        self.pins.append((name, x, y, r, length, visible, direction))

    def names(self, nx, ny, vx, vy, align=None):
        self.t(nx, ny, '>NAME', 1.778, 95, align)
        self.t(vx, vy, '>VALUE', 1.778, 96, align)


SYMS = {}


def sym(s):
    SYMS[s.name] = s
    return s


s = sym(Sym('R'))
s.box(-2.54, -0.889, 2.54, 0.889)
s.pin('1', -5.08, 0, 'R0')
s.pin('2', 5.08, 0, 'R180')
s.names(-3.81, 1.524, -3.81, -3.302)

s = sym(Sym('C'))
s.w(-2.54, 0, -0.762, 0, 0.1524)
s.w(0.762, 0, 2.54, 0, 0.1524)
s.w(-0.762, 1.778, -0.762, -1.778, 0.4064)
s.w(0.762, 1.778, 0.762, -1.778, 0.4064)
s.pin('1', -5.08, 0, 'R0')
s.pin('2', 5.08, 0, 'R180')
s.names(-2.54, 2.54, -2.54, -4.318)

s = sym(Sym('CPOL'))
s.w(-2.54, 0, -0.762, 0, 0.1524)
s.w(0.762, 0, 2.54, 0, 0.1524)
s.w(-0.762, 1.778, -0.762, -1.778, 0.4064)
s.w(0.762, 1.778, 0.762, -1.778, 0.8128)
s.t(1.27, 1.27, '+', 1.778, 94)
s.pin('-', -5.08, 0, 'R0')
s.pin('+', 5.08, 0, 'R180')
s.names(-2.54, 2.54, -2.54, -4.318)

for nm, schottky in (('D', False), ('D_SCHOTTKY', True)):
    s = sym(Sym(nm))
    s.w(-2.54, 0, -1.27, 0, 0.1524)
    s.w(1.27, 0, 2.54, 0, 0.1524)
    s.polys.append([(-1.27, 1.27), (-1.27, -1.27), (1.27, 0)])
    s.w(1.27, 1.27, 1.27, -1.27, 0.254)
    if schottky:
        s.w(1.27, 1.27, 1.905, 1.27, 0.254)
        s.w(1.905, 1.27, 1.905, 0.635, 0.254)
        s.w(1.27, -1.27, 0.635, -1.27, 0.254)
        s.w(0.635, -1.27, 0.635, -0.635, 0.254)
    s.pin('A', -5.08, 0, 'R0')
    s.pin('C', 5.08, 0, 'R180')
    s.names(-2.54, 2.032, -2.54, -3.81)

s = sym(Sym('NMOS'))
s.w(-2.54, 0, -1.524, 0, 0.1524)
s.w(-1.524, 2.54, -1.524, -2.54, 0.254)
for y1, y2 in ((2.794, 1.778), (0.508, -0.508), (-1.778, -2.794)):
    s.w(-0.762, y1, -0.762, y2, 0.254)
s.w(-0.762, 2.286, 2.54, 2.286, 0.1524)
s.w(2.54, 2.286, 2.54, 5.08, 0.1524)
s.w(-0.762, -2.286, 2.54, -2.286, 0.1524)
s.w(2.54, -2.286, 2.54, -5.08, 0.1524)
s.w(-0.762, 0, 2.54, 0, 0.1524)
s.w(2.54, 0, 2.54, -2.286, 0.1524)
s.polys.append([(-0.508, 0), (0.762, 0.635), (0.762, -0.635)])
s.pin('G', -5.08, 0, 'R0')
s.pin('D', 2.54, 7.62, 'R270')
s.pin('S', 2.54, -7.62, 'R90')
s.names(5.08, 1.27, 5.08, -1.27)

s = sym(Sym('MOTOR'))
s.circles.append((0, 0, 2.54, 0.254))
s.t(-0.889, -0.889, 'M', 1.778, 94)
s.t(0.762, 3.048, '+', 1.778, 94)
s.pin('+', 0, 5.08, 'R270')
s.pin('-', 0, -5.08, 'R90')
s.names(3.81, 0.508, 3.81, -1.778)

s = sym(Sym('SWITCH'))
s.w(-2.54, 0, 2.032, 1.524, 0.254)
s.circles.append((-2.54, 0, 0.3, 0.254))
s.circles.append((2.54, 0, 0.3, 0.254))
s.pin('1', -5.08, 0, 'R0')
s.pin('2', 5.08, 0, 'R180')
s.names(-2.54, 2.54, -2.54, -3.302)

s = sym(Sym('CELL'))
s.w(0, 2.54, 0, 0.762, 0.1524)
s.w(-2.032, 0.762, 2.032, 0.762, 0.254)
s.w(-1.016, -0.762, 1.016, -0.762, 0.6096)
s.w(0, -0.762, 0, -2.54, 0.1524)
s.t(-2.794, 1.27, '+', 1.778, 94)
s.pin('+', 0, 5.08, 'R270')
s.pin('-', 0, -5.08, 'R90')
s.names(3.048, 0.508, 3.048, -1.778)

s = sym(Sym('GND'))
s.w(0, 0, 0, -1.27, 0.1524)
s.w(-1.905, -1.27, 1.905, -1.27, 0.254)
s.w(-1.143, -1.905, 1.143, -1.905, 0.254)
s.w(-0.381, -2.54, 0.381, -2.54, 0.254)
s.pin('GND', 0, 0, 'R0', 'point', 'off', 'sup')

for rail in ('VBAT', '3V3'):
    s = sym(Sym('SUP_' + rail))
    s.w(0, 0, 0, 1.27, 0.1524)
    s.w(-1.905, 1.27, 1.905, 1.27, 0.254)
    s.t(0, 1.905, rail, 1.778, 96, 'bottom-center')
    s.pin(rail, 0, 0, 'R0', 'point', 'off', 'sup')


def module_sym(name, left, right, half_w, spacing=5.08):
    s = Sym(name)
    n = max(len(left), len(right))
    top = (n - 1) / 2 * spacing
    for i, p in enumerate(left):
        if p:
            s.pin(p, -half_w - G, top - i * spacing, 'R0', 'short', 'pin', 'pas')
    for i, p in enumerate(right):
        if p:
            s.pin(p, half_w + G, top - i * spacing, 'R180', 'short', 'pin', 'pas')
    y1, y2 = top + G, -top - G
    s.box(-half_w, y2, half_w, y1, 0.4064)
    s.names(-half_w, y1 + 0.762, -half_w, y2 - 2.54)
    return sym(s)


def conn_sym(name, pins, side, spacing):
    s = Sym(name)
    top = (len(pins) - 1) / 2 * spacing
    for i, p in enumerate(pins):
        if side == 'L':
            s.pin(p, -5.08, top - i * spacing, 'R0', 'short', 'pin', 'pas')
        else:
            s.pin(p, 5.08, top - i * spacing, 'R180', 'short', 'pin', 'pas')
    s.box(-2.54, -top - G, 2.54, top + G, 0.4064)
    s.names(-2.54, top + G + 0.762, -2.54, -top - G - 2.54)
    return sym(s)


module_sym('ESP32C3_SUPERMINI',
           ['5V', 'GND', '3V3', 'GPIO4', 'GPIO3', 'GPIO2', 'GPIO1', 'GPIO0'],
           ['GPIO5', 'GPIO6', 'GPIO7', 'GPIO8', 'GPIO9', 'GPIO10', 'GPIO20', 'GPIO21'], 12.7)
module_sym('GY521', ['VCC', 'GND', 'SCL', 'SDA', 'XDA', 'XCL', 'AD0', 'INT'], [], 12.7)
module_sym('VCNL4040', ['GND', 'VIN', 'SDA', 'SCL', 'INT'], [], 10.16)
module_sym('PCM_1S', ['B+', 'B-'], ['P+', 'P-'], 7.62)
module_sym('LM66100', ['VIN', 'CE', 'GND'], ['VOUT', 'ST'], 5.08)
conn_sym('POGO3', ['2', '3', '1'], 'L', G)
conn_sym('CONN6_L', ['1', '2', '3', '4', '5', '6'], 'L', 5.08)
conn_sym('CONN6_R', ['1', '2', '3', '4', '5', '6'], 'R', 5.08)

# deviceset name -> (symbol, prefix, uservalue, description)
DEVSETS = {
    'R': ('R', 'R', True, 'Resistor'),
    'C': ('C', 'C', True, 'Kapasitor non-polar'),
    'CPOL': ('CPOL', 'C', True, 'Kapasitor polar'),
    'D': ('D', 'D', True, 'Dioda'),
    'D_SCHOTTKY': ('D_SCHOTTKY', 'D', True, 'Dioda Schottky'),
    'NMOS': ('NMOS', 'Q', True, 'N-channel MOSFET'),
    'MOTOR': ('MOTOR', 'M', True, 'Coin vibration motor (ERM)'),
    'SWITCH': ('SWITCH', 'SW', True, 'Tactile switch'),
    'CELL': ('CELL', 'BT', True, 'LiPo 1S'),
    'GND': ('GND', 'SUPPLY', False, 'Ground'),
    'VBAT': ('SUP_VBAT', 'SUPPLY', False, 'Rail baterai 3.0-4.2 V'),
    '3V3': ('SUP_3V3', 'SUPPLY', False, 'Rail 3.3 V (LDO onboard ESP32-C3 Super Mini)'),
    'ESP32C3_SUPERMINI': ('ESP32C3_SUPERMINI', 'U', False, 'ESP32-C3 Super Mini (modul)'),
    'GY521': ('GY521', 'U', False, 'GY-521 MPU6050 breakout'),
    'VCNL4040': ('VCNL4040', 'U', False, 'VCNL4040 IR proximity breakout'),
    'PCM_1S': ('PCM_1S', 'U', False, 'Proteksi LiPo 1S (DW01A + 8205A)'),
    'LM66100': ('LM66100', 'D', False, 'Ideal diode 1.5 A, CE aktif LOW (SC-70-6)'),
    'POGO3': ('POGO3', 'J', True, 'Konektor pogo 3P 2.54 mm'),
    'CONN6_L': ('CONN6_L', 'J', True, 'Konektor / solder pad 6P'),
    'CONN6_R': ('CONN6_R', 'J', True, 'Konektor 6P'),
}

# ======================= PARTS =======================
PARTS = {}      # name -> dict(dev, value, x, y, rot)
_sup = [0]


def part(name, dev, value, x, y, r='R0'):
    PARTS[name] = dict(dev=dev, value=value, x=x, y=y, rot=r)
    return name


def supply(dev, x, y):
    _sup[0] += 1
    return part('SUPPLY{}'.format(_sup[0]), dev, dev, x, y)


def pin_info(pname, pin):
    p = PARTS[pname]
    s = SYMS[DEVSETS[p['dev']][0]]
    for (n, x, y, r, *_rest) in s.pins:
        if n == pin:
            dx, dy = rot((x, y), ROT[p['rot']])
            out = rot((-1, 0), ROT[r] + ROT[p['rot']])
            return rnd((p['x'] + dx, p['y'] + dy)), out
    raise KeyError('{} gak punya pin {}'.format(pname, pin))


def P(pname, pin):
    return pin_info(pname, pin)[0]


# ======================= NETS =======================
NETS = defaultdict(list)   # net -> [segment dict]


def seg(net, pins, paths=(), labels=()):
    """pins: [(part, pin)], paths: list of polylines, labels: [(x, y, rot)]."""
    wires = []
    for path in paths:
        path = [rnd(p) for p in path]
        for a, b in zip(path, path[1:]):
            if a != b:
                wires.append((a, b))
    NETS[net].append(dict(pins=list(pins), wires=wires, labels=list(labels)))


LABEL_ROT = {(-1, 0): 'R180', (1, 0): 'R0', (0, 1): 'R90', (0, -1): 'R270'}


def stub(net, pname, pin, length=5.08, rail=None):
    """Kabel pendek keluar dari pin + label nama net, atau simbol supply kalau rail diisi."""
    pos, out = pin_info(pname, pin)
    end = rnd((pos[0] + out[0] * length, pos[1] + out[1] * length))
    if rail:
        sp = supply(rail, end[0], end[1])
        seg(net, [(pname, pin), (sp, rail)], [[pos, end]])
    else:
        seg(net, [(pname, pin)], [[pos, end]], [(end[0], end[1], LABEL_ROT[out])])


# ---------- Battery pack ----------
part('BT1', 'CELL', 'LiPo 1S 500mAh', 20.32, 210.82)
part('U4', 'PCM_1S', 'DW01A+8205A', 45.72, 210.82)
a, b = P('BT1', '+'), P('U4', 'B+')
seg('CELL+', [('BT1', '+'), ('U4', 'B+')], [[a, (a[0], 218.44), (30.48, 218.44), (30.48, b[1]), b]])
a, b = P('BT1', '-'), P('U4', 'B-')
seg('CELL-', [('BT1', '-'), ('U4', 'B-')], [[a, (a[0], 203.2), (30.48, 203.2), (30.48, b[1]), b]])

# ---------- Pogo J1 ----------
part('J1', 'POGO3', 'POGO 3P', 71.12, 210.82)
a, b = P('U4', 'P+'), P('J1', '2')
seg('VBAT', [('U4', 'P+'), ('J1', '2')], [[a, b]], [(58.42, a[1], 'R0')])
a, b = P('U4', 'P-'), P('J1', '1')
seg('GND', [('U4', 'P-'), ('J1', '1')], [[a, b]], [(58.42, a[1], 'R0')])

# ---------- Power ----------
part('C1', 'CPOL', '220uF', 88.9, 205.74, 'R90')
part('C2', 'C', '10uF', 99.06, 205.74, 'R90')
for c in ('C1', 'C2'):
    top = '+' if c == 'C1' else '2'
    bot = '-' if c == 'C1' else '1'
    stub('VBAT', c, top, 2.54, 'VBAT')
    stub('GND', c, bot, 2.54, 'GND')

part('R1', 'R', '100k', 111.76, 208.28, 'R90')
part('R2', 'R', '100k', 111.76, 193.04, 'R90')
part('C3', 'C', '100nF', 121.92, 195.58, 'R90')
stub('VBAT', 'R1', '2', 2.54, 'VBAT')
stub('GND', 'R2', '1', 2.54, 'GND')
stub('GND', 'C3', '1', 2.54, 'GND')
r1b, r2t, c3t = P('R1', '1'), P('R2', '2'), P('C3', '2')
node = (111.76, 200.66)
seg('VBAT_SENSE', [('R1', '1'), ('R2', '2'), ('C3', '2')],
    [[r1b, node], [node, r2t], [node, c3t], [c3t, (124.46, c3t[1])]],
    [(124.46, c3t[1], 'R0')])

part('D1', 'LM66100', 'LM66100', 147.32, 213.36)
part('U1', 'ESP32C3_SUPERMINI', 'ESP32-C3 SUPER MINI', 177.8, 200.66)
a = P('D1', 'VIN')
sp = supply('VBAT', 134.62, 220.98)
seg('VBAT', [('D1', 'VIN'), (sp, 'VBAT')], [[a, (134.62, a[1]), (134.62, 220.98)]])
seg('5V_IN', [('D1', 'VOUT'), ('U1', '5V')], [[P('D1', 'VOUT'), P('U1', '5V')]])
stub('GND', 'D1', 'CE', 2.54, 'GND')     # CE aktif LOW -> selalu on
stub('GND', 'D1', 'GND', 2.54, 'GND')

# ---------- U1 ----------
stub('GND', 'U1', 'GND')
stub('3V3', 'U1', '3V3')
stub('VBAT_SENSE', 'U1', 'GPIO3')
stub('IMU_INT', 'U1', 'GPIO1')
stub('BTN', 'U1', 'GPIO5')
stub('SDA', 'U1', 'GPIO6')
stub('SCL', 'U1', 'GPIO7')
stub('MOT_PWM', 'U1', 'GPIO10')

# ---------- Tombol ----------
part('R3', 'R', '100k', 76.2, 152.4, 'R90')
part('SW1', 'SWITCH', 'TACTILE 6x6', 76.2, 137.16, 'R90')
stub('3V3', 'R3', '2', 2.54, '3V3')
stub('GND', 'SW1', '1', 2.54, 'GND')
r3b, swt = P('R3', '1'), P('SW1', '2')
node = (76.2, 144.78)
seg('BTN', [('R3', '1'), ('SW1', '2')],
    [[r3b, node], [node, swt], [node, (83.82, 144.78)]], [(83.82, 144.78, 'R0')])

# ---------- IMU ----------
part('U2', 'GY521', 'GY-521 MPU6050', 124.46, 142.24)
for pin, net in (('VCC', '3V3'), ('GND', 'GND'), ('SCL', 'SCL'), ('SDA', 'SDA'),
                 ('AD0', 'GND'), ('INT', 'IMU_INT')):
    stub(net, 'U2', pin)

# ---------- Driver motor ----------
part('R4', 'R', '100R', 160.02, 134.62)
part('R5', 'R', '100k', 167.64, 127.0, 'R90')
part('Q1', 'NMOS', 'AO3400', 175.26, 134.62)
part('D2', 'D', '1N4148W', 193.04, 160.02, 'R90')
part('J2', 'CONN6_L', 'KABEL 6P', 213.36, 147.32)
stub('MOT_PWM', 'R4', '1')
stub('GND', 'R5', '1', 2.54, 'GND')
stub('GND', 'Q1', 'S', 2.54, 'GND')
gate = (167.64, 134.62)
seg('GATE', [('R4', '2'), ('R5', '2'), ('Q1', 'G')],
    [[P('R4', '2'), gate], [gate, P('Q1', 'G')], [gate, P('R5', '2')]])
qd, d2a, d2c = P('Q1', 'D'), P('D2', 'A'), P('D2', 'C')
j21, j22 = P('J2', '1'), P('J2', '2')
seg('MOT-', [('Q1', 'D'), ('D2', 'A'), ('J2', '2')],
    [[qd, (qd[0], d2a[1]), d2a], [d2a, j22]])
sp = supply('VBAT', d2c[0], d2c[1] + 2.54)
seg('VBAT', [('D2', 'C'), ('J2', '1'), (sp, 'VBAT')],
    [[d2c, (d2c[0], d2c[1] + 2.54)], [d2c, (203.2, d2c[1]), (203.2, j21[1]), j21]])
for pin, net in (('3', 'GND'), ('4', '3V3'), ('5', 'SDA'), ('6', 'SCL')):
    stub(net, 'J2', pin)

# ---------- Headband ----------
part('J3', 'CONN6_R', 'JST-PH 6P', 254.0, 147.32)
part('M1', 'MOTOR', 'COIN ERM 3V', 274.32, 167.64)
part('U3', 'VCNL4040', 'VCNL4040', 304.8, 139.7)
j31, j32, m1p, m1n = P('J3', '1'), P('J3', '2'), P('M1', '+'), P('M1', '-')
seg('VBAT', [('J3', '1'), ('M1', '+')],
    [[j31, (266.7, j31[1]), (266.7, 175.26), (m1p[0], 175.26), m1p]], [(261.62, j31[1], 'R0')])
seg('MOT-', [('J3', '2'), ('M1', '-')],
    [[j32, (m1n[0], j32[1]), m1n]], [(261.62, j32[1], 'R0')])
for jp, up, net in (('3', 'GND', 'GND'), ('4', 'VIN', '3V3'), ('5', 'SDA', 'SDA'), ('6', 'SCL', 'SCL')):
    a, b = P('J3', jp), P('U3', up)
    seg(net, [('J3', jp), ('U3', up)], [[a, b]], [(261.62, a[1], 'R0')])

# ======================= PLAIN (frame, zona, catatan) =======================
PLAIN_WIRES = []   # (x1,y1,x2,y2,width,layer,style)
PLAIN_TEXTS = []   # (x,y,text,size,layer,align)


def zone(x1, y1, x2, y2, title):
    for a, b in (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))):
        PLAIN_WIRES.append((a[0], a[1], b[0], b[1], 0.254, 97, 'shortdash'))
    PLAIN_TEXTS.append((x1 + 1.27, y2 - 3.81, title, 2.1844, 97, None))


def txt(x, y, s, size=1.778, layer=97, align=None):
    PLAIN_TEXTS.append((x, y, s, size, layer, align))


zone(7.62, 193.04, 60.96, 233.68, 'BATTERY PACK (lepas-pasang)')
zone(63.5, 109.22, 220.98, 238.76, 'POD (belakang shell)')
zone(248.92, 109.22, 340.36, 185.42, 'HEADBAND CLIP')

# kabel pod <-> headband
for i in range(6):
    y = 160.02 - i * 5.08
    PLAIN_WIRES.append((215.9, y, 251.46, y, 0.254, 97, 'shortdash'))
txt(224.79, 163.83, 'kabel 6-core', 1.27)
txt(224.79, 104.14, 'kabel lewat bawah bibir helm, shell gak dibor', 1.27)

# catatan pin U1 yang gak dipakai
for pin, note in (('GPIO4', 'spare'), ('GPIO2', 'strap'), ('GPIO0', 'spare (ADC)')):
    x, y = P('U1', pin)
    txt(x - 1.27, y + 0.508, note, 1.27, 97, 'bottom-right')
for pin, note in (('GPIO8', 'LED/strap'), ('GPIO9', 'BOOT/strap'), ('GPIO20', 'IR_INT (opsional)'),
                  ('GPIO21', 'TX debug')):
    x, y = P('U1', pin)
    txt(x + 1.27, y + 0.508, note, 1.27)
for pin, note in (('XDA', 'nc'), ('XCL', 'nc')):
    x, y = P('U2', pin)
    txt(x - 1.27, y + 0.508, note, 1.27, 97, 'bottom-right')
x, y = P('U2', 'AD0')
txt(x + 2.54, 118.11, 'AD0->GND = addr 0x68', 1.27)
x, y = P('U3', 'INT')
txt(x - 1.27, y + 0.508, 'nc', 1.27, 97, 'bottom-right')
x, y = P('J1', '3')
txt(x + 7.62, y - 0.635, 'spare (ID/NTC)', 1.27)
x, y = P('D1', 'ST')
txt(x + 1.27, y + 0.508, 'nc', 1.27)
txt(66.04, 119.38, 'SW1: 1x = OK/ACK, tahan 3 s = SOS', 1.27)
txt(66.04, 116.84, 'aktif LOW, wake deep sleep', 1.27)
txt(289.56, 113.03, 'jendela IR ngadep kepala -> worn', 1.27)

PIN_MAP = [
    ('PIN MAP U1 (ESP32-C3 Super Mini)', ''),
    ('GPIO1   IMU_INT', 'FIFO/motion int, wake'),
    ('GPIO3   VBAT_SENSE', 'ADC1_CH3, divider 1:2'),
    ('GPIO5   BTN', 'aktif LOW, wake deep sleep'),
    ('GPIO6   SDA', 'I2C IMU + IR'),
    ('GPIO7   SCL', '100 kHz + bus recovery'),
    ('GPIO10  MOT_PWM', 'LEDC ~20 kHz -> Q1'),
    ('GPIO20  IR_INT', 'opsional (kabel ke-7)'),
    ('GPIO0/4 spare', 'GPIO0 = ADC cadangan'),
    ('GPIO2/8/9', 'strapping, jangan dipakai'),
    ('', ''),
    ('I2C: MPU6050 0x68, VCNL4040 0x60', ''),
    ('Pull-up 4.7k || 10k = ~3.2k', ''),
    ('J1 pogo: 1=GND 2=VBAT 3=spare', ''),
]
y = 248.92
for left, right in PIN_MAP:
    txt(228.6, y, left, 1.778)
    if right:
        txt(274.32, y, right, 1.778)
    y -= 3.556

NOTES = [
    'CATATAN',
    '1. D1 LM66100 (ideal diode, ~28 mV di 350 mA) ngeblok USB 5V biar gak nge-charge LiPo pas flashing.',
    '2. Motor 3V disupply VBAT (3.0-4.2 V): duty PWM = 3.0 / VBAT biar motor gak overdrive.',
    '3. Tahan tombol 3 s = SOS. Gak ada power off di tombol / saklar. Mati total = cabut pack.',
    '4. Cabut LED power di Super Mini & GY-521. battery_low < 3.5 V, cutoff (deep sleep) < 3.4 V.',
    '5. Q1, D1, D2, R1-R5, C1-C3 di satu perfboard di dalam pod. C1 low-profile (polymer/tantalum).',
]
y = 96.52
for n in NOTES:
    txt(10.16, y, n, 1.778)
    y -= 3.81

txt(304.8, 30.48, 'HelpMet - Helmet Electronics', 2.54)
txt(304.8, 25.4, 'Prototype demo (modul + perfboard)', 1.778)
txt(304.8, 21.59, 'Rev 0.2 - 1 Des 2026 - Sheet 1/1', 1.778)
txt(304.8, 17.78, 'Hackvidia - Arkavidia 11.0', 1.778)
txt(304.8, 13.97, 'Draft, belum diverifikasi di breadboard', 1.27)


# ======================= CHECK =======================
def check():
    errors = []
    owner = {}
    for net, segs in NETS.items():
        for sgi, sg in enumerate(segs):
            pts = defaultdict(int)
            for a, b in sg['wires']:
                pts[a] += 1
                pts[b] += 1
            pin_pts = {}
            for pn, pin in sg['pins']:
                key = (pn, pin)
                if key in owner and owner[key] != net:
                    errors.append('{}.{} ada di net {} dan {}'.format(pn, pin, owner[key], net))
                owner[key] = net
                pp = P(pn, pin)
                pin_pts[pp] = key
                if pp not in pts:
                    errors.append('{}.{} (net {}) gak kena ujung kabel'.format(pn, pin, net))
            lab_pts = {(round(x, 3), round(y, 3)) for x, y, _ in sg['labels']}
            for p, cnt in pts.items():
                if cnt == 1 and p not in pin_pts and p not in lab_pts:
                    errors.append('Ujung kabel ngegantung di {} (net {})'.format(p, net))
            for lp in lab_pts:
                if not any(_on_wire(lp, w) for w in sg['wires']):
                    errors.append('Label {} gak nempel kabel (net {})'.format(lp, net))
    for pn, p in PARTS.items():
        for (n, *_r) in SYMS[DEVSETS[p['dev']][0]].pins:
            x, y = P(pn, n)
            if abs(x / G - round(x / G)) > 1e-3 or abs(y / G - round(y / G)) > 1e-3:
                errors.append('{}.{} di luar grid: {}'.format(pn, n, (x, y)))
    return errors, owner


def _on_wire(p, w):
    (x1, y1), (x2, y2) = w
    x, y = p
    if abs((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)) > 1e-6:
        return False
    return min(x1, x2) - 1e-6 <= x <= max(x1, x2) + 1e-6 and min(y1, y2) - 1e-6 <= y <= max(y1, y2) + 1e-6


def junctions(sg):
    cnt = defaultdict(int)
    for a, b in sg['wires']:
        cnt[a] += 1
        cnt[b] += 1
    for pn, pin in sg['pins']:
        cnt[P(pn, pin)] += 1
    return [p for p, c in cnt.items() if c >= 3]


# ======================= XML =======================
def E(parent, tag, **attrs):
    el = ET.SubElement(parent, tag)
    for k, v in attrs.items():
        if v is None:
            continue
        k = k.rstrip('_').replace('__', '-')
        el.set(k, f(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v))
    return el


def build_xml():
    eagle = ET.Element('eagle', version='9.6.2')
    drawing = E(eagle, 'drawing')
    settings = E(drawing, 'settings')
    E(settings, 'setting', alwaysvectorfont='no')
    E(settings, 'setting', verticaltext='up')
    E(drawing, 'grid', distance='0.1', unitdist='inch', unit='inch', style='lines', multiple='1',
      display='no', altdistance='0.01', altunitdist='inch', altunit='inch')
    layers = E(drawing, 'layers')
    for num, name, color in ((88, 'SimResults', 9), (89, 'SimProbes', 9), (90, 'Modules', 5),
                             (91, 'Nets', 2), (92, 'Busses', 1), (93, 'Pins', 2), (94, 'Symbols', 4),
                             (95, 'Names', 7), (96, 'Values', 7), (97, 'Info', 7), (98, 'Guide', 6)):
        E(layers, 'layer', number=str(num), name=name, color=str(color), fill='1',
          visible='no' if num == 93 else 'yes', active='yes')

    sch = E(drawing, 'schematic', xreflabel='%F%N/%S.%C%R', xrefpart='/%S.%C%R')
    E(sch, 'description').text = 'HelpMet helmet electronics, rev 0.2 (generated by make_schematic.py)'
    libs = E(sch, 'libraries')
    lib = E(libs, 'library', name='helpmet')
    E(lib, 'description').text = 'Library schematic-only buat HelpMet (tanpa footprint)'
    E(lib, 'packages')
    syms = E(lib, 'symbols')
    for sname, s in SYMS.items():
        se = E(syms, 'symbol', name=sname)
        for (x1, y1, x2, y2, w) in s.wires:
            E(se, 'wire', x1=x1, y1=y1, x2=x2, y2=y2, width=w, layer='94')
        for (x, y, r, w) in s.circles:
            E(se, 'circle', x=x, y=y, radius=r, width=w, layer='94')
        for poly in s.polys:
            pe = E(se, 'polygon', width='0.254', layer='94')
            for (x, y) in poly:
                E(pe, 'vertex', x=x, y=y)
        for (x, y, t, size, layer, align) in s.texts:
            te = E(se, 'text', x=x, y=y, size=size, layer=str(layer), align=align)
            te.text = t
        for (n, x, y, r, length, vis, d) in s.pins:
            E(se, 'pin', name=n, x=x, y=y, visible=vis, length=length, direction=d,
              rot=None if r == 'R0' else r)
    dsets = E(lib, 'devicesets')
    for dname, (sname, prefix, uval, desc) in DEVSETS.items():
        de = E(dsets, 'deviceset', name=dname, prefix=prefix, uservalue='yes' if uval else 'no')
        E(de, 'description').text = desc
        gates = E(de, 'gates')
        E(gates, 'gate', name='G$1', symbol=sname, x='0', y='0')
        devs = E(de, 'devices')
        dev = E(devs, 'device', name='')
        techs = E(dev, 'technologies')
        E(techs, 'technology', name='')

    E(sch, 'attributes')
    E(sch, 'variantdefs')
    classes = E(sch, 'classes')
    E(classes, 'class', number='0', name='default', width='0', drill='0')
    parts = E(sch, 'parts')
    for pn, p in PARTS.items():
        E(parts, 'part', name=pn, library='helpmet', deviceset=p['dev'], device='', value=p['value'])

    sheets = E(sch, 'sheets')
    sheet = E(sheets, 'sheet')
    plain = E(sheet, 'plain')
    E(plain, 'frame', x1='0', y1='0', x2='406.4', y2='266.7', columns='8', rows='5', layer='94')
    for (x1, y1, x2, y2, w, layer, style) in PLAIN_WIRES:
        E(plain, 'wire', x1=x1, y1=y1, x2=x2, y2=y2, width=w, layer=str(layer), style=style)
    for (x, y, t, size, layer, align) in PLAIN_TEXTS:
        te = E(plain, 'text', x=x, y=y, size=size, layer=str(layer), align=align)
        te.text = t
    insts = E(sheet, 'instances')
    for pn, p in PARTS.items():
        s = SYMS[DEVSETS[p['dev']][0]]
        ph = [t for t in s.texts if t[2] in ('>NAME', '>VALUE')]
        inst = E(insts, 'instance', part=pn, gate='G$1', x=p['x'], y=p['y'],
                 smashed='yes' if ph else None, rot=None if p['rot'] == 'R0' else p['rot'])
        # posisi NAME/VALUE eksplisit biar Fusion pasti nampilin
        for (x, y, t, size, layer, align) in ph:
            dx, dy = rot((x, y), ROT[p['rot']])
            E(inst, 'attribute', name=t[1:], x=p['x'] + dx, y=p['y'] + dy, size=size,
              layer=str(layer), rot=None if p['rot'] == 'R0' else p['rot'], align=align)
    E(sheet, 'busses')
    nets = E(sheet, 'nets')
    for net, segs in NETS.items():
        ne = E(nets, 'net', name=net, **{'class': '0'})
        for sg in segs:
            se = E(ne, 'segment')
            for pn, pin in sg['pins']:
                E(se, 'pinref', part=pn, gate='G$1', pin=pin)
            for (a, b) in sg['wires']:
                E(se, 'wire', x1=a[0], y1=a[1], x2=b[0], y2=b[1], width='0.1524', layer='91')
            for (x, y) in junctions(sg):
                E(se, 'junction', x=x, y=y)
            for (x, y, r) in sg['labels']:
                E(se, 'label', x=x, y=y, size='1.778', layer='95', rot=None if r == 'R0' else r)
    return eagle


def main():
    errors, owner = check()
    if errors:
        print('ERROR:')
        for e in errors:
            print('  -', e)
        raise SystemExit(1)
    eagle = build_xml()
    ET.indent(eagle)
    body = ET.tostring(eagle, encoding='unicode')
    with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE eagle SYSTEM "eagle.dtd">\n')
        fh.write(body + '\n')
    print('OK -> {}'.format(OUT))
    print('{} part, {} net, {} pin tersambung'.format(len(PARTS), len(NETS), len(owner)))


if __name__ == '__main__':
    main()
