#!/usr/bin/env python3
"""karabiner.json からレイヤーごとのキー配列図 (SVG) を生成する。

使い方: python3 scripts/render_layout.py
出力先: images/layer0.svg, images/layer1.svg, images/layer3.svg
"""

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "karabiner.json"
OUT_DIR = ROOT / "images"

# MacBook (US 配列) の物理キー。(key_code, 表示名, 幅[u])
ROWS = [
    [("grave_accent_and_tilde", "`", 1), ("1", "1", 1), ("2", "2", 1), ("3", "3", 1),
     ("4", "4", 1), ("5", "5", 1), ("6", "6", 1), ("7", "7", 1), ("8", "8", 1),
     ("9", "9", 1), ("0", "0", 1), ("hyphen", "-", 1), ("equal_sign", "=", 1),
     ("delete_or_backspace", "delete", 1.5)],
    [("tab", "tab", 1.5), ("q", "Q", 1), ("w", "W", 1), ("e", "E", 1), ("r", "R", 1),
     ("t", "T", 1), ("y", "Y", 1), ("u", "U", 1), ("i", "I", 1), ("o", "O", 1),
     ("p", "P", 1), ("open_bracket", "[", 1), ("close_bracket", "]", 1),
     ("backslash", "\\", 1)],
    [("caps_lock", "caps", 1.75), ("a", "A", 1), ("s", "S", 1), ("d", "D", 1),
     ("f", "F", 1), ("g", "G", 1), ("h", "H", 1), ("j", "J", 1), ("k", "K", 1),
     ("l", "L", 1), ("semicolon", ";", 1), ("quote", "'", 1),
     ("return_or_enter", "return", 1.75)],
    [("left_shift", "shift", 2.25), ("z", "Z", 1), ("x", "X", 1), ("c", "C", 1),
     ("v", "V", 1), ("b", "B", 1), ("n", "N", 1), ("m", "M", 1), ("comma", ",", 1),
     ("period", ".", 1), ("slash", "/", 1), ("right_shift", "shift", 2.25)],
    [("fn", "fn", 1), ("left_control", "control", 1), ("left_option", "option", 1),
     ("left_command", "command", 1.25), ("spacebar", "space", 5),
     ("right_command", "command", 1.25), ("right_option", "option", 1),
     ("left_arrow", "←", 1), ("up_arrow", "↑↓", 1), ("right_arrow", "→", 1)],
]

KEY_LABELS = {
    "grave_accent_and_tilde": "`", "hyphen": "-", "equal_sign": "=",
    "open_bracket": "[", "close_bracket": "]", "backslash": "\\",
    "semicolon": ";", "quote": "'", "comma": ",", "period": ".", "slash": "/",
    "delete_or_backspace": "⌫", "return_or_enter": "⏎", "tab": "tab",
    "escape": "esc", "spacebar": "space",
    "left_arrow": "←", "right_arrow": "→", "up_arrow": "↑", "down_arrow": "↓",
    "left_shift": "⇧", "right_shift": "⇧", "left_command": "⌘",
    "right_command": "⌘", "left_option": "⌥", "right_option": "⌥",
    "left_control": "⌃", "right_control": "⌃",
    "lang1": "かな", "lang2": "英数",
}
SHIFTED = {
    "1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "^", "7": "&",
    "8": "*", "9": "(", "0": ")", "hyphen": "_", "equal_sign": "+",
    "grave_accent_and_tilde": "~", "open_bracket": "{", "close_bracket": "}",
    "backslash": "|", "semicolon": ":", "quote": '"', "comma": "<",
    "period": ">", "slash": "?",
}
MOD_SYMBOLS = [("left_control", "⌃"), ("left_option", "⌥"),
               ("left_shift", "⇧"), ("left_command", "⌘")]
BUTTONS = {"button1": "左クリック", "button2": "右クリック"}

# 色
INK = "#1f2328"
MUTED = "#8c959f"
LINE = "#1f2328"
COLORS = {"layer1": "#2f81f7", "layer3": "#e8833a"}
DISABLED_FILL = "#eaeef2"
HELD_FILL = {"layer1": "#ddeaff", "layer3": "#fde8d7"}

U = 64          # 1u の幅 (px)
GAP = 6
PAD = 24
TITLE_H = 44
LEGEND_H = 36


def key_label(key_code, modifiers=()):
    mods = set(modifiers)
    if mods == {"left_shift"} and key_code in SHIFTED:
        return SHIFTED[key_code]
    base = KEY_LABELS.get(key_code, key_code.upper() if len(key_code) == 1 else key_code)
    prefix = "".join(sym for name, sym in MOD_SYMBOLS if name in mods)
    return prefix + base


def describe_events(events):
    """to 配列を表示用の文字列にする。"""
    parts = []
    for ev in events or []:
        if "set_variable" in ev:
            return ("layer", ev["set_variable"]["name"])
        if "pointing_button" in ev:
            parts.append(BUTTONS.get(ev["pointing_button"], ev["pointing_button"]))
        elif ev.get("key_code") == "vk_none":
            return ("disabled", None)
        elif "key_code" in ev:
            parts.append(key_label(ev["key_code"], ev.get("modifiers", [])))
    return ("text", " ".join(parts))


def describe(manip):
    if "to_if_alone" in manip or "to_if_held_down" in manip:
        _, tap = describe_events(manip.get("to_if_alone"))
        _, hold = describe_events(manip.get("to_if_held_down"))
        return {"kind": "tap_hold", "main": tap, "sub": f"長押し {hold}"}
    kind, value = describe_events(manip.get("to"))
    if kind == "layer":
        return {"kind": "layer", "main": value.replace("layer", "Layer "), "layer": value}
    if kind == "disabled":
        return {"kind": "disabled"}
    return {"kind": "text", "main": value}


def load_layers():
    data = json.loads(CONFIG.read_text())
    profile = next(p for p in data["profiles"] if p.get("selected"))
    layers = {}
    for rule in profile["complex_modifications"]["rules"]:
        for manip in rule["manipulators"]:
            layer = "layer0"
            for cond in manip.get("conditions", []):
                if cond.get("type") == "variable_if":
                    layer = cond["name"]
            layers.setdefault(layer, {})[manip["from"]["key_code"]] = describe(manip)
    return layers


def text_width(text, size):
    # 全角文字は半角のおよそ 2 倍の幅として見積もる
    return sum(1.0 if ord(ch) > 0x2E80 else 0.62 for ch in text) * size


def font_size(text, width):
    size = 22 if len(text) <= 2 else 17 if len(text) <= 4 else 13
    while size > 9 and text_width(text, size) > width - 10:
        size -= 1
    return size


def render(layer, layers, title):
    base = layers["layer0"]
    own = layers.get(layer, {}) if layer != "layer0" else base
    width = PAD * 2 + 14.5 * U
    height = PAD * 2 + TITLE_H + len(ROWS) * U + LEGEND_H
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
        f'viewBox="0 0 {width:.0f} {height:.0f}" '
        'font-family="-apple-system, BlinkMacSystemFont, \'Hiragino Sans\', \'Segoe UI\', sans-serif">',
        f'<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{PAD}" y="{PAD + 24}" font-size="22" font-weight="600" fill="{INK}">{escape(title)}</text>',
    ]
    y = PAD + TITLE_H
    for row in ROWS:
        x = PAD
        for code, physical, w in row:
            kw, kh = w * U - GAP, U - GAP
            info = own.get(code)
            inherited = False
            if info is None and layer != "layer0" and code in base:
                info, inherited = base[code], True
            fill, stroke, color, dash = "#ffffff", LINE, INK, ""
            main, sub = None, None
            if info is None:
                # 変更なし: 元のキーがそのまま入力される
                main, color, stroke = physical, MUTED, MUTED
            elif info["kind"] == "disabled":
                fill, stroke = DISABLED_FILL, MUTED
            elif info["kind"] == "layer":
                main = info["main"]
                c = COLORS.get(info["layer"], INK)
                if info["layer"] == layer:
                    fill, stroke, color, sub = HELD_FILL[layer], c, c, "押している間"
                else:
                    stroke, color = c, c
            else:
                main, sub = info["main"], info.get("sub")
            if inherited and info["kind"] != "layer":
                color, stroke, dash = MUTED, MUTED, ' stroke-dasharray="4 3"'
            if code == "up_arrow":
                main, color, stroke = "↑↓", MUTED, MUTED
            out.append(
                f'<rect x="{x + GAP / 2:.1f}" y="{y + GAP / 2:.1f}" width="{kw:.1f}" height="{kh:.1f}" '
                f'rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash}/>'
            )
            # 物理キー名 (左上の小さな文字)
            out.append(
                f'<text x="{x + GAP / 2 + 6:.1f}" y="{y + GAP / 2 + 13:.1f}" font-size="10" '
                f'fill="{MUTED}">{escape(physical)}</text>'
            )
            cx = x + w * U / 2
            if main:
                size = font_size(main, kw)
                my = y + U / 2 + size * 0.35 + (-5 if sub else 3)
                out.append(
                    f'<text x="{cx:.1f}" y="{my:.1f}" font-size="{size}" text-anchor="middle" '
                    f'fill="{color}">{escape(main)}</text>'
                )
            if sub:
                out.append(
                    f'<text x="{cx:.1f}" y="{y + U - GAP / 2 - 8:.1f}" font-size="{min(10, font_size(sub, kw))}" '
                    f'text-anchor="middle" fill="{color}">{escape(sub)}</text>'
                )
            x += w * U
        y += U
    legend = [("#ffffff", LINE, "", "割り当てあり"),
              ("#ffffff", MUTED, "", "元のキーのまま"),
              (DISABLED_FILL, MUTED, "", "無効")]
    if layer != "layer0":
        legend[1] = ("#ffffff", MUTED, ' stroke-dasharray="4 3"', "Layer 0 と同じ")
    lx, ly = PAD + GAP / 2, y + 16
    for fill, stroke, dash, label in legend:
        out.append(f'<rect x="{lx}" y="{ly}" width="18" height="18" rx="4" fill="{fill}" '
                   f'stroke="{stroke}" stroke-width="1.5"{dash}/>')
        out.append(f'<text x="{lx + 26}" y="{ly + 14}" font-size="13" fill="{INK}">{escape(label)}</text>')
        lx += 26 + text_width(label, 13) + 28
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    layers = load_layers()
    pages = {
        "layer0": "基本配列 (Layer 0)",
        "layer1": "Layer 1 (C を押している間)",
        "layer3": "Layer 3 (X を押している間)",
    }
    for layer, title in pages.items():
        path = OUT_DIR / f"{layer}.svg"
        path.write_text(render(layer, layers, title))
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
