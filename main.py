# -*- coding: utf-8 -*-
import json
import os
import sys
import time
import pygame

from sysinfo import (
    CpuMonitor,
    NetMonitor,
    ProcessCollector,
    close_process,
    format_speed,
    get_battery_info,
    get_cpu_freq_mhz,
    get_cpu_temp_c,
    get_disk_info,
    get_load_avg,
    get_mem_info,
    get_uptime_str,
)

APP_NAME = "HL Top"
WIDTH = 640
HEIGHT = 480

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "hltop_config.json")
MUSIC_PATH = os.path.join(BASE_DIR, "music.mp3")
FONT_CANDIDATES = [
    os.path.join(BASE_DIR, "fonte.ttf"),
    os.path.join(BASE_DIR, "HackNerdFontMono-Regular.ttf"),
    os.path.join(BASE_DIR, "HackNerdFont-Regular.ttf"),
    os.path.join(BASE_DIR, "font.ttf"),
    "/usr/share/fonts/truetype/nerd-fonts/HackNerdFontMono-Regular.ttf",
    "/usr/share/fonts/TTF/HackNerdFontMono-Regular.ttf",
]
LOG_PATH = os.path.join(BASE_DIR, "LOG.log")
MAX_LOG_BYTES = 262144
STATUS_TIMEOUT_SEC = 3.0
DOUBLE_TAP_SEC = 0.55
AXIS_THRESHOLD = 0.7
AXIS_COOLDOWN_SEC = 0.35
DEFAULT_STATUS_MSG = "X: kill | Y: audio | L2: theme | L: sort | R: kernel | R2: filter | B: quit"

PALETTES = [
    {
        "name": "Primary Red",
        "bg": (0, 0, 0),
        "primary": (235, 35, 50),
        "primary_dim": (110, 15, 25),
        "secondary": (255, 165, 0),
        "accent_cyan": (0, 225, 255),
        "accent_green": (50, 235, 110),
        "accent_magenta": (245, 65, 215),
        "accent_yellow": (255, 230, 45),
        "dot_off": (45, 20, 25),
        "text": (245, 245, 245),
        "muted": (145, 145, 160),
        "select_bg": (95, 15, 25),
        "modal_bg": (18, 18, 24),
    },
    {
        "name": "Cyan & Crimson",
        "bg": (0, 0, 0),
        "primary": (220, 30, 70),
        "primary_dim": (90, 15, 35),
        "secondary": (0, 210, 255),
        "accent_cyan": (0, 255, 200),
        "accent_green": (120, 255, 80),
        "accent_magenta": (255, 90, 150),
        "accent_yellow": (255, 215, 60),
        "dot_off": (30, 35, 50),
        "text": (240, 248, 255),
        "muted": (140, 155, 175),
        "select_bg": (115, 20, 45),
        "modal_bg": (16, 20, 28),
    },
    {
        "name": "Emerald & Ruby",
        "bg": (0, 0, 0),
        "primary": (230, 40, 40),
        "primary_dim": (85, 20, 25),
        "secondary": (30, 230, 130),
        "accent_cyan": (70, 200, 255),
        "accent_green": (60, 255, 140),
        "accent_magenta": (255, 110, 190),
        "accent_yellow": (250, 225, 55),
        "dot_off": (25, 45, 35),
        "text": (245, 250, 245),
        "muted": (140, 160, 150),
        "select_bg": (120, 25, 30),
        "modal_bg": (14, 22, 18),
    },
    {
        "name": "Gold & Scarlet",
        "bg": (0, 0, 0),
        "primary": (240, 45, 35),
        "primary_dim": (100, 25, 15),
        "secondary": (255, 210, 30),
        "accent_cyan": (60, 220, 255),
        "accent_green": (90, 240, 110),
        "accent_magenta": (255, 80, 140),
        "accent_yellow": (255, 240, 80),
        "dot_off": (50, 35, 20),
        "text": (255, 250, 235),
        "muted": (165, 150, 130),
        "select_bg": (125, 30, 20),
        "modal_bg": (22, 18, 14),
    },
    {
        "name": "Violet & Blood",
        "bg": (0, 0, 0),
        "primary": (235, 30, 60),
        "primary_dim": (95, 15, 35),
        "secondary": (185, 85, 255),
        "accent_cyan": (50, 240, 255),
        "accent_green": (80, 250, 130),
        "accent_magenta": (255, 70, 195),
        "accent_yellow": (255, 225, 50),
        "dot_off": (40, 20, 50),
        "text": (248, 242, 255),
        "muted": (155, 140, 175),
        "select_bg": (110, 20, 55),
        "modal_bg": (20, 14, 26),
    },
    {
        "name": "Dracula",
        "bg": (40, 42, 54),
        "primary": (255, 121, 198),
        "primary_dim": (68, 71, 90),
        "secondary": (189, 147, 249),
        "accent_cyan": (139, 233, 253),
        "accent_green": (80, 250, 123),
        "accent_magenta": (255, 121, 198),
        "accent_yellow": (241, 250, 140),
        "dot_off": (56, 58, 76),
        "text": (248, 248, 242),
        "muted": (98, 114, 164),
        "select_bg": (68, 71, 90),
        "modal_bg": (33, 34, 44),
    },
    {
        "name": "Nord",
        "bg": (46, 52, 64),
        "primary": (136, 192, 208),
        "primary_dim": (59, 66, 82),
        "secondary": (129, 161, 193),
        "accent_cyan": (143, 188, 187),
        "accent_green": (163, 190, 140),
        "accent_magenta": (180, 142, 173),
        "accent_yellow": (235, 203, 139),
        "dot_off": (67, 76, 94),
        "text": (236, 239, 244),
        "muted": (143, 156, 178),
        "select_bg": (67, 76, 94),
        "modal_bg": (36, 41, 51),
    },
    {
        "name": "Gruvbox Dark",
        "bg": (40, 40, 40),
        "primary": (254, 128, 25),
        "primary_dim": (60, 56, 54),
        "secondary": (250, 189, 47),
        "accent_cyan": (131, 165, 152),
        "accent_green": (184, 187, 38),
        "accent_magenta": (211, 134, 155),
        "accent_yellow": (250, 189, 47),
        "dot_off": (80, 73, 69),
        "text": (235, 219, 178),
        "muted": (168, 153, 132),
        "select_bg": (80, 73, 69),
        "modal_bg": (29, 32, 33),
    },
    {
        "name": "Catppuccin Mocha",
        "bg": (30, 30, 46),
        "primary": (203, 166, 247),
        "primary_dim": (49, 50, 68),
        "secondary": (245, 194, 231),
        "accent_cyan": (137, 220, 235),
        "accent_green": (166, 227, 161),
        "accent_magenta": (243, 139, 168),
        "accent_yellow": (249, 226, 175),
        "dot_off": (69, 71, 90),
        "text": (205, 214, 244),
        "muted": (147, 153, 178),
        "select_bg": (69, 71, 90),
        "modal_bg": (24, 24, 37),
    },
    {
        "name": "Tokyo Night",
        "bg": (26, 27, 38),
        "primary": (122, 162, 247),
        "primary_dim": (41, 46, 66),
        "secondary": (187, 154, 247),
        "accent_cyan": (125, 207, 255),
        "accent_green": (158, 206, 106),
        "accent_magenta": (247, 118, 142),
        "accent_yellow": (224, 175, 104),
        "dot_off": (52, 59, 88),
        "text": (192, 202, 245),
        "muted": (86, 95, 137),
        "select_bg": (51, 70, 124),
        "modal_bg": (22, 22, 30),
    },
    {
        "name": "Monokai Pro",
        "bg": (45, 42, 46),
        "primary": (255, 97, 136),
        "primary_dim": (64, 62, 65),
        "secondary": (255, 216, 102),
        "accent_cyan": (120, 220, 232),
        "accent_green": (169, 220, 118),
        "accent_magenta": (171, 157, 242),
        "accent_yellow": (252, 152, 103),
        "dot_off": (73, 72, 62),
        "text": (252, 252, 250),
        "muted": (147, 146, 147),
        "select_bg": (73, 72, 62),
        "modal_bg": (34, 31, 34),
    },
    {
        "name": "Solarized Dark",
        "bg": (0, 43, 54),
        "primary": (38, 139, 210),
        "primary_dim": (7, 54, 66),
        "secondary": (42, 161, 152),
        "accent_cyan": (42, 161, 152),
        "accent_green": (133, 153, 0),
        "accent_magenta": (211, 54, 130),
        "accent_yellow": (181, 137, 0),
        "dot_off": (24, 68, 80),
        "text": (238, 232, 213),
        "muted": (131, 148, 150),
        "select_bg": (7, 54, 66),
        "modal_bg": (0, 33, 43),
    },
]

SORT_MODES = ["CPU", "MEM", "PID", "NAME"]

FILTER_MODES = [
    ("ALL", None),
    ("PY", "python"),
    ("RETRO", "retro"),
    ("SH", "sh"),
    ("SDL", "sdl"),
]

# 9 = Tab (L2) -> cycle theme; 8 = Backspace (R2) -> filter
KEY_ACTIONS = {
    273: "UP",
    274: "DOWN",
    32: "A",
    306: "B",
    304: "X",
    308: "MUTE",
    9: "THEME",
    118: "THEME",
    8: "FILTER",
    102: "FILTER",
    116: "KTHREAD",
    13: "INFO",
    305: "HELP",
    109: "MUTE",
}

JOY_ACTIONS = {
    8: "THEME",
    9: "FILTER",
    10: "THEME",
    11: "FILTER",
}

JOY_AXIS_ACTIONS = {
    2: "THEME",
    5: "FILTER",
}


def _find_font_path():
    for path in FONT_CANDIDATES:
        if os.path.isfile(path):
            return path
    return None


def _load_font(font_path, size):
    if font_path:
        try:
            return pygame.font.Font(font_path, size)
        except Exception:
            pass
    try:
        return pygame.font.Font(pygame.font.get_default_font(), size)
    except Exception:
        return pygame.font.SysFont(None, size)


def _trim_log_if_needed(path, max_bytes=MAX_LOG_BYTES):
    try:
        if not os.path.isfile(path):
            return
        size = os.path.getsize(path)
        if size <= max_bytes:
            return
        keep_from = size - (max_bytes // 2)
        with open(path, "rb") as f:
            f.seek(keep_from)
            tail = f.read()
        nl = tail.find("\n")
        if nl != -1:
            tail = tail[nl + 1 :]
        with open(path, "wb") as f:
            f.write(tail)
    except Exception:
        pass


def log_input_event(event):
    try:
        line = None
        if event.type == pygame.KEYDOWN:
            line = "EVT KEYDOWN key=%s mod=%s\n" % (event.key, event.mod)
        elif event.type == pygame.JOYBUTTONDOWN:
            line = "EVT JOYBTN joy=%s btn=%s\n" % (event.joy, event.button)
        elif event.type == pygame.JOYHATMOTION:
            line = "EVT JOYHAT joy=%s hat=%s val=%s\n" % (event.joy, event.hat, event.value)
        elif event.type == pygame.JOYAXISMOTION and abs(event.value) > 0.5:
            line = "EVT JOYAXIS joy=%s axis=%s val=%.2f\n" % (
                event.joy,
                event.axis,
                event.value,
            )
        if line:
            _trim_log_if_needed(LOG_PATH, MAX_LOG_BYTES)
            lf = open(LOG_PATH, "a")
            lf.write(line)
            lf.flush()
            lf.close()
    except Exception:
        pass


def load_saved_config():
    cfg = {
        "palette_idx": 0,
        "sort_idx": 0,
        "sort_desc": True,
        "hide_kthreads": False,
        "filter_idx": 0,
        "mute_music": False,
    }
    try:
        if os.path.isfile(CONFIG_PATH):
            with open(CONFIG_PATH, "r") as f:
                data = json.load(f)
            p_idx = int(data.get("palette_idx", 0))
            if 0 <= p_idx < len(PALETTES):
                cfg["palette_idx"] = p_idx
            s_idx = int(data.get("sort_idx", 0))
            if 0 <= s_idx < len(SORT_MODES):
                cfg["sort_idx"] = s_idx
            f_idx = int(data.get("filter_idx", 0))
            if 0 <= f_idx < len(FILTER_MODES):
                cfg["filter_idx"] = f_idx
            cfg["sort_desc"] = bool(data.get("sort_desc", True))
            cfg["hide_kthreads"] = bool(data.get("hide_kthreads", False))
            cfg["mute_music"] = bool(data.get("mute_music", False))
    except Exception:
        pass
    return cfg


def save_config(palette_idx, sort_idx, sort_desc, hide_kthreads, filter_idx, mute_music):
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump(
                {
                    "palette_idx": int(palette_idx),
                    "sort_idx": int(sort_idx),
                    "sort_desc": bool(sort_desc),
                    "hide_kthreads": bool(hide_kthreads),
                    "filter_idx": int(filter_idx),
                    "mute_music": bool(mute_music),
                },
                f,
            )
    except Exception:
        pass


def _init_mixer_for_music():
    rates = [48000, 44100, 22050]
    for freq in rates:
        try:
            if pygame.mixer.get_init():
                pygame.mixer.quit()
            pygame.mixer.init(frequency=freq, size=-16, channels=2, buffer=1024)
            if pygame.mixer.get_init():
                return True
        except Exception:
            continue
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        return pygame.mixer.get_init() is not None
    except Exception:
        return False


def init_optional_music(muted):
    if not os.path.isfile(MUSIC_PATH):
        return False
    try:
        if not _init_mixer_for_music():
            return False
        pygame.mixer.music.load(MUSIC_PATH)
        pygame.mixer.music.set_volume(0.0 if muted else 0.7)
        pygame.mixer.music.play(-1)
        return True
    except Exception:
        return False


def stop_optional_music():
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.quit()
    except Exception:
        pass


def draw_htop_bar(surface, x, y, w, h, pct, fill_color, empty_color, bracket_color):
    pct = max(0.0, min(100.0, pct))

    bw = 5
    pygame.draw.rect(surface, bracket_color, (x, y, 2, h))
    pygame.draw.rect(surface, bracket_color, (x, y, bw, 2))
    pygame.draw.rect(surface, bracket_color, (x, y + h - 2, bw, 2))

    rx = x + w - 2
    pygame.draw.rect(surface, bracket_color, (rx, y, 2, h))
    pygame.draw.rect(surface, bracket_color, (x + w - bw, y, bw, 2))
    pygame.draw.rect(surface, bracket_color, (x + w - bw, y + h - 2, bw, 2))

    inner_x = x + 6
    inner_w = w - 12
    tick_w = 2
    gap_w = 2
    step = tick_w + gap_w
    total_ticks = max(1, inner_w // step)
    active_ticks = int(round((pct / 100.0) * total_ticks))

    for i in range(total_ticks):
        tx = inner_x + (i * step)
        col = fill_color if i < active_ticks else empty_color
        pygame.draw.rect(surface, col, (tx, y + 3, tick_w, h - 6))


def draw_battery_dots(surface, x, y, pct, on_color, off_color, bracket_color):
    has_bat = pct is not None
    valid_pct = 0 if not has_bat else max(0, min(100, int(pct)))

    cols = 50
    rows = 2
    dot_size = 4
    gap_x = 3
    gap_y = 3

    box_w = (cols * (dot_size + gap_x)) - gap_x + 10
    box_h = (rows * (dot_size + gap_y)) - gap_y + 8

    pygame.draw.rect(surface, bracket_color, (x, y, box_w, box_h), 1)
    pygame.draw.rect(surface, bracket_color, (x + box_w, y + (box_h // 2) - 4, 3, 8))

    start_x = x + 5
    start_y = y + 4

    for idx in range(100):
        col_i = idx // rows
        row_i = idx % rows
        dx = start_x + col_i * (dot_size + gap_x)
        dy = start_y + row_i * (dot_size + gap_y)
        color = on_color if (has_bat and idx < valid_pct) else off_color
        pygame.draw.rect(surface, color, (dx, dy, dot_size, dot_size))


def draw_sparkline(surface, x, y, w, h, values, bar_color, bg_color, border_color):
    pygame.draw.rect(surface, bg_color, (x, y, w, h))
    pygame.draw.rect(surface, border_color, (x, y, w, h), 1)
    if not values:
        return
    n = len(values)
    step = max(2, (w - 4) // max(1, n))
    bw = max(1, step - 1)
    max_items = (w - 4) // step
    recent = values[-max_items:] if max_items > 0 else values
    for i, val in enumerate(recent):
        v = max(0.0, min(100.0, float(val)))
        bh = max(1, int((v / 100.0) * (h - 4)))
        bx = x + 2 + (i * step)
        by = y + h - 2 - bh
        pygame.draw.rect(surface, bar_color, (bx, by, bw, bh))


def draw_scrollbar(surface, x, y, w, h, total_items, visible_items, scroll_offset, pal):
    pygame.draw.rect(surface, pal["dot_off"], (x, y, w, h))
    pygame.draw.rect(surface, pal["primary_dim"], (x, y, w, h), 1)
    if total_items <= visible_items or total_items <= 0:
        pygame.draw.rect(surface, pal["primary"], (x + 1, y + 1, w - 2, h - 2))
        return
    thumb_h = max(12, int((float(visible_items) / float(total_items)) * (h - 2)))
    max_scroll = max(1, total_items - visible_items)
    ratio = float(min(scroll_offset, max_scroll)) / float(max_scroll)
    thumb_y = y + 1 + int(ratio * ((h - 2) - thumb_h))
    pygame.draw.rect(surface, pal["primary"], (x + 1, thumb_y, w - 2, thumb_h))


def draw_confirm_modal(surface, pal, font_title, font_body, font_small, proc, force_kill):
    mw, mh = 540, 224
    mx = (WIDTH - mw) // 2
    my = (HEIGHT - mh) // 2

    border_col = pal["accent_yellow"] if force_kill else pal["primary"]

    pygame.draw.rect(surface, pal["modal_bg"], (mx, my, mw, mh))
    pygame.draw.rect(surface, border_col, (mx, my, mw, mh), 3)
    pygame.draw.rect(surface, pal["primary_dim"], (mx + 3, my + 3, mw - 6, 36))

    modo_txt = "FORCE KILL PROCESS (SIGKILL)" if force_kill else "CLOSE APP / PROCESS?"
    lbl_top = font_body.render(modo_txt, True, pal["text"])
    surface.blit(lbl_top, (mx + 14, my + 11))

    lbl_proc = font_title.render(
        "PID %d - %s" % (proc["pid"], proc["name"]), True, pal["accent_yellow"]
    )
    surface.blit(lbl_proc, (mx + 14, my + 50))

    short_cmd = proc["cmd"][:50] + ("..." if len(proc["cmd"]) > 50 else "")
    lbl_cmd = font_body.render(short_cmd, True, pal["muted"])
    surface.blit(lbl_cmd, (mx + 14, my + 84))

    hint_x = font_small.render(
        "Press [X] again to toggle between normal and SIGKILL",
        True,
        pal["accent_magenta"],
    )
    surface.blit(hint_x, (mx + 14, my + 118))

    acao_a = "[A] Force SIGKILL" if force_kill else "[A] Confirm and close"
    lbl_a = font_body.render(acao_a, True, pal["accent_green"])
    lbl_b = font_body.render("[B] Cancel", True, pal["accent_cyan"])
    surface.blit(lbl_a, (mx + 14, my + 158))
    surface.blit(lbl_b, (mx + 310, my + 158))


def draw_info_modal(surface, pal, font_title, font_body, font_small, proc):
    mw, mh = 580, 265
    mx = (WIDTH - mw) // 2
    my = (HEIGHT - mh) // 2

    pygame.draw.rect(surface, pal["modal_bg"], (mx, my, mw, mh))
    pygame.draw.rect(surface, pal["accent_cyan"], (mx, my, mw, mh), 3)
    pygame.draw.rect(surface, pal["primary_dim"], (mx + 3, my + 3, mw - 6, 36))

    lbl_top = font_body.render("PROCESS DETAILS", True, pal["text"])
    surface.blit(lbl_top, (mx + 14, my + 11))

    lbl_name = font_title.render(
        "%s (PID %d)" % (proc["name"], proc["pid"]), True, pal["accent_yellow"]
    )
    surface.blit(lbl_name, (mx + 14, my + 48))

    stats_line = "PPID: %d  |  State: %s  |  CPU: %.1f%%  |  RAM: %.1fMB (%.1f%%)" % (
        proc["ppid"],
        proc["state"],
        proc["cpu"],
        proc["mem_mb"],
        proc.get("mem_pct", 0.0),
    )
    surface.blit(font_small.render(stats_line, True, pal["accent_green"]), (mx + 14, my + 84))

    extra_line = "UID: %d  |  Threads: %d  |  Nice: %d" % (
        proc.get("uid", -1),
        proc.get("threads", 1),
        proc.get("nice", 0),
    )
    surface.blit(font_small.render(extra_line, True, pal["accent_cyan"]), (mx + 14, my + 106))

    cmd = proc["cmd"]
    line1 = cmd[:62]
    line2 = cmd[62:124] + ("..." if len(cmd) > 124 else "")
    surface.blit(font_small.render("CMD: " + line1, True, pal["text"]), (mx + 14, my + 134))
    if line2:
        surface.blit(font_small.render("     " + line2, True, pal["muted"]), (mx + 14, my + 154))

    surface.blit(font_body.render("[X] Kill process", True, pal["primary"]), (mx + 14, my + 210))
    surface.blit(font_body.render("[B] Back", True, pal["accent_cyan"]), (mx + 360, my + 210))


def draw_help_modal(surface, pal, font_title, font_body, font_small):
    mw, mh = 580, 310
    mx = (WIDTH - mw) // 2
    my = (HEIGHT - mh) // 2

    pygame.draw.rect(surface, pal["modal_bg"], (mx, my, mw, mh))
    pygame.draw.rect(surface, pal["primary"], (mx, my, mw, mh), 3)
    pygame.draw.rect(surface, pal["primary_dim"], (mx + 3, my + 3, mw - 6, 36))

    surface.blit(font_body.render("HL TOP SHORTCUTS", True, pal["text"]), (mx + 14, my + 11))
    surface.blit(font_title.render("CONTROLS", True, pal["accent_yellow"]), (mx + 14, my + 46))

    lines = [
        ("Up / Down", "Navigate process list", pal["accent_cyan"]),
        ("X (or 2x X)", "Kill process (2x X = force SIGKILL)", pal["primary"]),
        ("Y", "Mute or unmute music.mp3 (if present)", pal["secondary"]),
        ("L2 / Tab", "Cycle and save color theme", pal["accent_yellow"]),
        ("L", "Cycle sort / direction (CPU/MEM/PID/NAME)", pal["accent_green"]),
        ("R", "Hide or show kernel threads [...]", pal["accent_magenta"]),
        ("R2 / Backsp", "Cycle quick filter (ALL/PY/RETRO/SH/SDL)", pal["accent_cyan"]),
        ("Start", "Open details for selected process", pal["accent_yellow"]),
        ("Select", "Open or close this shortcuts screen", pal["accent_cyan"]),
        ("B", "Back / Cancel / Quit HL Top", pal["text"]),
    ]

    for idx, (key_txt, desc_txt, col) in enumerate(lines):
        ly = my + 74 + (idx * 20)
        surface.blit(font_small.render("%-14s" % key_txt, True, col), (mx + 16, ly))
        surface.blit(font_small.render(desc_txt, True, pal["muted"]), (mx + 145, ly))

    surface.blit(
        font_small.render("Press [B] or [Select] to close", True, pal["accent_cyan"]),
        (mx + 16, my + mh - 24),
    )


def _matches_filter(proc, needle):
    if not needle:
        return True
    q = needle.lower()
    return (q in proc["name"].lower()) or (q in proc["cmd"].lower())


def enrich_and_sort_processes(procs, sort_mode, sort_desc, total_ram_mb, filter_needle=None):
    filtered = [p for p in procs if _matches_filter(p, filter_needle)]
    safe_total = max(1.0, float(total_ram_mb))
    for p in filtered:
        p["mem_pct"] = (float(p["mem_mb"]) / safe_total) * 100.0

    if sort_mode == "CPU":
        key_fn = lambda p: (p["cpu"], p["mem_mb"], -p["pid"])
    elif sort_mode == "MEM":
        key_fn = lambda p: (p["mem_mb"], p["cpu"], -p["pid"])
    elif sort_mode == "NAME":
        key_fn = lambda p: (p["name"].lower(), -p["pid"])
    else:
        key_fn = lambda p: (p["pid"],)

    return sorted(filtered, key=key_fn, reverse=sort_desc)


def main():
    _trim_log_if_needed(LOG_PATH, MAX_LOG_BYTES)
    pygame.init()
    pygame.joystick.init()
    for i in range(pygame.joystick.get_count()):
        try:
            js = pygame.joystick.Joystick(i)
            js.init()
        except Exception:
            pass

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(APP_NAME)
    clock = pygame.time.Clock()

    font_path = _find_font_path()
    font_title = _load_font(font_path, 24)
    font_body = _load_font(font_path, 18)
    font_small = _load_font(font_path, 15)

    cfg = load_saved_config()
    app_state = {
        "palette_idx": cfg["palette_idx"],
        "sort_idx": cfg["sort_idx"],
        "sort_desc": cfg["sort_desc"],
        "hide_kthreads": cfg["hide_kthreads"],
        "filter_idx": cfg["filter_idx"],
        "mute_music": cfg["mute_music"],
    }

    music_loaded = init_optional_music(app_state["mute_music"])

    used_mb, total_mb, mem_pct, _, _ = get_mem_info()

    cpu_mon = CpuMonitor()
    net_mon = NetMonitor()
    proc_collector = ProcessCollector()

    cpu_pct = cpu_mon.update()
    cpu_history = [cpu_pct]
    total_bps, dl_bps, ul_bps = net_mon.update()

    proc_stats = {"state_counts": {}, "total_found": 0}

    def do_refresh_procs(ticks_diff, current_total_mb):
        raw, counts, found = proc_collector.collect(
            ticks_diff, hide_kthreads=app_state["hide_kthreads"]
        )
        proc_stats["state_counts"] = counts
        proc_stats["total_found"] = found
        _, needle = FILTER_MODES[app_state["filter_idx"]]
        ordered = enrich_and_sort_processes(
            raw,
            SORT_MODES[app_state["sort_idx"]],
            app_state["sort_desc"],
            current_total_mb,
            needle,
        )
        if not ordered and found > 0:
            raw_all, _, _ = proc_collector.collect(ticks_diff, hide_kthreads=False)
            ordered = enrich_and_sort_processes(
                raw_all,
                SORT_MODES[app_state["sort_idx"]],
                app_state["sort_desc"],
                current_total_mb,
                None,
            )
        return ordered

    procs = do_refresh_procs(0, total_mb)
    selected_idx = 0
    scroll_offset = 0

    bat_pct, bat_status = get_battery_info()
    uptime_str = get_uptime_str()
    load_str = get_load_avg()
    temp_c = get_cpu_temp_c()
    freq_mhz = get_cpu_freq_mhz()
    disk_used, disk_total, _ = get_disk_info()

    last_slow_refresh = time.time()
    last_proc_refresh = time.time()

    confirm_target = None
    info_target = None
    show_help = False
    force_kill = False
    last_x_time = 0.0
    last_axis_trigger = {"THEME": 0.0, "FILTER": 0.0}

    status_state = {
        "msg": DEFAULT_STATUS_MSG,
        "color": PALETTES[app_state["palette_idx"]]["accent_cyan"],
        "expires_at": 0.0,
    }

    def persist_state():
        save_config(
            app_state["palette_idx"],
            app_state["sort_idx"],
            app_state["sort_desc"],
            app_state["hide_kthreads"],
            app_state["filter_idx"],
            app_state["mute_music"],
        )

    def set_temp_status(msg, color, duration=STATUS_TIMEOUT_SEC):
        status_state["msg"] = msg
        status_state["color"] = color
        status_state["expires_at"] = time.time() + duration

    def cycle_theme(current_pal):
        app_state["palette_idx"] = (app_state["palette_idx"] + 1) % len(PALETTES)
        new_pal = PALETTES[app_state["palette_idx"]]
        persist_state()
        set_temp_status(
            "Theme saved (%d/%d): %s"
            % (app_state["palette_idx"] + 1, len(PALETTES), new_pal["name"]),
            new_pal["secondary"],
        )
        return new_pal

    def toggle_music(current_pal):
        if not music_loaded:
            set_temp_status("No music.mp3 in folder.", current_pal["muted"])
            return
        app_state["mute_music"] = not app_state["mute_music"]
        try:
            pygame.mixer.music.set_volume(0.0 if app_state["mute_music"] else 0.7)
        except Exception:
            pass
        persist_state()
        set_temp_status(
            "Audio: %s" % ("MUTED" if app_state["mute_music"] else "PLAYING"),
            current_pal["accent_green"]
            if not app_state["mute_music"]
            else current_pal["accent_yellow"],
        )

    visible_rows = 9
    row_h = 22
    list_top_y = 204

    running = True
    while running:
        now = time.time()
        pal = PALETTES[app_state["palette_idx"]]

        if status_state["expires_at"] > 0.0 and now >= status_state["expires_at"]:
            status_state["msg"] = DEFAULT_STATUS_MSG
            status_state["color"] = pal["accent_cyan"]
            status_state["expires_at"] = 0.0

        if now - last_slow_refresh >= 2.0:
            bat_pct, bat_status = get_battery_info()
            uptime_str = get_uptime_str()
            load_str = get_load_avg()
            temp_c = get_cpu_temp_c()
            freq_mhz = get_cpu_freq_mhz()
            disk_used, disk_total, _ = get_disk_info()
            last_slow_refresh = now

        if (
            confirm_target is None
            and info_target is None
            and not show_help
            and (now - last_proc_refresh >= 1.2)
        ):
            used_mb, total_mb, mem_pct, _, _ = get_mem_info()
            cpu_pct = cpu_mon.update()
            cpu_history.append(cpu_pct)
            if len(cpu_history) > 40:
                cpu_history.pop(0)
            total_bps, dl_bps, ul_bps = net_mon.update()
            procs = do_refresh_procs(cpu_mon.last_total_diff, total_mb)
            if procs:
                if selected_idx >= len(procs):
                    selected_idx = len(procs) - 1
                if scroll_offset > max(0, len(procs) - visible_rows):
                    scroll_offset = max(0, len(procs) - visible_rows)
            else:
                selected_idx = 0
                scroll_offset = 0
            last_proc_refresh = now

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                persist_state()
                running = False
                break

            log_input_event(event)

            action = None
            if event.type == pygame.KEYDOWN:
                action = KEY_ACTIONS.get(event.key)
            elif event.type == pygame.JOYBUTTONDOWN:
                action = JOY_ACTIONS.get(event.button)
            elif event.type == pygame.JOYHATMOTION and event.value:
                _, hy = event.value
                if hy > 0:
                    action = "UP"
                elif hy < 0:
                    action = "DOWN"
            elif event.type == pygame.JOYAXISMOTION:
                ax_act = JOY_AXIS_ACTIONS.get(event.axis)
                if ax_act and abs(event.value) >= AXIS_THRESHOLD:
                    if (now - last_axis_trigger.get(ax_act, 0.0)) >= AXIS_COOLDOWN_SEC:
                        last_axis_trigger[ax_act] = now
                        action = ax_act

            if not action:
                continue

            if show_help:
                if action in ("B", "HELP"):
                    show_help = False
                continue

            if info_target is not None:
                if action == "B":
                    info_target = None
                elif action == "X":
                    confirm_target = info_target
                    info_target = None
                    force_kill = False
                continue

            if confirm_target is not None:
                if action == "X":
                    force_kill = not force_kill
                elif action == "A":
                    pid = confirm_target["pid"]
                    ok, msg = close_process(pid, force=force_kill)
                    set_temp_status(msg, pal["accent_green"] if ok else pal["primary"])
                    confirm_target = None
                    force_kill = False
                    last_x_time = 0.0
                    procs = do_refresh_procs(0, total_mb)
                    last_proc_refresh = now
                    if procs and selected_idx >= len(procs):
                        selected_idx = len(procs) - 1
                elif action == "B":
                    set_temp_status("Cancelled.", pal["accent_yellow"])
                    confirm_target = None
                    force_kill = False
                    last_x_time = 0.0
                continue

            if action == "UP":
                if procs:
                    selected_idx = max(0, selected_idx - 1)
                    if selected_idx < scroll_offset:
                        scroll_offset = selected_idx

            elif action == "DOWN":
                if procs:
                    selected_idx = min(len(procs) - 1, selected_idx + 1)
                    if selected_idx >= scroll_offset + visible_rows:
                        scroll_offset = selected_idx - visible_rows + 1

            elif action == "HELP":
                show_help = True

            elif action == "INFO":
                if procs and 0 <= selected_idx < len(procs):
                    info_target = procs[selected_idx]

            elif action == "X":
                if procs and 0 <= selected_idx < len(procs):
                    double_x = (now - last_x_time) <= DOUBLE_TAP_SEC
                    last_x_time = now
                    confirm_target = procs[selected_idx]
                    force_kill = double_x

            elif action == "THEME":
                pal = cycle_theme(pal)

            elif action == "SORT":
                if app_state["sort_desc"]:
                    app_state["sort_desc"] = False
                else:
                    app_state["sort_desc"] = True
                    app_state["sort_idx"] = (app_state["sort_idx"] + 1) % len(
                        SORT_MODES
                    )
                persist_state()
                _, needle = FILTER_MODES[app_state["filter_idx"]]
                procs = enrich_and_sort_processes(
                    procs,
                    SORT_MODES[app_state["sort_idx"]],
                    app_state["sort_desc"],
                    total_mb,
                    needle,
                )
                selected_idx = 0
                scroll_offset = 0
                arrow = "DESC" if app_state["sort_desc"] else "ASC"
                set_temp_status(
                    "Sort: %s (%s)" % (SORT_MODES[app_state["sort_idx"]], arrow),
                    pal["accent_yellow"],
                )

            elif action == "FILTER":
                app_state["filter_idx"] = (app_state["filter_idx"] + 1) % len(
                    FILTER_MODES
                )
                persist_state()
                procs = do_refresh_procs(0, total_mb)
                selected_idx = 0
                scroll_offset = 0
                f_label, _ = FILTER_MODES[app_state["filter_idx"]]
                set_temp_status(
                    "[R2] Filter: %s (%d proc)" % (f_label, len(procs)),
                    pal["accent_cyan"],
                )

            elif action == "KTHREAD":
                app_state["hide_kthreads"] = not app_state["hide_kthreads"]
                persist_state()
                procs = do_refresh_procs(0, total_mb)
                selected_idx = 0
                scroll_offset = 0
                set_temp_status(
                    "Kernel threads: %s"
                    % ("HIDDEN" if app_state["hide_kthreads"] else "VISIBLE"),
                    pal["accent_magenta"],
                )

            elif action == "MUTE":
                toggle_music(pal)

            elif action == "B":
                persist_state()
                running = False
                break

        if not running:
            break

        state_counts = proc_stats["state_counts"]
        total_procs_found = proc_stats["total_found"]

        screen.fill(pal["bg"])

        pygame.draw.rect(screen, pal["primary_dim"], (0, 0, WIDTH, 36))
        pygame.draw.line(screen, pal["primary"], (0, 36), (WIDTH, 36), 2)
        title_surf = font_title.render(APP_NAME, True, pal["primary"])
        screen.blit(title_surf, (14, 6))

        hw_parts = []
        if temp_c is not None:
            hw_parts.append("%.0fC" % temp_c)
        if freq_mhz is not None:
            hw_parts.append("%dMHz" % freq_mhz)
        if uptime_str:
            hw_parts.append("Up " + uptime_str)
        if load_str:
            hw_parts.append("Ld " + load_str.split()[0])
        hw_parts.append(pal["name"])
        right_surf = font_small.render(" | ".join(hw_parts), True, pal["secondary"])
        screen.blit(right_surf, (WIDTH - right_surf.get_width() - 12, 11))

        pygame.draw.rect(screen, pal["primary"], (12, 42, WIDTH - 24, 154), 1)

        cpu_txt = font_body.render("CPU: %.1f%%" % cpu_pct, True, pal["accent_magenta"])
        screen.blit(cpu_txt, (20, 48))
        draw_htop_bar(
            screen,
            148,
            49,
            372,
            18,
            cpu_pct,
            pal["primary"],
            pal["dot_off"],
            pal["accent_cyan"],
        )
        draw_sparkline(
            screen,
            528,
            49,
            90,
            18,
            cpu_history,
            pal["accent_magenta"],
            pal["bg"],
            pal["primary"],
        )

        ram_txt = font_body.render(
            "RAM: %d/%dMB" % (int(used_mb), int(total_mb)),
            True,
            pal["accent_green"],
        )
        screen.blit(ram_txt, (20, 74))
        draw_htop_bar(
            screen,
            205,
            75,
            265,
            18,
            mem_pct,
            pal["secondary"],
            pal["dot_off"],
            pal["accent_yellow"],
        )
        disk_txt = font_small.render(
            "DSK: %s/%s" % (disk_used, disk_total),
            True,
            pal["accent_yellow"],
        )
        screen.blit(disk_txt, (478, 77))

        if bat_pct is not None:
            if bat_status == " carregando" or bat_status == "charging":
                bat_label = "BAT: %d%% charging" % bat_pct
            elif bat_status:
                bat_label = "BAT: %d%% (%s)" % (bat_pct, bat_status.strip())
            else:
                bat_label = "BAT: %d%%" % bat_pct

            if bat_pct <= 20:
                bat_dot_color = pal["primary"]
            elif bat_pct <= 50:
                bat_dot_color = pal["accent_yellow"]
            else:
                bat_dot_color = pal["accent_green"]

            bat_txt = font_body.render(bat_label, True, pal["accent_cyan"])
            screen.blit(bat_txt, (20, 103))
            dots_x = max(148, 20 + bat_txt.get_width() + 8)
            draw_battery_dots(
                screen,
                dots_x,
                102,
                bat_pct,
                bat_dot_color,
                pal["dot_off"],
                pal["primary"],
            )

        net_tot_txt = font_small.render(
            "NET: %s" % format_speed(total_bps), True, pal["accent_yellow"]
        )
        net_dl_txt = font_small.render(
            "DL: %s" % format_speed(dl_bps), True, pal["accent_green"]
        )
        net_ul_txt = font_small.render(
            "UL: %s" % format_speed(ul_bps), True, pal["accent_magenta"]
        )
        screen.blit(net_tot_txt, (20, 136))
        screen.blit(net_dl_txt, (215, 136))
        screen.blit(net_ul_txt, (415, 136))

        tasks_line = "Tasks: %d (R:%d S:%d Z:%d) | Showing: %d" % (
            total_procs_found,
            state_counts.get("R", 0),
            state_counts.get("S", 0),
            state_counts.get("Z", 0),
            len(procs),
        )
        screen.blit(font_small.render(tasks_line, True, pal["muted"]), (20, 166))

        dir_sym = "v" if app_state["sort_desc"] else "^"
        f_label, _ = FILTER_MODES[app_state["filter_idx"]]
        pygame.draw.rect(screen, pal["primary_dim"], (12, list_top_y - 2, WIDTH - 36, 21))
        hdr = font_small.render(
            "PID  CPU%%  RAM   PROCESS       CMD [%s %s|R2:%s]"
            % (SORT_MODES[app_state["sort_idx"]], dir_sym, f_label),
            True,
            pal["text"],
        )
        screen.blit(hdr, (18, list_top_y))

        list_area_h = visible_rows * row_h
        if not procs:
            empty_surf = font_body.render("No processes found.", True, pal["muted"])
            screen.blit(empty_surf, (20, list_top_y + 30))
        else:
            slice_procs = procs[scroll_offset : scroll_offset + visible_rows]
            for idx_offset, p in enumerate(slice_procs):
                real_idx = scroll_offset + idx_offset
                ry = list_top_y + 21 + (idx_offset * row_h)
                is_sel = real_idx == selected_idx

                if is_sel:
                    pygame.draw.rect(screen, pal["select_bg"], (12, ry, WIDTH - 36, row_h))
                    pygame.draw.rect(screen, pal["primary"], (12, ry, WIDTH - 36, row_h), 1)

                pid_col = pal["accent_cyan"] if not is_sel else pal["accent_yellow"]
                cpu_col = pal["accent_magenta"] if not is_sel else pal["text"]
                mem_col = pal["accent_green"] if not is_sel else pal["accent_yellow"]
                name_col = pal["text"] if not is_sel else pal["accent_cyan"]
                cmd_col = pal["muted"] if not is_sel else pal["secondary"]

                short_name = p["name"][:13]
                short_cmd = p["cmd"][:26]

                screen.blit(font_small.render("%-6d" % p["pid"], True, pid_col), (18, ry + 3))
                screen.blit(font_small.render("%5.1f" % p["cpu"], True, cpu_col), (72, ry + 3))
                screen.blit(
                    font_small.render("%4.1f%%" % p.get("mem_pct", 0.0), True, mem_col),
                    (124, ry + 3),
                )
                screen.blit(
                    font_small.render("%-14s" % short_name, True, name_col), (184, ry + 3)
                )
                screen.blit(font_small.render(short_cmd, True, cmd_col), (305, ry + 3))

        draw_scrollbar(
            screen,
            WIDTH - 20,
            list_top_y + 21,
            8,
            list_area_h,
            len(procs),
            visible_rows,
            scroll_offset,
            pal,
        )

        footer_y = HEIGHT - 30
        pygame.draw.line(screen, pal["primary"], (0, footer_y - 4), (WIDTH, footer_y - 4), 2)
        status_surf = font_small.render(status_state["msg"], True, status_state["color"])
        screen.blit(status_surf, (14, footer_y + 3))

        if show_help:
            draw_help_modal(screen, pal, font_title, font_body, font_small)
        elif info_target is not None:
            draw_info_modal(screen, pal, font_title, font_body, font_small, info_target)
        elif confirm_target is not None:
            draw_confirm_modal(
                screen, pal, font_title, font_body, font_small, confirm_target, force_kill
            )

        pygame.display.flip()
        clock.tick(15)

    stop_optional_music()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
