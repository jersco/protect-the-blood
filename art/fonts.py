"""The two faces as the game wants them: capitals and figures stand in the middle of their line, and figures are as tall
as capitals. Both faces come with small figures that hang under the line, and with more room over a line than under it,
so that every word sat low on its key.

    python3 fonts.py ../assets/fonts      # Grenze and Grenze Gotisch, .ttf and .woff2; a second run changes nothing

A .woff2 is one brotli stream of its tables, and the three that change are kept in it as they are. It needs the
command `brotli`.
"""
import struct
import subprocess
import sys

CAP = 303  # the middle of a capital over its line, in thousandths of its size: both faces have the same


def u16(b, o): return struct.unpack_from('>H', b, o)[0]
def i16(b, o): return struct.unpack_from('>h', b, o)[0]
def u32(b, o): return struct.unpack_from('>I', b, o)[0]


def single(gsub, feature):
    """What a feature of the font puts in place of each glyph."""
    out = {}
    features, lookups = u16(gsub, 6), u16(gsub, 8)
    for i in range(u16(gsub, features)):
        if gsub[features + 2 + 6 * i:features + 6 + 6 * i].decode() != feature: continue
        f = features + u16(gsub, features + 6 + 6 * i)
        for j in range(u16(gsub, f + 2)):
            at = lookups + u16(gsub, lookups + 2 + 2 * u16(gsub, f + 4 + 2 * j))
            for q in range(u16(gsub, at + 4)):
                sub, kind = at + u16(gsub, at + 6 + 2 * q), u16(gsub, at)
                if kind == 7: kind, sub = u16(gsub, sub + 2), sub + u32(gsub, sub + 4)
                if kind != 1: continue
                cover, glyphs = sub + u16(gsub, sub + 2), []
                if u16(gsub, cover) == 1: glyphs = [u16(gsub, cover + 4 + 2 * k) for k in range(u16(gsub, cover + 2))]
                else:
                    for k in range(u16(gsub, cover + 2)): glyphs += range(u16(gsub, cover + 4 + 6 * k), u16(gsub, cover + 6 + 6 * k) + 1)
                for k, g in enumerate(glyphs): out[g] = (g + i16(gsub, sub + 4)) & 65535 if u16(gsub, sub) == 1 else u16(gsub, sub + 6 + 2 * k)
        break
    return out


def settle(tables):
    """Changes `cmap`, `hhea` and `OS/2`: the figures, and the room over and under a line, whose height stays."""
    tall = single(tables['GSUB'], 'lnum')
    cmap = tables['cmap']
    for i in range(u16(cmap, 2)):
        at = u32(cmap, 8 + 8 * i)
        if u16(cmap, at) != 4: continue
        n = u16(cmap, at + 6) // 2
        for k in range(n):
            end, start, step = at + 14 + 2 * k, at + 16 + 2 * n + 2 * k, at + 16 + 4 * n + 2 * k
            if (u16(cmap, start), u16(cmap, end), u16(cmap, step + 2 * n)) != (48, 57, 0): continue
            zero = (48 + u16(cmap, step)) & 65535
            if zero not in tall: continue  # they are tall already
            assert all(tall[zero + d] == tall[zero] + d for d in range(10))
            struct.pack_into('>H', cmap, step, (tall[zero] - 48) & 65535)
    high = (i16(tables['hhea'], 4) - i16(tables['hhea'], 6)) // 2
    for name, over, under, sign in [('hhea', 4, 6, -1), ('OS/2', 68, 70, -1), ('OS/2', 74, 76, 1)]:
        struct.pack_into('>h', tables[name], over, high + CAP)
        struct.pack_into('>h', tables[name], under, sign * (high - CAP))


def total(b):
    b = bytes(b) + b'\0' * (-len(b) % 4)
    return sum(struct.unpack(f'>{len(b) // 4}I', b)) & 0xFFFFFFFF


def ttf(path):
    font = bytearray(open(path, 'rb').read())
    where = {font[12 + 16 * i:16 + 16 * i].decode(): 12 + 16 * i for i in range(u16(font, 4))}
    tables = {t: bytearray(font[u32(font, d + 8):u32(font, d + 8) + u32(font, d + 12)]) for t, d in where.items()}
    settle(tables)
    struct.pack_into('>I', tables['head'], 8, 0)
    for t, d in where.items():
        font[u32(font, d + 8):u32(font, d + 8) + len(tables[t])] = tables[t]
        struct.pack_into('>I', font, d + 4, total(tables[t]))
    struct.pack_into('>I', font, u32(font, where['head'] + 8) + 8, (0xB1B0AFBA - total(font)) & 0xFFFFFFFF)
    open(path, 'wb').write(font)


KNOWN = 'cmap head hhea hmtx maxp name OS/2 post cvt_ fpgm glyf loca prep CFF_ VORG EBDT EBLC gasp hdmx kern LTSH PCLT VDMX vhea vmtx BASE GDEF GPOS GSUB'.split()


def woff2(path):
    font = open(path, 'rb').read()
    at, places, start = 48, {}, 0

    def number():
        nonlocal at
        n = 0
        while True:
            b = font[at]; at += 1
            n = n << 7 | b & 127
            if b < 128: return n
    for _ in range(u16(font, 12)):
        flags = font[at]; at += 1
        if flags & 63 == 63: tag = font[at:at + 4].decode(); at += 4
        else: tag = KNOWN[flags & 63] if flags & 63 < len(KNOWN) else str(flags & 63)
        size = number()
        # The outlines are packed in a way of their own, and `loca` with them.
        if (tag in ('glyf', 'loca')) == (flags >> 6 == 0): size = number()
        places[tag] = (start, size); start += size
    packed = font[at:at + u32(font, 20)]
    data = bytearray(subprocess.run(['brotli', '-dc'], input=packed, stdout=subprocess.PIPE, check=True).stdout)
    assert len(data) == start and u32(font, 28) == 0 and u32(font, 40) == 0
    tables = {t: bytearray(data[o:o + n]) for t, (o, n) in places.items()}
    settle(tables)
    for t in ('cmap', 'hhea', 'OS/2'): data[places[t][0]:places[t][0] + places[t][1]] = tables[t]
    packed = subprocess.run(['brotli', '-c', '-q', '11', '-w', '22'], input=bytes(data), stdout=subprocess.PIPE, check=True).stdout
    out = bytearray(font[:at]) + packed
    out += b'\0' * (-len(out) % 4)
    struct.pack_into('>I', out, 8, len(out))
    struct.pack_into('>I', out, 20, len(packed))
    open(path, 'wb').write(out)


for face in ('Grenze', 'GrenzeGotisch'):
    ttf(f'{sys.argv[1]}/{face}.ttf')
    woff2(f'{sys.argv[1]}/{face}.woff2')
