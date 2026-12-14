"""Render a compact, self-contained SVG. Color encodes sign, not magnitude."""
from html import escape


def draw(tokens, zh=False):
    def lang(en, cn):
        return cn if zh else en

    differences = {}
    for key in (f + n for n in '123' for f in 'ABCDEF'):
        p, c = tokens[key]['P'], tokens[key]['C']
        differences[key] = None if p is None else p - c
    valid = [k for k, d in differences.items() if d is not None]
    fewer = sum(differences[k] < 0 for k in valid)
    more = sum(differences[k] > 0 for k in valid)
    over_max = sum(tokens[k]['P'] > tokens[k]['M'] for k in valid)
    title = lang('Persistent minus matched Max', '持续组减去同配置 MAX')
    unit = lang('Difference in reported reasoning tokens per problem  /  P − C',
                '每道题所报告的推理 token 数之差  /  P − C')
    family = lang(['Colorings', 'Pairings', 'Grids', 'Permutations', 'Necklaces', 'Walks'],
                  ['正多边形着色', '顶点配对', '网格生成树', '错排', '二色珠串', '受限游走'])
    levels = lang(['Basic', 'Intermediate', 'High constraint'], ['基础', '进阶', '高约束'])
    footer = lang(f'Compared with plain Max (M), Persistent used more on {over_max} of {len(valid)} matched problems.',
                  f'换成普通 MAX（M）作对照，持续组在 {len(valid)} 道配对题中有 {over_max} 道用得更多。')
    note = lang('C3: no response', 'C3：未收到响应')
    ink, muted, teal, rust = '#12283B', '#426078', '#006454', '#9B3A13'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="494" viewBox="0 0 1140 494" role="img" aria-labelledby="title desc">',
           f'<title id="title">{title}</title>', f'<desc id="desc">{unit}. {fewer} negative, {more} positive. {note}. {footer}</desc>',
           '<rect width="1140" height="494" rx="18" fill="#F7FAFC"/>',
           '<g font-family="Arial, Microsoft YaHei, Noto Sans CJK SC, sans-serif">']

    def text(x, y, value, size, color=ink, weight=400, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}" fill="{color}">{escape(value)}</text>')

    text(34, 54, title, 35, weight=700)
    text(35, 88, unit, 21, muted)
    text(925, 57, lang(f'{fewer} lower', f'{fewer} 道更少'), 24, teal, 700, 'end')
    text(1104, 57, lang(f'{more} higher', f'{more} 道更多'), 24, rust, 700, 'end')
    svg.append('<path d="M34 112 H1106 M34 421 H1106" stroke="#C7D6E0" stroke-width="2"/>')
    for col, label in enumerate(family):
        x = 292 + col * 148
        text(x, 143, 'ABCDEF'[col], 18, muted, 700, 'middle')
        text(x, 169, label, 19, ink, 700, 'middle')
        for row in range(3):
            y = 187 + row * 75
            d = differences['ABCDEF'[col] + str(row + 1)]
            bg, fg, label = '#E5EBF0', muted, '—'
            if d is not None:
                bg, fg = ('#D3F0E7', teal) if d < 0 else ('#FCE3D3', rust) if d > 0 else (bg, fg)
                label = f'{d:+d}'.replace('-', '−') if d else '0'
            svg.append(f'<rect x="{x - 69}" y="{y}" width="138" height="65" rx="8" fill="{bg}"/>')
            text(x, y + 43, label, 30, fg, 700, 'middle')
    for i, level in enumerate(levels):
        y = 227 + 75 * i
        text(34, y, str(i + 1), 20, muted, 700)
        text(64, y, level, 20, weight=700)
    text(34, 465, footer, 21, ink, 700)
    text(1106, 465, note, 19, muted, anchor='end')
    return '\n'.join(svg + ['</g>', '</svg>', ''])
