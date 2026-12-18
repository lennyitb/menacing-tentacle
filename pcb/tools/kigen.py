"""Tiny KiCad 7 schematic writer.

Places symbols on a grid and connects every pin with a global label at its
end point, so the result is a valid, ERC-checkable schematic that a person
can then tidy by hand in Eeschema. Library symbols are copied (flattened)
from the installed KiCad libraries or built from pin lists.
"""
import os
import uuid as _uuid

from sexpr import Sym, parse, dump, find, findall

KICAD_SYM_DIR = os.environ.get("KICAD7_SYMBOL_DIR", "/usr/share/kicad/symbols")
PROJECT = "menacing-tentacle"
NS = _uuid.UUID("5f2b7c1e-6a41-4d2e-9a77-1c0ffee0a11e")


def uid(*parts):
    return str(_uuid.uuid5(NS, "/".join(str(p) for p in parts)))


S = Sym
_lib_cache = {}


def _load_lib(lib):
    if lib not in _lib_cache:
        t = parse(open(os.path.join(KICAD_SYM_DIR, lib + ".kicad_sym")).read())
        _lib_cache[lib] = {s[1]: s for s in findall(t, "symbol")}
    return _lib_cache[lib]


def _rename_units(node, old, new):
    out = []
    for x in node:
        if isinstance(x, list) and x and x[0] == "symbol" and isinstance(x[1], str) \
                and x[1].startswith(old + "_"):
            x = [x[0], new + x[1][len(old):]] + x[2:]
        out.append(x)
    return out


def lib_symbol(lib_id):
    """Return a flattened lib symbol s-expr named lib_id ("Lib:Name")."""
    lib, name = lib_id.split(":")
    syms = _load_lib(lib)
    s = syms[name]
    ext = find(s, "extends")
    if ext:
        base = syms[ext[1]]
        child_props = {p[1]: p for p in findall(s, "property")}
        body = []
        for x in base[2:]:
            if isinstance(x, list) and x and x[0] == "property" and x[1] in child_props:
                body.append(child_props.pop(x[1]))
            else:
                body.append(x)
        body += list(child_props.values())
        body = _rename_units(body, ext[1], name)
    else:
        body = list(s[2:])
    return [S("symbol"), lib_id] + body


# ---------------------------------------------------------------- custom symbols

def _font():
    return [S("effects"), [S("font"), [S("size"), 1.27, 1.27]]]


def _prop(key, val, x, y, hide=False):
    eff = _font()
    if hide:
        eff.append(S("hide"))
    return [S("property"), key, val, [S("at"), x, y, 0], eff]


def make_ic(lib_id, ref, value, sides, footprint="", datasheet="", width=None, power=False):
    """sides: dict side -> list of (number, name, etype) or None for a gap.
    Pins on left/right go top to bottom; top/bottom go left to right."""
    name = lib_id.split(":")[1]
    p = 2.54
    L = sides.get("left", [])
    R = sides.get("right", [])
    T = sides.get("top", [])
    B = sides.get("bottom", [])
    rows = max(len(L), len(R), 1)
    cols = max(len(T), len(B), 0)
    h2 = (rows + 1) * p / 2.0
    h2 = round(h2 / 1.27) * 1.27
    if width is None:
        longest = max([len(n) for side in (L, R) for x in side if x for (_, n, _) in [x]] + [4])
        width = max(longest * 1.27 * 2 + 5.08, (cols + 1) * p)
    w2 = round(width / 2 / 2.54) * 2.54
    if (rows % 2) == 0:
        h2 = h2  # keep pins on grid below
    pins = []

    def ys(n):
        start = (n - 1) * p / 2.0
        return [round((start - i * p) / 1.27) * 1.27 for i in range(n)]

    def xs(n):
        start = -(n - 1) * p / 2.0
        return [round((start + i * p) / 1.27) * 1.27 for i in range(n)]

    top_y = max(ys(rows)[0] + p, h2)
    top_y = round(top_y / 2.54) * 2.54
    for side, lst in (("left", L), ("right", R)):
        for (y, item) in zip(ys(len(lst)), lst):
            if not item:
                continue
            num, nm, et = item
            x = -w2 - p if side == "left" else w2 + p
            ang = 0 if side == "left" else 180
            pins.append((num, nm, et, x, y, ang))
    for side, lst in (("top", T), ("bottom", B)):
        for (x, item) in zip(xs(len(lst)), lst):
            if not item:
                continue
            num, nm, et = item
            y = top_y + p if side == "top" else -top_y - p
            ang = 270 if side == "top" else 90
            pins.append((num, nm, et, x, y, ang))
    body = [S("rectangle"), [S("start"), -w2, top_y], [S("end"), w2, -top_y],
            [S("stroke"), [S("width"), 0.254], [S("type"), S("default")]],
            [S("fill"), [S("type"), S("background")]]]
    unit0 = [S("symbol"), name + "_0_1", body]
    unit1 = [S("symbol"), name + "_1_1"]
    seen = {}
    for (num, nm, et, x, y, ang) in pins:
        hide = (x, y) in seen
        seen[(x, y)] = True
        pin = [S("pin"), S(et), S("line"), [S("at"), x, y, ang], [S("length"), p]]
        if hide:
            pin.append(S("hide"))
        pin += [[S("name"), nm, _font()], [S("number"), num, _font()]]
        unit1.append(pin)
    sym = [S("symbol"), lib_id]
    if power:
        sym.append([S("power")])
    sym += [[S("pin_names"), [S("offset"), 1.016]], [S("in_bom"), S("yes")], [S("on_board"), S("yes")],
            _prop("Reference", ref, -w2, top_y + 1.27),
            _prop("Value", value, -w2, -top_y - 1.27),
            _prop("Footprint", footprint, 0, 0, True),
            _prop("Datasheet", datasheet, 0, 0, True),
            unit0, unit1]
    return sym


CUSTOM = {}


def register(sym):
    CUSTOM[sym[1]] = sym


def get_symbol(lib_id):
    if lib_id in CUSTOM:
        return CUSTOM[lib_id]
    return lib_symbol(lib_id)


def symbol_pins(sym):
    """[(number, name, etype, x, y, angle)] in symbol (y-up) coordinates, unit 1/0 only."""
    out = []
    for u in findall(sym, "symbol"):
        uname = u[1]
        parts = uname.rsplit("_", 2)
        if len(parts) == 3 and parts[1] not in ("0", "1"):
            continue  # skip other units
        if len(parts) == 3 and parts[2] == "2":
            continue  # skip De Morgan alternate
        for p in findall(u, "pin"):
            at = find(p, "at")
            out.append((find(p, "number")[1], find(p, "name")[1], str(p[1]),
                        float(at[1]), float(at[2]), int(float(at[3]))))
    return out


def symbol_bbox(sym):
    pins = symbol_pins(sym)
    xs = [p[3] for p in pins] or [0]
    ys = [p[4] for p in pins] or [0]
    for u in findall(sym, "symbol"):
        for r in findall(u, "rectangle"):
            for key in ("start", "end"):
                pt = find(r, key)
                xs.append(float(pt[1]))
                ys.append(float(pt[2]))
    return min(xs), max(xs), min(ys), max(ys)


# ---------------------------------------------------------------- schematic

class Comp:
    def __init__(self, ref, lib_id, value, footprint="", nets=None, by_name=None, dnp=False,
                 fields=None, nc_ok=True):
        self.ref = ref
        self.lib_id = lib_id
        self.value = value
        self.footprint = footprint
        self.nets = dict(nets or {})
        self.by_name = dict(by_name or {})
        self.dnp = dnp
        self.fields = fields or {}
        self.pos = None


class Sheet:
    def __init__(self, name, filename, title, paper="A1"):
        self.name = name
        self.filename = filename
        self.title = title
        self.paper = paper
        self.blocks = []  # (heading, [Comp], note)
        self.uuid = uid("sheet", filename)

    def block(self, heading, comps, note=""):
        self.blocks.append((heading, comps, note))


def snap(v, g=2.54):
    return round(v / g) * g


def render_sheet(sheet, root_uuid, page, rev_date):
    used_syms = {}
    items = []
    texts = []
    nets_seen = {}
    x0, y0 = 35.56, 30.48
    x_max = {"A2": 560, "A3": 400, "A1": 800}[sheet.paper]
    cx, cy = x0, y0
    row_h = 0
    pin_report = []
    for (heading, comps, note) in sheet.blocks:
        # each block starts a new row
        if cx != x0:
            cx = x0
            cy += row_h + 15.24
            row_h = 0
        texts.append((heading, cx, cy, 2.0, True))
        if note:
            texts.append((note, cx, cy + 4.5, 1.27, False))
        cy_block = cy + (10.16 if note else 7.62)
        for c in comps:
            sym = get_symbol(c.lib_id)
            used_syms[c.lib_id] = sym
            xmn, xmx, ymn, ymx = symbol_bbox(sym)
            room = {0: 2.54, 180: 2.54, 90: 2.54, 270: 2.54}
            for (num, name, et, px, py, ang) in symbol_pins(sym):
                net = c.nets.get(num) or c.by_name.get(name) or ""
                ln = (len(net) * 1.0 + 4.0) if net else 2.54
                room[ang] = max(room[ang], ln)
            # angle 0 = pin on left side, 180 = right, 270 = top, 90 = bottom
            lw_l, lw_r = room[0], room[180]
            top_r, bot_r = room[270], room[90]
            wdt = max((xmx - xmn) + lw_l + lw_r + 7.62, 22.86)
            hgt = (ymx - ymn) + top_r + bot_r + 7.62
            if cx + wdt > x_max and cx != x0:
                cx = x0
                cy_block += row_h + 7.62
                row_h = 0
            sx = snap(cx + lw_l - xmn)
            sy = snap(cy_block + top_r + ymx + 2.54)
            c.pos = (sx, sy)
            cx += wdt
            row_h = max(row_h, (cy_block - cy) + hgt)
        cy_end = cy + row_h
        cx = x0
        cy = cy_end + 12.7
        row_h = 0

    for (heading, comps, note) in sheet.blocks:
        for c in comps:
            sym = used_syms[c.lib_id]
            sx, sy = c.pos
            pins = symbol_pins(sym)
            ref_prefix = c.ref
            # resolve nets
            by_pos = {}
            for (num, name, et, px, py, ang) in pins:
                net = c.nets.get(num)
                if net is None:
                    net = c.by_name.get(name)
                key = (round(px, 3), round(py, 3))
                by_pos.setdefault(key, []).append((num, name, et, ang, net))
            for (px, py), plist in by_pos.items():
                nets = {p[4] for p in plist if p[4]}
                if len(nets) > 1:
                    raise ValueError("%s: stacked pins with different nets %s" % (c.ref, nets))
                ang = plist[0][3]
                ex, ey = snap(sx + px, 1.27), snap(sy - py, 1.27)
                if nets:
                    net = nets.pop()
                    lab_ang = (ang + 180) % 360
                    items.append(_glabel(net, ex, ey, lab_ang, c.ref, px, py))
                    nets_seen.setdefault(net, []).extend((c.ref, p[0], p[2]) for p in plist)
                else:
                    if any(p[2] == "no_connect" for p in plist):
                        continue
                    items.append([S("no_connect"), [S("at"), ex, ey], [S("uuid"), uid(sheet.filename, c.ref, "nc", px, py)]])
            pin_entries = [[S("pin"), p[0], [S("uuid"), uid(sheet.filename, c.ref, "pin", p[0])]] for p in pins]
            inst = [S("instances"), [S("project"), PROJECT,
                                     [S("path"), "/%s/%s" % (root_uuid, sheet.uuid),
                                      [S("reference"), c.ref], [S("unit"), 1]]]]
            node = [S("symbol"), [S("lib_id"), c.lib_id], [S("at"), sx, sy, 0], [S("unit"), 1],
                    [S("in_bom"), S("yes")], [S("on_board"), S("yes")], [S("dnp"), S("yes" if c.dnp else "no")],
                    [S("uuid"), uid(sheet.filename, c.ref)]]
            bx0, bx1, _, _ = symbol_bbox(sym)
            if bx1 - bx0 <= 5.08:  # small vertical part: text beside it
                node.append(_sprop("Reference", c.ref, sx + 2.54, sy - 1.27, False))
                node.append(_sprop("Value", c.value, sx + 2.54, sy + 1.27, False))
            else:
                node.append(_sprop("Reference", c.ref, sx + 2.54, sy - _top(sym) - 1.27, False))
                node.append(_sprop("Value", c.value, sx + 2.54, sy + _bot(sym) + 1.27, False))
            node.append(_sprop("Footprint", c.footprint, sx, sy, True))
            node.append(_sprop("Datasheet", c.fields.get("Datasheet", "~"), sx, sy, True))
            for k, v in c.fields.items():
                if k == "Datasheet":
                    continue
                node.append(_sprop(k, v, sx, sy, True))
            node += pin_entries
            node.append(inst)
            items.append(node)

    out = [S("kicad_sch"), [S("version"), 20230121], [S("generator"), S("eeschema")],
           [S("uuid"), uid("file", sheet.filename)], [S("paper"), sheet.paper],
           [S("title_block"), [S("title"), sheet.title], [S("date"), rev_date], [S("rev"), "0.1"],
            [S("company"), "menacing-tentacle"],
            [S("comment"), 1, "Generated by pcb/tools/gen_schematic.py as a starting point; edit freely in Eeschema"]]]
    out.append([S("lib_symbols")] + list(used_syms.values()))
    for (txt, x, y, size, bold) in texts:
        eff = [S("effects"), [S("font"), [S("size"), size, size]] + ([S("bold")] if bold else []), [S("justify"), S("left"), S("bottom")]]
        out.append([S("text"), txt, [S("at"), x, y, 0], eff, [S("uuid"), uid(sheet.filename, "text", txt)]])
    out += items
    return out, nets_seen


def _top(sym):
    _, _, _, ymx = symbol_bbox(sym)
    return ymx


def _bot(sym):
    _, _, ymn, _ = symbol_bbox(sym)
    return -ymn


def _sprop(key, val, x, y, hide):
    eff = [S("effects"), [S("font"), [S("size"), 1.27, 1.27]], [S("justify"), S("left")]]
    if hide:
        eff.append(S("hide"))
    return [S("property"), key, val, [S("at"), x, y, 0], eff]


def _glabel(net, x, y, ang, ref, px, py):
    just = {0: "left", 180: "right", 90: "left", 270: "right"}[ang]
    return [S("global_label"), net, [S("shape"), S("bidirectional")], [S("at"), x, y, ang],
            [S("fields_autoplaced")],
            [S("effects"), [S("font"), [S("size"), 1.27, 1.27]], [S("justify"), S(just)]],
            [S("uuid"), uid("gl", ref, px, py, net)],
            [S("property"), "Intersheetrefs", "${INTERSHEET_REFS}", [S("at"), x, y, 0],
             [S("effects"), [S("font"), [S("size"), 1.27, 1.27]], S("hide")]]]


def render_root(title, sheets, rev_date, notes):
    root_uuid = uid("root")
    out = [S("kicad_sch"), [S("version"), 20230121], [S("generator"), S("eeschema")],
           [S("uuid"), root_uuid], [S("paper"), "A4"],
           [S("title_block"), [S("title"), title], [S("date"), rev_date], [S("rev"), "0.1"],
            [S("company"), "menacing-tentacle"]],
           [S("lib_symbols")]]
    y = 30.48
    for i, sh in enumerate(sheets):
        x = 25.4
        out.append([S("sheet"), [S("at"), x, y], [S("size"), 50.8, 15.24], [S("fields_autoplaced")],
                    [S("stroke"), [S("width"), 0.1524], [S("type"), S("solid")]],
                    [S("fill"), [S("color"), 0, 0, 0, 0.0]],
                    [S("uuid"), sh.uuid],
                    [S("property"), "Sheet name", sh.name, [S("at"), x, y - 0.7116, 0],
                     [S("effects"), [S("font"), [S("size"), 1.27, 1.27]], [S("justify"), S("left"), S("bottom")]]],
                    [S("property"), "Sheet file", sh.filename, [S("at"), x, y + 15.8316, 0],
                     [S("effects"), [S("font"), [S("size"), 1.27, 1.27]], [S("justify"), S("left"), S("top")]]],
                    [S("instances"), [S("project"), PROJECT, [S("path"), "/" + root_uuid, [S("page"), str(i + 2)]]]]])
        y += 25.4
    ny = 30.48
    for n in notes:
        out.append([S("text"), n, [S("at"), 101.6, ny, 0],
                    [S("effects"), [S("font"), [S("size"), 1.27, 1.27]], [S("justify"), S("left"), S("bottom")]],
                    [S("uuid"), uid("rootnote", n)]])
        ny += 5.08 * (n.count("\n") + 1) + 2.54
    out.append([S("sheet_instances"), [S("path"), "/", [S("page"), "1"]]])
    return out, root_uuid


def write(path, tree):
    with open(path, "w") as f:
        f.write(dump(tree) + "\n")
