# app.py
# Ctrl+Shift+Space → 창 열기
# 차량명(필터) + 문의키워드(검색) + Treeview 결과 + 우측 미리보기 + 하단 액션바 + 디바운싱
#
# 설치:
#   pip install keyboard pyperclip rapidfuzz pandas openpyxl

import os
import re
import time
import sys
import tkinter as tk
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Callable

import keyboard
import pyperclip
import pandas as pd
from rapidfuzz import fuzz
from tkinter import ttk, messagebox

# ================== exe 기준 경로 유틸 ==================
def get_app_dir() -> Path:
    """- 개발(.py): 현재 파일 기준
       - 배포(.exe): exe가 있는 폴더 기준
    """
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def get_bundled_dir() -> Path:
    """PyInstaller onefile 임시 해제 경로(sys._MEIPASS) fallback"""
    return Path(getattr(sys, "_MEIPASS", get_app_dir())).resolve()


APP_DIR = get_app_dir()
BUNDLED_DIR = get_bundled_dir()

EXCEL_FILENAME = "아임반 문의 검색_1128.xlsx"
ICON_FILENAME = "aimban.ico"


def resolve_excel_path() -> Path:
    """우선순위:
    1) exe(또는 스크립트) 옆 엑셀(사용자 교체/업데이트)
    2) 번들 내 포함 엑셀(fallback)
    """
    p1 = APP_DIR / EXCEL_FILENAME
    if p1.exists():
        return p1
    p2 = BUNDLED_DIR / EXCEL_FILENAME
    if p2.exists():
        return p2
    return p1


def resolve_icon_path() -> Optional[Path]:
    """아이콘 우선순위:
    1) exe(또는 스크립트) 폴더의 assets/aimban.ico
    2) 번들 내 assets/aimban.ico
    """
    p1 = APP_DIR / "assets" / ICON_FILENAME
    if p1.exists():
        return p1
    p2 = BUNDLED_DIR / "assets" / ICON_FILENAME
    if p2.exists():
        return p2
    return None


# ================== 설정 ==================
BASE_DIR = APP_DIR
EXCEL_PATH = str(resolve_excel_path())
HOTKEY = "ctrl+shift+space"

PREVIEW_MAX_LINES = 2
MAX_RENDER = 200
DEBOUNCE_MS = 180

VEHICLE_EXPAND_MAP = {
    "모하비": ["모하비", "더뉴모하비", "모하비더마스터", "MOHAVE", "HM"],
    "GV70": ["GV70"],
    "GV80": ["GV80"],
    "셀토스": ["셀토스", "SELTOS"],
}

# ================== Tk 기본 ==================
root = tk.Tk()
root.withdraw()

win: Optional[tk.Toplevel] = None

vehicle_var = tk.StringVar()
query_var = tk.StringVar()

status_var = tk.StringVar()
hint_var = tk.StringVar()

preview_text: Optional[tk.Text] = None
tree: Optional[ttk.Treeview] = None

templates: List[Dict] = []
visible_items: List[Dict] = []

picked_sheet_name: str = ""
_refresh_job: Optional[str] = None

_last_open_ts = 0.0
_open_lock = False

# 좌측 카드 상단 UI
results_count_var = tk.StringVar()
chips_frame: Optional[tk.Frame] = None

# 선택 바(Canvas)
bar_canvas: Optional[tk.Canvas] = None


# ================== 유틸 ==================
def normalize(s: str) -> str:
    return re.sub(r"[^가-힣A-Za-z0-9]", "", (s or "")).upper()


def _best_column_series(df: pd.DataFrame, colname: str) -> Optional[pd.Series]:
    if colname not in df.columns:
        return None

    obj = df[colname]
    if isinstance(obj, pd.Series):
        return obj.fillna("").astype(str).str.strip()

    if isinstance(obj, pd.DataFrame):
        best_s, best_cnt = None, -1
        for j in range(obj.shape[1]):
            s = obj.iloc[:, j].fillna("").astype(str).str.strip()
            cnt = int((s != "").sum())
            if cnt > best_cnt:
                best_cnt = cnt
                best_s = s
        return best_s

    s = pd.Series(obj).fillna("").astype(str).str.strip()
    return s


def pick_best_sheet(path: str) -> Tuple[str, pd.DataFrame]:
    book = pd.read_excel(path, sheet_name=None, dtype=str, engine="openpyxl")
    best_name, best_df, best_score = None, None, -1

    for name, df in book.items():
        df = df.fillna("")
        s_ans = _best_column_series(df, "답변")
        if s_ans is None:
            continue
        score = int((s_ans != "").sum())
        if score > best_score:
            best_score = score
            best_name, best_df = name, df

    if best_df is None:
        first_name = list(book.keys())[0]
        return first_name, book[first_name].fillna("")

    return best_name, best_df.fillna("")


# ================== 엑셀 로딩 ==================
def load_templates() -> Tuple[List[Dict], str]:
    if not os.path.exists(EXCEL_PATH):
        raise FileNotFoundError(f"엑셀 파일을 찾을 수 없습니다: {EXCEL_PATH}\n\n"
                                f"해결: exe와 같은 폴더에 '{EXCEL_FILENAME}'를 두거나, 빌드에 포함시켜주세요.")

    sheet_name, df = pick_best_sheet(EXCEL_PATH)

    s_ans = _best_column_series(df, "답변")
    s_prod = _best_column_series(df, "상품명")
    s_q = _best_column_series(df, "문의")
    s_key = _best_column_series(df, "검색어")

    if s_ans is None:
        raise ValueError("엑셀에 '답변' 컬럼이 필요합니다.")

    if s_prod is None:
        s_prod = pd.Series([""] * len(df))
    if s_q is None:
        s_q = pd.Series([""] * len(df))
    if s_key is None:
        s_key = pd.Series([""] * len(df))

    s_en = _best_column_series(df, "enabled")
    if s_en is not None:
        en = s_en.fillna("").astype(str).str.strip()
        ok = en.isin(["", "1", "true", "TRUE", "y", "Y", "O", "o", "사용"])
    else:
        ok = pd.Series([True] * len(df))

    records = []
    for i in range(len(df)):
        if not bool(ok.iloc[i]):
            continue

        body = str(s_ans.iloc[i]).strip()
        if not body:
            continue

        rec = {
            "category": str(s_prod.iloc[i]).strip(),
            "question": str(s_q.iloc[i]).strip(),
            "searchword": str(s_key.iloc[i]).strip(),
            "body": body,
            "_sheet": sheet_name,
        }
        rec["_vehicle_blob"] = normalize(
            " ".join([rec["searchword"], rec["question"], rec["category"], rec["body"]])
        )
        records.append(rec)

    return records, sheet_name


# ================== 차량명 확장/필터 ==================
def expand_vehicle_keywords(vehicle: str) -> List[str]:
    v = (vehicle or "").strip()
    if not v:
        return []
    v_key = normalize(v)

    for k, vals in VEHICLE_EXPAND_MAP.items():
        if normalize(k) == v_key:
            return vals

    return [v]


def filter_by_vehicle(items: List[Dict], vehicle: str) -> List[Dict]:
    v = (vehicle or "").strip()
    if not v:
        return items

    keys = [normalize(k) for k in expand_vehicle_keywords(v)]
    out = []
    for it in items:
        blob = it.get("_vehicle_blob", "")
        if any(k and (k in blob) for k in keys):
            out.append(it)
    return out


# ================== 검색 ==================
def search_items(vehicle: str, query: str) -> Tuple[List[Dict], str]:
    v = (vehicle or "").strip()
    q = (query or "").strip()

    base = templates
    status = "전체 검색"

    if v:
        base = filter_by_vehicle(base, v)
        status = f"차량명 필터 적용 중 : {v} (매칭 {len(base)}건)"

    if v and not q:
        return base[:MAX_RENDER], status

    if not q:
        return base[:MAX_RENDER], status

    scored = []
    for it in base:
        blob = " ".join(
            [it.get("category", ""), it.get("question", ""), it.get("searchword", ""), it.get("body", "")]
        ).strip()
        score = float(fuzz.WRatio(q, blob))
        if score >= 55:
            scored.append((score, it))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [it for _, it in scored[:MAX_RENDER]], status


def preview_snippet(body: str) -> str:
    lines = [ln.strip() for ln in (body or "").splitlines() if ln.strip()]
    pv = " / ".join(lines[:PREVIEW_MAX_LINES])
    if len(lines) > PREVIEW_MAX_LINES:
        pv += " …"
    return pv


# ================== 라운드 카드(유사) ==================
def _rounded_rect(canvas: tk.Canvas, x1, y1, x2, y2, r=16, **kwargs):
    r = max(0, min(r, int((x2 - x1) / 2), int((y2 - y1) / 2)))
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


def create_card(parent, bg_outer: str, bg_card: str, border: str, radius: int = 18, pad: int = 10):
    outer = tk.Frame(parent, bg=bg_outer)
    canvas = tk.Canvas(outer, bg=bg_outer, highlightthickness=0, bd=0)
    canvas.pack(fill="both", expand=True)

    inner = tk.Frame(canvas, bg=bg_card)

    def _redraw(_evt=None):
        canvas.delete("all")
        w = canvas.winfo_width()
        h = canvas.winfo_height()
        if w <= 2 or h <= 2:
            return

        x1, y1 = pad, pad
        x2, y2 = w - pad, h - pad

        _rounded_rect(canvas, x1, y1, x2, y2, r=radius, fill=bg_card, outline=border, width=1)
        canvas.create_window(
            x1 + 12, y1 + 12,
            anchor="nw",
            window=inner,
            width=max(10, (x2 - x1) - 24),
            height=max(10, (y2 - y1) - 24)
        )

    canvas.bind("<Configure>", _redraw)
    return outer, inner


# ================== 선택 행 좌측 바 ==================
def redraw_selected_bar():
    if not tree or not bar_canvas:
        return
    bar_canvas.delete("all")

    sel = tree.selection()
    if not sel:
        return

    iid = sel[0]
    bbox = tree.bbox(iid)
    if not bbox:
        return

    _x, y, _w, h = bbox
    if h <= 0:
        return

    bar_canvas.create_rectangle(0, y, int(bar_canvas["width"]), y + h, fill="#03C75A", outline="")


# ================== 칩 UI ==================
def _clear_children(frame: tk.Frame):
    for w in frame.winfo_children():
        w.destroy()


def make_chip(
    parent: tk.Frame,
    text: str,
    *,
    bg: str,
    border: str,
    fg: str,
    x_fg: str,
    on_clear: Callable[[], None],
    card_bg: str,
):
    chip = tk.Frame(parent, bg=bg, highlightthickness=1, highlightbackground=border, highlightcolor=border)
    chip.pack(side="left", padx=(0, 6))

    lbl = tk.Label(chip, text=text, bg=bg, fg=fg, font=("Malgun Gothic", 9, "bold"), padx=8, pady=4)
    lbl.pack(side="left")

    btn = tk.Button(
        chip,
        text="×",
        command=on_clear,
        bd=0,
        relief="flat",
        bg=bg,
        fg=x_fg,
        activebackground=bg,
        activeforeground=x_fg,
        padx=6,
        pady=0,
        font=("Malgun Gothic", 10, "bold"),
        cursor="hand2",
        highlightthickness=0,
    )
    btn.pack(side="left")

    def _enter(_e=None):
        chip.configure(highlightbackground=border, highlightcolor=border)

    def _leave(_e=None):
        chip.configure(highlightbackground=border, highlightcolor=border)

    chip.bind("<Enter>", _enter)
    chip.bind("<Leave>", _leave)


def rebuild_chips(*, palette: Dict[str, str]):
    global chips_frame
    if not chips_frame:
        return

    _clear_children(chips_frame)

    v = (vehicle_var.get() or "").strip()
    q = (query_var.get() or "").strip()

    def clear_vehicle():
        vehicle_var.set("")
        refresh_now_with_palette(palette)

    def clear_query():
        query_var.set("")
        refresh_now_with_palette(palette)

    if v:
        make_chip(
            chips_frame,
            f"차량: {v}",
            bg=palette["CHIP_ACCENT_BG"],
            border=palette["CHIP_ACCENT_BORDER"],
            fg=palette["CHIP_ACCENT_TEXT"],
            x_fg=palette["CHIP_ACCENT_TEXT"],
            on_clear=clear_vehicle,
            card_bg=palette["CARD_BG"],
        )

    if q:
        make_chip(
            chips_frame,
            f"문의: {q}",
            bg=palette["CHIP_BG"],
            border=palette["CHIP_BORDER"],
            fg=palette["CHIP_TEXT"],
            x_fg=palette["CHIP_X_TEXT"],
            on_clear=clear_query,
            card_bg=palette["CARD_BG"],
        )

    if (not v) and (not q):
        chip = tk.Frame(
            chips_frame,
            bg=palette["CHIP_BG"],
            highlightthickness=1,
            highlightbackground=palette["CHIP_BORDER"],
            highlightcolor=palette["CHIP_BORDER"],
        )
        chip.pack(side="left", padx=(0, 6))
        tk.Label(
            chip,
            text="필터 없음",
            bg=palette["CHIP_BG"],
            fg=palette["CHIP_TEXT"],
            font=("Malgun Gothic", 9, "normal"),
            padx=10,
            pady=4,
        ).pack(side="left")


# ================== UI 동작 ==================
def set_topmost(on: bool):
    if not win or not win.winfo_exists():
        return
    try:
        win.attributes("-topmost", bool(on))
    except Exception:
        pass


def copy_selected_to_clipboard() -> bool:
    global visible_items
    if not tree or not preview_text:
        return False

    sel = tree.selection()
    if not sel:
        return False

    iid = sel[0]
    idx = int(iid)
    if idx < 0 or idx >= len(visible_items):
        return False

    pyperclip.copy(visible_items[idx]["body"])
    return True


def paste_to_active_window():
    set_topmost(False)
    root.after(150, lambda: keyboard.press_and_release("ctrl+v"))
    root.after(350, lambda: set_topmost(True))


def do_copy():
    ok = copy_selected_to_clipboard()
    if ok:
        hint_var.set("클립보드에 복사됨 (Enter=바로 붙여넣기 가능)")
    else:
        hint_var.set("선택된 항목이 없습니다.")


def do_copy_and_paste():
    ok = copy_selected_to_clipboard()
    if not ok:
        hint_var.set("선택된 항목이 없습니다.")
        return
    hint_var.set("복사 후 붙여넣기 실행")
    paste_to_active_window()


def on_select_row(_event=None):
    if not tree or not preview_text:
        return

    sel = tree.selection()
    if not sel:
        redraw_selected_bar()
        return

    iid = sel[0]
    idx = int(iid)
    if idx < 0 or idx >= len(visible_items):
        redraw_selected_bar()
        return

    preview_text.config(state="normal")
    preview_text.delete("1.0", tk.END)
    preview_text.insert(tk.END, visible_items[idx]["body"])
    preview_text.config(state="disabled")

    redraw_selected_bar()


def render(items: List[Dict], status: str, *, palette: Dict[str, str]):
    global visible_items
    visible_items = items

    results_count_var.set(f"결과 {len(items)}건")
    rebuild_chips(palette=palette)

    if not tree:
        return

    tree.delete(*tree.get_children())
    for i, it in enumerate(items):
        cat = it.get("category", "")
        qst = it.get("question", "") or it.get("searchword", "")
        snip = preview_snippet(it.get("body", ""))

        tree.insert("", "end", iid=str(i), values=(cat, qst, snip))

    status_var.set(f"{status} | 시트: {picked_sheet_name} | 표시: {len(items)}건")

    if items:
        tree.selection_set("0")
        tree.focus("0")
        on_select_row()
    else:
        if preview_text:
            preview_text.config(state="normal")
            preview_text.delete("1.0", tk.END)
            preview_text.config(state="disabled")
        redraw_selected_bar()


def refresh_now_with_palette(palette: Dict[str, str]):
    items, status = search_items(vehicle_var.get(), query_var.get())
    render(items, status, palette=palette)


def refresh_debounced(_event=None):
    global _refresh_job
    if not win or not win.winfo_exists():
        return

    if _refresh_job is not None:
        try:
            win.after_cancel(_refresh_job)
        except Exception:
            pass
        _refresh_job = None

    _refresh_job = win.after(DEBOUNCE_MS, lambda: refresh_now_with_palette(win._palette))  # type: ignore[attr-defined]


def reload_excel():
    global templates, picked_sheet_name
    try:
        templates, picked_sheet_name = load_templates()
        hint_var.set("엑셀 재로딩 완료")
        if win and win.winfo_exists():
            refresh_now_with_palette(win._palette)  # type: ignore[attr-defined]
    except Exception as e:
        messagebox.showerror("엑셀 로딩 실패", str(e))


# ================== 창 생성 ==================
def show_picker():
    global win, tree, preview_text, templates, picked_sheet_name, chips_frame, bar_canvas

    NAVER_GREEN = "#03C75A"
    NAVER_GREEN_DARK = "#02B351"
    NAVER_BG = "#F6F7F9"
    CARD_BG = "#FFFFFF"
    TEXT = "#1E1E1E"
    MUTED = "#6B7280"
    BORDER = "#E5E7EB"

    CHIP_BG = "#F3F4F6"
    CHIP_BORDER = "#E5E7EB"
    CHIP_TEXT = "#374151"
    CHIP_X_TEXT = "#6B7280"

    CHIP_ACCENT_BG = "#DDF7E7"
    CHIP_ACCENT_BORDER = "#8BE0AE"
    CHIP_ACCENT_TEXT = "#0B7A3B"

    SELECT_BG = "#EAFBF1"

    if not templates:
        try:
            templates, picked_sheet_name = load_templates()
        except Exception as e:
            messagebox.showerror("초기 로딩 실패", str(e))
            return

    if win and win.winfo_exists():
        win.lift()
        set_topmost(True)
        return

    win = tk.Toplevel()
    win.title("고객지원팀 지식정보방")

    # ✅ 창 좌상단 아이콘(타이틀바) 변경
    try:
        icon_path = resolve_icon_path()
        if icon_path is not None:
            win.iconbitmap(str(icon_path))
    except Exception:
        pass

    win.geometry("1320x760+260+100")
    set_topmost(True)

    win.configure(bg=NAVER_BG)
    win._palette = {  # type: ignore[attr-defined]
        "NAVER_GREEN": NAVER_GREEN,
        "NAVER_GREEN_DARK": NAVER_GREEN_DARK,
        "NAVER_BG": NAVER_BG,
        "CARD_BG": CARD_BG,
        "TEXT": TEXT,
        "MUTED": MUTED,
        "BORDER": BORDER,
        "CHIP_BG": CHIP_BG,
        "CHIP_BORDER": CHIP_BORDER,
        "CHIP_TEXT": CHIP_TEXT,
        "CHIP_X_TEXT": CHIP_X_TEXT,
        "CHIP_ACCENT_BG": CHIP_ACCENT_BG,
        "CHIP_ACCENT_BORDER": CHIP_ACCENT_BORDER,
        "CHIP_ACCENT_TEXT": CHIP_ACCENT_TEXT,
        "SELECT_BG": SELECT_BG,
    }

    style = ttk.Style(win)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure(".", font=("Malgun Gothic", 11), background=NAVER_BG)
    style.configure("TFrame", background=NAVER_BG)
    style.configure("TLabel", background=NAVER_BG, foreground=TEXT)
    style.configure("TEntry", padding=8, fieldbackground=CARD_BG, foreground=TEXT)

    style.configure(
        "Naver.TButton",
        padding=(12, 8),
        background=NAVER_GREEN,
        foreground="white",
        bordercolor=NAVER_GREEN,
        focusthickness=0,
        focuscolor=NAVER_GREEN,
    )
    style.map(
        "Naver.TButton",
        background=[("active", NAVER_GREEN_DARK), ("pressed", NAVER_GREEN_DARK)],
        bordercolor=[("active", NAVER_GREEN_DARK)],
    )

    style.configure(
        "Ghost.TButton",
        padding=(12, 8),
        background=CARD_BG,
        foreground=TEXT,
        bordercolor=BORDER,
    )
    style.map(
        "Ghost.TButton",
        background=[("active", "#F3F4F6"), ("pressed", "#EDEFF2")],
        bordercolor=[("active", BORDER)],
    )

    style.configure(
        "Treeview",
        background=CARD_BG,
        fieldbackground=CARD_BG,
        foreground=TEXT,
        rowheight=34,
        font=("Malgun Gothic", 10),
        relief="flat",
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        background=CARD_BG,
        foreground="#111827",
        font=("Malgun Gothic", 10, "bold"),
        relief="flat",
        borderwidth=0,
        padding=(8, 10),
    )
    style.map(
        "Treeview",
        background=[("selected", SELECT_BG)],
        foreground=[("selected", TEXT)],
    )

    style.configure("Status.TLabel", background=NAVER_BG, foreground=NAVER_GREEN, font=("Malgun Gothic", 10, "bold"))
    style.configure("Hint.TLabel", background=NAVER_BG, foreground=MUTED, font=("Malgun Gothic", 10))

    header = ttk.Frame(win, padding=(12, 10, 12, 8))
    header.pack(fill="x")

    ttk.Label(header, text="차량명", font=("Malgun Gothic", 10, "bold")).grid(row=0, column=0, sticky="w")
    e_vehicle = ttk.Entry(header, textvariable=vehicle_var, width=22)
    e_vehicle.grid(row=1, column=0, sticky="we", padx=(0, 10))

    ttk.Label(header, text="문의 키워드", font=("Malgun Gothic", 10, "bold")).grid(row=0, column=1, sticky="w")
    e_query = ttk.Entry(header, textvariable=query_var)
    e_query.grid(row=1, column=1, sticky="we")

    btns = ttk.Frame(header)
    btns.grid(row=1, column=2, sticky="e", padx=(10, 0))
    ttk.Button(btns, text="재로딩", command=reload_excel, style="Ghost.TButton").pack(side="left", padx=(0, 6))
    ttk.Button(btns, text="복사", command=do_copy, style="Ghost.TButton").pack(side="left", padx=(0, 6))
    ttk.Button(btns, text="복사+붙여넣기(Enter)", command=do_copy_and_paste, style="Naver.TButton").pack(side="left")

    header.grid_columnconfigure(0, weight=1)
    header.grid_columnconfigure(1, weight=2)

    status_bar = ttk.Frame(win, padding=(12, 0, 12, 6))
    status_bar.pack(fill="x")
    ttk.Label(status_bar, textvariable=status_var, style="Status.TLabel").pack(side="left", fill="x", expand=True)

    paned = ttk.PanedWindow(win, orient="horizontal")
    paned.pack(fill="both", expand=True, padx=12, pady=8)

    left_outer, left_card = create_card(paned, bg_outer=NAVER_BG, bg_card=CARD_BG, border=BORDER, radius=18, pad=8)
    right_outer, right_card = create_card(paned, bg_outer=NAVER_BG, bg_card=CARD_BG, border=BORDER, radius=18, pad=8)

    paned.add(left_outer, weight=3)
    paned.add(right_outer, weight=2)

    left_top = tk.Frame(left_card, bg=CARD_BG)
    left_top.pack(fill="x", padx=10, pady=(8, 6))

    tk.Label(
        left_top,
        textvariable=results_count_var,
        bg=CARD_BG,
        fg=TEXT,
        font=("Malgun Gothic", 10, "bold"),
    ).pack(side="left")

    chips_frame = tk.Frame(left_top, bg=CARD_BG)
    chips_frame.pack(side="right")

    sep = tk.Frame(left_card, bg=BORDER, height=1)
    sep.pack(fill="x", padx=10, pady=(0, 6))

    left_body = tk.Frame(left_card, bg=CARD_BG)
    left_body.pack(fill="both", expand=True)

    bar_canvas = tk.Canvas(left_body, bg=CARD_BG, width=6, highlightthickness=0, bd=0)
    bar_canvas.pack(side="left", fill="y", padx=(10, 0), pady=(0, 10))

    tv_wrap = tk.Frame(left_body, bg=CARD_BG)
    tv_wrap.pack(side="left", fill="both", expand=True, padx=(6, 10), pady=(0, 10))

    columns = ("category", "question", "snippet")
    tree = ttk.Treeview(tv_wrap, columns=columns, show="headings", selectmode="browse")
    tree.heading("category", text="카테고리")
    tree.heading("question", text="문의/검색어")
    tree.heading("snippet", text="답변 요약")

    tree.column("category", width=160, anchor="w")
    tree.column("question", width=360, anchor="w")
    tree.column("snippet", width=520, anchor="w")

    def yscroll_cmd(*args):
        tree.yview(*args)
        redraw_selected_bar()

    yscroll = ttk.Scrollbar(tv_wrap, orient="vertical", command=yscroll_cmd)
    tree.configure(yscrollcommand=yscroll.set)

    tree.pack(side="left", fill="both", expand=True)
    yscroll.pack(side="right", fill="y")

    tree.bind("<Configure>", lambda e: redraw_selected_bar())
    tree.bind("<MouseWheel>", lambda e: win.after(1, redraw_selected_bar))
    tree.bind("<Button-4>", lambda e: win.after(1, redraw_selected_bar))
    tree.bind("<Button-5>", lambda e: win.after(1, redraw_selected_bar))
    tree.bind("<KeyRelease-Up>", lambda e: win.after(1, redraw_selected_bar))
    tree.bind("<KeyRelease-Down>", lambda e: win.after(1, redraw_selected_bar))

    right_header = tk.Frame(right_card, bg=CARD_BG)
    right_header.pack(fill="x", padx=10, pady=(10, 6))
    tk.Label(
        right_header,
        text="답변 미리보기",
        bg=CARD_BG,
        fg=TEXT,
        font=("Malgun Gothic", 10, "bold"),
    ).pack(anchor="w")

    preview_text = tk.Text(
        right_card,
        font=("Malgun Gothic", 11),
        wrap="word",
        padx=10,
        pady=10,
        bd=0,
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=NAVER_GREEN,
        background=CARD_BG,
        foreground=TEXT,
        insertbackground=TEXT,
    )
    preview_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    preview_text.config(state="disabled")

    footer = ttk.Frame(win, padding=(12, 6, 12, 10))
    footer.pack(fill="x")

    hint_var.set("Enter=복사+붙여넣기 | Ctrl+C=복사 | Esc=닫기 | (차량명만 입력하면 해당 차량 템플릿 전체 표시)")
    ttk.Label(footer, textvariable=hint_var, style="Hint.TLabel").pack(side="left", fill="x", expand=True)
    ttk.Button(footer, text="닫기(Esc)", command=lambda: win.destroy(), style="Ghost.TButton").pack(side="right")

    e_vehicle.bind("<KeyRelease>", refresh_debounced)
    e_query.bind("<KeyRelease>", refresh_debounced)

    tree.bind("<<TreeviewSelect>>", on_select_row)

    win.bind("<Return>", lambda e: do_copy_and_paste())
    win.bind("<Escape>", lambda e: win.destroy())
    win.bind("<Control-c>", lambda e: do_copy())
    win.bind("<Control-C>", lambda e: do_copy())

    refresh_now_with_palette(win._palette)  # type: ignore[attr-defined]
    e_vehicle.focus_set()


# ================== 핫키 ==================
def hotkey_guard():
    global _last_open_ts, _open_lock
    now = time.time()
    if now - _last_open_ts < 0.6 or _open_lock:
        return
    _last_open_ts = now
    _open_lock = True

    def _run():
        global _open_lock
        try:
            show_picker()
        finally:
            _open_lock = False

    root.after(0, _run)


def main():
    # 핫키 등록
    try:
        keyboard.add_hotkey(HOTKEY, hotkey_guard)
    except Exception as e:
        try:
            messagebox.showwarning(
                "핫키 등록 실패",
                f"단축키 등록이 차단되었습니다.\n프로그램 창을 직접 사용해주세요.\n\n상세: {e}",
            )
        except Exception:
            pass

    # ✅ 실행하면 창을 한 번 무조건 띄움
    root.after(0, show_picker)

    root.mainloop()


if __name__ == "__main__":
    main()
