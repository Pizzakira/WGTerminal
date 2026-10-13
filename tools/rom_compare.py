"""Compare the SSM VB3 "6x7" character EPROM with the glyph sources of the font.

The EPROM holds 128 characters of 16 bytes, one byte per scan line from the top of the cell;
bit 6 is the leftmost dot, bit 0 the seventh, the eighth dot of the cell is always dark.

usage: python tools/rom_compare.py rom.hex [--all]     (--all also draws the identical glyphs)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'font'))
import build  # noqa: E402


def load_rom(path):
    """Return {code: [10 strings of 8 chars]} for the 128 characters of a .hex dump."""
    rom = []
    for line in open(path):
        rom += [int(b, 16) for b in line.split()[1:]]
    if len(rom) != 2048:
        raise SystemExit(f'{path}: {len(rom)} bytes, expected 2048')
    chars = {}
    for code in range(128):
        data = rom[code * 16:code * 16 + 16]
        if any(data[build.ROWS:]) or any(b & 0x80 for b in data):
            raise SystemExit(f'character {code:02X} uses more than 7 dots by {build.ROWS} lines: {data}')
        chars[code] = [''.join('#' if b & (0x40 >> c) else '.' for c in range(7)) + '.' for b in data[:build.ROWS]]
    return chars


if __name__ == '__main__':
    rom, font = load_rom(sys.argv[1]), build.load_sources()
    same, diff = [], []
    for code in range(0x20, 0x7F):
        (same if rom[code] == font[code] else diff).append(code)
    print(f'{len(same)} of 95 glyphs identical: ' + ''.join(chr(c) for c in same))
    print(f'{len(diff)} different: ' + ' '.join(chr(c) for c in diff))
    for code in (range(0x20, 0x7F) if '--all' in sys.argv else diff):
        dots = sum(a != b for ra, rb in zip(rom[code], font[code]) for a, b in zip(ra, rb))
        print(f'\nU+{code:04X} {chr(code)}   EPROM      font   ({dots} dots differ)')
        for ra, rb in zip(rom[code], font[code]):
            print(f'         {ra}   {rb}')
