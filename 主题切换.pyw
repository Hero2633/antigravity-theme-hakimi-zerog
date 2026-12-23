"""Switch the native light palette of Antigravity Desktop."""
import json
import os
import tempfile
import tkinter as tk
from pathlib import Path

CONFIG = Path.home() / ".gemini" / "config" / "config.json"
LIGHT = "customThemeSeedsLight"
MODE = "themeMode"
PALETTES = {
    "白瓷": ("#FFFFFF", "#193039", "#00766F"),
    "紫藤": ("#F1EFFF", "#292343", "#653DE4"),
}


def seeds(name):
    bg, fg, accent = PALETTES[name]
    return dict(background=bg, foregroundOverride=fg, preset="", primary=accent)


def active(settings):
    if settings.get(MODE) == "THEME_MODE_DARK":
        return "深色"
    if settings.get(MODE) == "THEME_MODE_LIGHT":
        for name in PALETTES:
            if settings.get(LIGHT) == seeds(name):
                return name
    return "其他配色"


def apply_theme(name, path=CONFIG):
    before = path.read_bytes()
    data = json.loads(before)
    settings = data["userSettings"]
    if not isinstance(settings, dict) or path.is_symlink():
        raise ValueError("配置文件格式或路径异常")
    if name == "深色":
        settings[MODE] = "THEME_MODE_DARK"
    else:
        settings[LIGHT] = seeds(name)
        settings[MODE] = "THEME_MODE_LIGHT"
    new = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False).encode()
    if new == before:
        return
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
            tmp = Path(out.name)
            out.write(new)
            out.flush()
            os.fsync(out.fileno())
        if path.read_bytes() != before:
            raise RuntimeError("设置刚刚发生变化，请重试")
        os.replace(tmp, path)
        if json.loads(path.read_bytes()) != data:
            raise RuntimeError("设置未保存，请退出 Antigravity 后重试")
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def make_window(root):
    base, ink, muted = "#F3F5F7", "#172730", "#53626B"
    root.title("Antigravity  ·  浅色主题")
    root.configure(bg=base)
    root.resizable(False, False)

    def label(parent, value, size=10, color=ink, weight="normal", family="Microsoft YaHei UI"):
        return tk.Label(parent, text=value, bg=parent["bg"], fg=color,
                        font=(family, size, weight), bd=0, padx=0, pady=0)

    buttons = {}
    status = tk.StringVar()

    def refresh(name=None):
        try:
            if name:
                apply_theme(name)
            current = active(json.loads(CONFIG.read_bytes())["userSettings"])
            for key, btn in buttons.items():
                btn.configure(text="✓  已应用" if current == key else "应用" + key)
            status.set("当前配色  ·  " + current)
        except (ValueError, KeyError, TypeError, OSError, RuntimeError) as exc:
            status.set("无法切换  ·  " + str(exc)[:42])

    top = tk.Frame(root, bg=base)
    top.pack(fill="x", padx=26, pady=(24, 16))
    label(top, "Antigravity   /   浅色主题", 14, ink, "bold").pack(side="left")
    tk.Button(top, text="切回深色", command=lambda: refresh("深色"),
              font=("Microsoft YaHei UI", 10), bg=base, fg=muted,
              cursor="hand2", relief="flat", bd=0).pack(side="right")
    row = tk.Frame(root, bg=base)
    row.pack(padx=20)
    for name, (bg, fg, accent) in PALETTES.items():
        card = tk.Frame(row, bg=bg, highlightbackground="#DDE2E8", highlightthickness=1)
        card.pack(side="left", padx=6, fill="both")
        area = tk.Frame(card, bg=bg)
        area.pack(padx=22, pady=22, fill="both")
        label(area, name, 19, fg, "bold").pack(anchor="w")
        label(area, "瓷白  /  墨青  /  翡翠" if name == "白瓷" else "藤紫  /  深葡萄  /  亮紫",
              10, accent).pack(anchor="w", pady=(3, 18))
        label(area, "今天想做点什么？", 12, fg, "bold").pack(anchor="w")
        label(area, "const light = true;", 11, accent, family="Consolas").pack(anchor="w", pady=(5, 20))
        chips = tk.Frame(area, bg=bg)
        chips.pack(fill="x")
        for col in (bg, fg, accent):
            box = tk.Frame(chips, bg=bg)
            box.pack(side="left", expand=True, fill="x")
            tk.Frame(box, bg=col, height=12, highlightthickness=1,
                     highlightbackground="#DBE1E9" if col == bg else col).pack(fill="x", padx=2)
            label(box, col, 9, fg, family="Consolas").pack(padx=5, pady=(5, 16))
        buttons[name] = tk.Button(area, bg=accent, fg="white", relief="flat", bd=0,
                                  font=("Microsoft YaHei UI", 11, "bold"), cursor="hand2",
                                  activebackground=fg, activeforeground="white", pady=7,
                                  command=lambda n=name: refresh(n))
        buttons[name].pack(fill="x")
    tk.Label(root, textvariable=status, anchor="w", font=("Microsoft YaHei UI", 10, "bold"),
             bg=base, fg=ink, wraplength=480).pack(fill="x", padx=24, pady=(16, 3))
    label(root, "如未即时更新，请完全退出 Antigravity 后重新打开。", 9, muted).pack(
        anchor="w", padx=26, pady=(0, 20))
    refresh()


if __name__ == "__main__":
    window = tk.Tk()
    make_window(window)
    window.mainloop()
