#!/usr/bin/env python3
"""Build site/themes.json from the Omarchy theme colours (+ our own themes).

Sources:
  themes_src/omarchy/<name>/colors.toml   — copied from github.com/basecamp/omarchy/themes
  custom palettes below                    — 'astro' (matches Nathan's X profile) and 'red-rising' (his Omarchy theme)
Output: site/themes.json  ->  [{id,name,credit,mode,colors:{ink,ink2,ink3,bone,bone2,dim,acid,signal,olive,
                               cMm27,cMm3,cGlm,cDs,cClaude,cUnknown,cOther}}]
"""
import json, pathlib, colorsys, re

D = pathlib.Path(__file__).resolve().parent
SRC = D / 'themes_src' / 'omarchy'

CUSTOM = [
    {
        'id': 'astro', 'name': 'Astro', 'credit': 'Nathan\'s X profile', 'mode': 'dark',
        # sampled from the X banner (rainforest sunlight) + avatar (marble bust on slate)
        'palette': {
            'accent': '#D9BE72', 'selection': '#1E2A18', 'muted': '#6E7560',
            'background': '#0B110C', 'dark_background': '#070B07', 'lighter_background': '#141B13',
            'foreground': '#F2EAD6', 'light_foreground': '#D9C9AE', 'dark_foreground': '#9AA08A',
            'bright_foreground': '#F7F0E2',
            'red': '#C9683F', 'orange': '#B98A52', 'yellow': '#E3C680', 'green': '#8AA062',
            'cyan': '#7FA3A3', 'blue': '#6C86A0', 'magenta': '#A77983', 'brown': '#7A6238',
        },
    },
    {
        'id': 'red-rising', 'name': 'Red Rising', 'credit': 'Nathan\'s Omarchy theme', 'mode': 'dark',
        'palette': {
            'accent': '#D2543A', 'selection': '#2A1B16', 'muted': '#4A3A30',
            'background': '#140D0B', 'dark_background': '#0F0908', 'lighter_background': '#231614',
            'foreground': '#E8DCC8', 'light_foreground': '#C8B8A3', 'dark_foreground': '#8D7869',
            'bright_foreground': '#F2E7D5',
            'red': '#C0392B', 'orange': '#B06A34', 'yellow': '#C8955E', 'green': '#7D9264',
            'cyan': '#7C9EA3', 'blue': '#6B84A6', 'magenta': '#A06B7E', 'brown': '#7A5038',
        },
    },
]

OMARCHY_NAMES = {
    'tokyo-night': 'Tokyo Night', 'rose-pine': 'Rosé Pine', 'catppuccin-latte': 'Catppuccin Latte',
    'flexoki-light': 'Flexoki Light', 'anduril-bluechip': 'Anduril Bluechip', 'jade-horse': 'Jade Horse',
    'last-horizon': 'Last Horizon', 'matte-black': 'Matte Black', 'hackerman': 'Hackerman',
}


def parse_toml(text):
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith('#'):
            continue
        m = re.match(r'^([A-Za-z0-9_]+)\s*=\s*"([^"]*)"', line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def hex2rgb(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(r, g, b):
    return '#%02X%02X%02X' % (max(0, min(255, round(r))), max(0, min(255, round(g))), max(0, min(255, round(b))))


def lum(h):
    r, g, b = [c / 255 for c in hex2rgb(h)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def mix(a, b, t):
    ra, ga, ba = hex2rgb(a); rb, gb, bb = hex2rgb(b)
    return rgb2hex(ra + (rb - ra) * t, ga + (gb - ga) * t, ba + (bb - ba) * t)


def ensure(hexc, bg, against, ratio):
    """Nudge colour toward black or white (toward `against`) until it meets ratio on bg."""
    if contrast(hexc, bg) >= ratio:
        return hexc
    for i in range(1, 21):
        c = mix(hexc, against, i / 20)
        if contrast(c, bg) >= ratio:
            return c
    return against


def hue(h):
    r, g, b = [c / 255 for c in hex2rgb(h)]
    return colorsys.rgb_to_hsv(r, g, b)[0]


def hue_dist(a, b):
    d = abs(hue(a) - hue(b))
    return min(d, 1 - d)


def build(theme_id, name, credit, mode, p):
    bg = p['background']
    fg = p.get('bright_foreground') or p.get('foreground')
    # backgrounds
    ink2 = p.get('dark_background') or mix(bg, '#000000', 0.25)
    ink3 = p.get('lighter_background') or mix(bg, fg, 0.10)
    bone = fg
    bone2 = p.get('light_foreground') or mix(fg, bg, 0.20)
    # dim: aim for >= 4.6:1; fall back to dark_foreground nudged toward fg
    dim = p.get('dark_foreground') or mix(fg, bg, 0.45)
    dim = ensure(dim, bg, fg, 4.6)
    # accent: aim for >= 4.5:1 on bg (used for big type / highlights)
    acid = ensure(p['accent'], bg, '#FFFFFF' if lum(bg) < 0.4 else '#000000', 4.5)
    # signal: a strongly contrasting second accent, different hue from the accent
    order = ['red', 'orange', 'magenta', 'yellow', 'cyan', 'green']
    signal = None
    for k in order:
        c = p.get(k)
        if not c:
            continue
        if hue_dist(c, p['accent']) > 0.06 and contrast(c, bg) >= 4.0:
            signal = c
            break
    if signal is None:
        k = 'orange' if hue_dist(p.get('orange', '#cc7733'), p['accent']) > 0.1 else 'yellow'
        signal = ensure(p.get(k, p['accent']), bg, '#FFFFFF' if lum(bg) < 0.4 else '#000000', 4.0)

    def chart(key, fallback):
        c = p.get(key) or fallback
        return ensure(c, bg, '#FFFFFF' if lum(bg) < 0.4 else '#000000', 3.0)

    colors = {
        'ink': bg, 'ink2': ink2, 'ink3': ink3,
        'bone': bone, 'bone2': bone2, 'dim': dim,
        'acid': acid, 'signal': signal,
        'olive': chart('green', acid),
        'cMm27': chart('blue', dim), 'cMm3': acid, 'cGlm': chart('green', acid),
        'cDs': bone, 'cClaude': chart('magenta', signal),
        'cUnknown': mix(bg, fg, 0.12), 'cOther': chart('brown', mix(bg, fg, 0.3)),
        'selection': p.get('selection') or mix(bg, acid, 0.2),
    }
    return {'id': theme_id, 'name': name, 'credit': credit, 'mode': mode, 'colors': colors}


themes = []
for t in CUSTOM:
    themes.append(build(t['id'], t['name'], t['credit'], t['mode'], t['palette']))

if SRC.exists():
    for f in sorted(SRC.glob('*/colors.toml')):
        tid = f.parent.name
        p = parse_toml(f.read_text())
        name = OMARCHY_NAMES.get(tid, ' '.join(w.capitalize() for w in tid.split('-')))
        themes.append(build(tid, name, 'Omarchy', p.get('mode', 'dark'), p))
else:
    # bundled palettes (themes_source.json = omarchy colors.toml fields)
    src = json.loads((D / 'themes_source.json').read_text())
    for tid, p in sorted(src.items()):
        name = OMARCHY_NAMES.get(tid, ' '.join(w.capitalize() for w in tid.split('-')))
        themes.append(build(tid, name, 'Omarchy', p.get('mode', 'dark'), p))

out = D / 'site' / 'themes.json'
out.write_text(json.dumps(themes, ensure_ascii=False, indent=1))
print('wrote', out, len(themes), 'themes')
for t in themes[:6]:
    c = t['colors']
    print(f"{t['id']:16s} bg {c['ink']} fg {c['bone']} accent {c['acid']} signal {c['signal']} contrast a {contrast(c['acid'], c['ink']):.1f} fg {contrast(c['bone'], c['ink']):.1f}")
# report low contrast themes
for t in themes:
    c = t['colors']
    cf, ca = contrast(c['bone'], c['ink']), contrast(c['acid'], c['ink'])
    if cf < 6 or ca < 3.8:
        print('LOW', t['id'], round(cf, 1), round(ca, 1))
