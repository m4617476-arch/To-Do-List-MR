import tkinter as tk
from tkinter import messagebox, font as tkfont
from datetime import datetime
import math

# ===== پالت رنگی سبز پسته‌ای =====
# Glassmorphism palette: cool mint backdrop + milky glass surfaces
BG_WHITE       = "#F5FAF5"
BG_SOFT        = "#EEF6EF"
PISTACHIO      = "#DDF58E"
PISTACHIO_DK   = "#B9D96A"
PISTACHIO_LT   = "#E9FFB5"
PISTACHIO_XLT  = "#F5FBEF"
PISTACHIO_DEEP = "#86A93E"
PISTACHIO_DARK = "#526B25"
TEXT_BLACK     = "#101810"
TEXT_MUTED     = "#3D4B3C"
TEXT_SOFT      = "#788477"
DANGER         = "#E05A5A"
DANGER_LT      = "#FBE8E8"
SUCCESS        = "#B8E45B"
SUCCESS_DK     = "#91B83D"
SUCCESS_GLOW   = "#D9F59A"
SHADOW_LIGHT   = "#FFFFFF"
SHADOW_DARK    = "#D5E4D6"
GLASS          = "#F9FCF8"
GLASS_EDGE     = "#FFFFFF"
GLASS_TINT     = "#EAF5E8"


# ============ ابزارهای کمکی ============
def blend(c1, c2, t):
    r1, g1, b1 = int(c1[1:3],16), int(c1[3:5],16), int(c1[5:7],16)
    r2, g2, b2 = int(c2[1:3],16), int(c2[3:5],16), int(c2[5:7],16)
    return f"#{int(r1+(r2-r1)*t):02x}{int(g1+(g2-g1)*t):02x}{int(b1+(b2-b1)*t):02x}"

def round_rect(canvas, x1, y1, x2, y2, r, **kw):
    points = [
        x1+r, y1, x2-r, y1, x2, y1, x2, y1+r,
        x2, y2-r, x2, y2, x2-r, y2, x1+r, y2,
        x1, y2, x1, y2-r, x1, y1+r, x1, y1
    ]
    return canvas.create_polygon(points, smooth=True, **kw)


# ============ دکمه حرفه‌ای ============
class PremiumButton(tk.Canvas):
    def __init__(self, parent, text, command, width=130, height=54,
                 bg=None, fg=TEXT_BLACK, hover_bg=None, radius=16,
                 font=None, icon=None, shadow=True):
        self.parent_bg = parent["bg"] if isinstance(parent["bg"], str) else BG_WHITE
        super().__init__(parent, width=width, height=height,
                         bg=self.parent_bg, highlightthickness=0, bd=0)
        self.command = command
        self.bg_color = bg or SUCCESS
        self.hover_color = hover_bg or blend(self.bg_color, "#000000", 0.15)
        self.fg = fg
        self.text = text
        self.icon = icon
        self.radius = radius
        self.w, self.h = width, height
        self.font = font or ("Segoe UI", 12, "bold")
        self.show_shadow = shadow
        self._current = self.bg_color
        self._offset = 0
        self._draw()
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self.bind("<Button-1>", lambda e: self._press())
        self.bind("<ButtonRelease-1>", lambda e: self._release())
        self.configure(cursor="hand2")

    def _draw(self):
        self.delete("all")
        o = self._offset
        if self.show_shadow:
            round_rect(self, 3, 5+o, self.w-3, self.h-1+o, self.radius,
                       fill=SHADOW_DARK, outline="")
            round_rect(self, 2, 3+o, self.w-4, self.h-3+o, self.radius,
                       fill=SHADOW_LIGHT, outline="")
        round_rect(self, 1, 1+o, self.w-3, self.h-5+o, self.radius,
                   fill=self._current, outline="")
        # درخشش بالای دکمه
        round_rect(self, 4, 3+o, self.w-7, (self.h-5)//2+o, self.radius-4,
                   fill=blend(self._current, "#FFFFFF", 0.25), outline="")
        label = f"{self.icon}  {self.text}" if self.icon else self.text
        self.create_text(self.w//2 - 1, (self.h-4)//2 + o,
                         text=label, fill=self.fg, font=self.font)

    def _enter(self, e):
        self._current = self.hover_color
        self._draw()

    def _leave(self, e):
        self._current = self.bg_color
        self._offset = 0
        self._draw()

    def _press(self):
        self._offset = 2
        self._current = blend(self.bg_color, "#000000", 0.2)
        self._draw()

    def _release(self):
        self._offset = 0
        self._current = self.hover_color
        self._draw()
        self.command()


# ============ کارت کار ============
class TaskCard(tk.Frame):
    def __init__(self, parent, index, task, done, on_delete, on_toggle):
        super().__init__(parent, bg=BG_WHITE)
        self.done = done
        self.on_toggle = on_toggle
        self.card_bg = GLASS if not done else "#F0F2EF"
        self.hover_bg = "#EDF7E9" if not done else "#E7EBE7"
        self.border_color = GLASS_EDGE if not done else "#DDE5DD"

        # کانتینر بیرونی با حاشیه
        self.outer = tk.Frame(self, bg="#D8E6D8")
        self.outer.pack(fill="x", pady=6, padx=4)

        # Double edge + milky surface imitate a glass panel in Tkinter.
        self.glass_edge = tk.Frame(self.outer, bg=GLASS_EDGE)
        self.glass_edge.pack(fill="x", padx=1, pady=1)
        self.card = tk.Frame(self.glass_edge, bg=self.card_bg)
        self.card.pack(fill="x", padx=1, pady=1)

        # نشان شماره با آیکون
        badge = tk.Canvas(self.card, width=44, height=44,
                          bg=self.card_bg, highlightthickness=0)
        badge.pack(side="left", padx=(12, 6), pady=10)
        badge.create_oval(2, 2, 42, 42, fill=PISTACHIO_LT, outline=PISTACHIO_DK)
        badge.create_text(22, 22, text=f"{index:02d}",
                          font=("Consolas", 12, "bold"), fill=PISTACHIO_DARK)

        # چک‌باکس
        self.check = tk.Canvas(self.card, width=30, height=30,
                               bg=self.card_bg, highlightthickness=0,
                               cursor="hand2")
        self.check.pack(side="left", padx=(2, 8))
        self._draw_check()
        self.check.bind("<Button-1>", lambda e: self._toggle())

        # متن
        self.lbl = tk.Label(self.card, text=task,
                            font=self._font(),
                            bg=self.card_bg,
                            fg=TEXT_SOFT if done else TEXT_BLACK,
                            anchor="w", justify="left")
        self.lbl.pack(side="left", fill="x", expand=True, pady=14)

        # دکمه حذف
        self.del_btn = tk.Canvas(self.card, width=34, height=34,
                                  bg=self.card_bg, highlightthickness=0,
                                  cursor="hand2")
        self.del_btn.pack(side="right", padx=(4, 14))
        self._draw_delete()
        self.del_btn.bind("<Button-1>", lambda e: on_delete())
        self.del_btn.bind("<Enter>", lambda e: self._del_hover(True))
        self.del_btn.bind("<Leave>", lambda e: self._del_hover(False))

        # hover
        for w in [self.card, self.lbl, self.check]:
            w.bind("<Enter>", lambda e: self._hover(True))
            w.bind("<Leave>", lambda e: self._hover(False))

    def _font(self):
        f = tkfont.Font(family="Segoe UI", size=12, weight="bold")
        if self.done:
            f.configure(overstrike=True)
        return f

    def _draw_check(self):
        self.check.delete("all")
        if self.done:
            self.check.create_oval(3, 3, 27, 27, fill=SUCCESS, outline=SUCCESS_DK, width=1)
            self.check.create_line(9, 15, 13, 20, 21, 10,
                                    fill="white", width=3,
                                    capstyle="round", joinstyle="round")
        else:
            self.check.create_oval(3, 3, 27, 27, fill=self.card_bg,
                                    outline=PISTACHIO_DK, width=2)

    def _draw_delete(self):
        self.del_btn.delete("all")
        self.del_btn.create_oval(3, 3, 31, 31, fill=self.card_bg,
                                   outline=DANGER_LT, width=2)
        self.del_btn.create_line(12, 12, 22, 22, fill=DANGER, width=2, capstyle="round")
        self.del_btn.create_line(12, 22, 22, 12, fill=DANGER, width=2, capstyle="round")

    def _del_hover(self, entering):
        self.del_btn.delete("all")
        if entering:
            self.del_btn.create_oval(3, 3, 31, 31, fill=DANGER_LT, outline=DANGER, width=2)
        else:
            self.del_btn.create_oval(3, 3, 31, 31, fill=self.card_bg, outline=DANGER_LT, width=2)
        self.del_btn.create_line(12, 12, 22, 22, fill=DANGER, width=2, capstyle="round")
        self.del_btn.create_line(12, 22, 22, 12, fill=DANGER, width=2, capstyle="round")

    def _toggle(self):
        self.done = not self.done
        self.card_bg = "#F0F2EF" if self.done else GLASS
        self.hover_bg = "#E7EBE7" if self.done else "#EDF7E9"
        self.border_color = "#DDE5DD" if self.done else GLASS_EDGE
        for w in [self.card, self.lbl, self.check, self.del_btn]:
            w.configure(bg=self.card_bg)
        self.outer.configure(bg="#D8E6D8" if not self.done else "#DDE5DD")
        self.glass_edge.configure(bg=self.border_color)
        self.lbl.configure(fg=TEXT_SOFT if self.done else TEXT_BLACK,
                           font=self._font())
        self._draw_check()
        self._draw_delete()
        self.on_toggle()

    def _hover(self, entering):
        color = self.hover_bg if entering else self.card_bg
        for w in [self.card, self.lbl, self.check, self.del_btn]:
            w.configure(bg=color)
        self._draw_check()
        self._draw_delete()


# ============ اپ اصلی ============
class ToDoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("To-Do List MR  •  Glassmorphism Edition")
        self.root.geometry("640x800")
        self.root.configure(bg=BG_SOFT)
        self.root.minsize(540, 640)

        self.f_title    = tkfont.Font(family="Segoe UI", size=26, weight="bold")
        self.f_subtitle = tkfont.Font(family="Segoe UI", size=11, weight="bold")
        self.f_entry    = tkfont.Font(family="Segoe UI", size=13, weight="bold")
        self.f_button   = tkfont.Font(family="Segoe UI", size=12, weight="bold")
        self.f_counter  = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.f_section  = tkfont.Font(family="Segoe UI", size=11, weight="bold")

        self.tasks = []
        self._build_ui()

    # ---------- HEADER ----------
    def _build_header(self):
        wrap = tk.Frame(self.root, bg=BG_SOFT, height=150)
        wrap.pack(fill="x")
        wrap.pack_propagate(False)

        c = tk.Canvas(wrap, bg=BG_SOFT, highlightthickness=0)
        c.pack(fill="both", expand=True)

        def draw(event=None):
            c.delete("all")
            w = c.winfo_width()
            h = c.winfo_height()

            # Soft mint backdrop with layered translucent-looking blobs.
            steps = 60
            for i in range(steps):
                t = i / steps
                col = blend("#E3F1E5", "#F8FBF7", t)
                c.create_rectangle(0, h*i/steps, w, h*(i+1)/steps+1,
                                    fill=col, outline="")

            # Decorative frosted-glass orbs
            c.create_oval(-45, -35, 125, 135, fill="#D2E8D2", outline="#FFFFFF", width=3)
            c.create_oval(w-170, -55, w+55, 170, fill="#DDF0C6", outline="#FFFFFF", width=4)
            c.create_oval(w-112, 82, w-12, 182, fill="#EAF5E8", outline="#FFFFFF", width=3)
            c.create_oval(18, 18, 155, 125, fill="#F7FCF5", outline="#FFFFFF", width=2)

            # آیکون بزرگ تیک
            c.create_oval(w-95, 30, w-15, 110, fill=BG_WHITE, outline=PISTACHIO_DK, width=2)
            c.create_line(w-77, 70, w-60, 87, w-35, 55,
                          fill=SUCCESS, width=6,
                          capstyle="round", joinstyle="round")

            # عنوان با سایه
            c.create_text(38, 58, text="To-Do List  📝",
                          font=self.f_title, fill="#00000033", anchor="w")
            c.create_text(36, 55, text="To-Do List  📝",
                          font=self.f_title, fill=TEXT_BLACK, anchor="w")
            c.create_text(38, 95,
                          text="✦  مدیریت حرفه‌ای کارهای روزانه  ✦",
                          font=self.f_subtitle, fill=PISTACHIO_DARK, anchor="w")

        c.bind("<Configure>", draw)

    # ---------- INPUT ----------
    def _build_input(self):
        wrap = tk.Frame(self.root, bg=BG_SOFT)
        wrap.pack(fill="x", padx=28, pady=(20, 10))

        box = tk.Frame(wrap, bg=BG_SOFT)
        box.pack(side="left", fill="x", expand=True, padx=(0, 14))

        self.entry_canvas = tk.Canvas(box, bg=BG_SOFT,
                                       height=58, highlightthickness=0)
        self.entry_canvas.pack(fill="x")

        self.placeholder = "✎  کار جدید خود را اینجا بنویسید..."
        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(self.entry_canvas, font=self.f_entry,
                               bg=PISTACHIO_XLT, fg=TEXT_BLACK,
                               insertbackground=PISTACHIO_DARK,
                               relief="flat", bd=0, highlightthickness=0,
                               textvariable=self.entry_var)
        self.entry.bind("<Return>", lambda e: self.add_task())
        self.entry.bind("<FocusIn>", self._focus_in)
        self.entry.bind("<FocusOut>", self._focus_out)

        def draw_entry(event=None):
            self.entry_canvas.delete("all")
            w = self.entry_canvas.winfo_width()
            h = 58
            r = 18
            # Frosted glass: soft shadow, milky fill and bright double rim
            round_rect(self.entry_canvas, 3, 7, w-3, h-1, r,
                       fill="#D6E4D7", outline="")
            round_rect(self.entry_canvas, 1, 1, w-3, h-6, r,
                       fill=GLASS, outline="#FFFFFF", width=2)
            round_rect(self.entry_canvas, 4, 3, w-6, h-10, r-3,
                       fill="", outline="#DCEBDD", width=1)
            round_rect(self.entry_canvas, 8, 4, w-12, 15, 6,
                       fill="#FFFFFF", outline="")

        self.entry_canvas.bind("<Configure>", draw_entry)
        self.entry.place(x=52, y=14, relwidth=1, width=-70, height=26)
        self._set_placeholder()

        self.add_btn = PremiumButton(wrap, text="افزودن", command=self.add_task,
                                      width=120, height=58, radius=18,
                                      bg=SUCCESS, hover_bg=SUCCESS_DK, fg=TEXT_BLACK,
                                      font=self.f_button, icon="+")
        self.add_btn.pack(side="right")

    def _set_placeholder(self):
        self.entry_var.set(self.placeholder)
        self.entry.configure(fg=TEXT_SOFT)

    def _focus_in(self, e):
        if self.entry_var.get() == self.placeholder:
            self.entry_var.set("")
            self.entry.configure(fg=TEXT_BLACK)

    def _focus_out(self, e):
        if not self.entry_var.get().strip():
            self._set_placeholder()

    # ---------- PROGRESS ----------
    def _build_progress(self):
        wrap = tk.Frame(self.root, bg=BG_SOFT)
        wrap.pack(fill="x", padx=28, pady=(4, 6))

        self.progress_canvas = tk.Canvas(wrap, bg=BG_SOFT, height=44,
                                          highlightthickness=0)
        self.progress_canvas.pack(fill="x")
        self.progress_canvas.bind("<Configure>", self._draw_progress)

        self.counter = tk.Label(wrap, text="", font=self.f_counter,
                                 bg=BG_SOFT, fg=TEXT_MUTED)
        self.counter.pack(anchor="w", pady=(2, 0))

    def _draw_progress(self, event=None):
        c = self.progress_canvas
        c.delete("all")
        w = c.winfo_width()
        if w < 10:
            return

        total = len(self.tasks)
        done = sum(1 for t in self.tasks if t["done"])
        pct = (done/total) if total else 0

        # نوار پیشرفت با گوشه گرد
        bar_y1, bar_y2 = 12, 32
        round_rect(c, 0, bar_y1, w, bar_y2, 10, fill="#E3EEE3", outline="#FFFFFF", width=1)
        if pct > 0:
            fw = max(int(w*pct), 16)
            round_rect(c, 0, bar_y1, fw, bar_y2, 10, fill=SUCCESS, outline="")
            # درخشش
            round_rect(c, 4, bar_y1+3, fw-4, bar_y1+9, 5,
                       fill=blend(SUCCESS, "#FFFFFF", 0.4), outline="")
        # درصد
        c.create_text(w-8, 22, text=f"{int(pct*100)}%",
                      font=("Segoe UI", 10, "bold"), fill=TEXT_BLACK, anchor="e")

    # ---------- LIST ----------
    def _build_list(self):
        wrap = tk.Frame(self.root, bg=BG_SOFT)
        wrap.pack(fill="both", expand=True, padx=20, pady=(4, 16))

        # عنوان بخش
        head = tk.Frame(wrap, bg=BG_SOFT)
        head.pack(fill="x", padx=8, pady=(0, 6))
        tk.Label(head, text="📋  لیست کارها", font=self.f_section,
                 bg=BG_SOFT, fg=TEXT_BLACK).pack(side="left")
        self.clear_btn = tk.Label(head, text="🗑  حذف انجام‌شده‌ها",
                                   font=("Segoe UI", 9, "bold"),
                                   bg=BG_SOFT, fg=DANGER, cursor="hand2")
        self.clear_btn.pack(side="right")
        self.clear_btn.bind("<Button-1>", lambda e: self.clear_done())

        list_wrap = tk.Frame(wrap, bg=BG_SOFT)
        list_wrap.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(list_wrap, bg=BG_SOFT, highlightthickness=0)
        sb = tk.Scrollbar(list_wrap, orient="vertical",
                           command=self.canvas.yview, width=8)
        self.scrollable = tk.Frame(self.canvas, bg=BG_SOFT)

        self.scrollable.bind("<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0,0), window=self.scrollable, anchor="nw")
        self.canvas.configure(yscrollcommand=sb.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.canvas.bind_all("<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

    # ---------- BUILD ----------
    def _build_ui(self):
        self._build_header()
        self._build_input()
        self._build_progress()
        self._build_list()
        self._render_tasks()

    # ---------- RENDER ----------
    def _render_tasks(self):
        for w in self.scrollable.winfo_children():
            w.destroy()

        if not self.tasks:
            empty = tk.Frame(self.scrollable, bg=BG_SOFT)
            empty.pack(fill="x", pady=50)
            c = tk.Canvas(empty, width=120, height=120, bg=BG_SOFT, highlightthickness=0)
            c.pack()
            c.create_oval(10, 10, 110, 110, fill=PISTACHIO_XLT, outline=PISTACHIO_DK, width=2)
            c.create_oval(25, 25, 95, 95, fill=PISTACHIO_LT, outline="")
            c.create_text(60, 58, text="✨", font=("Segoe UI", 34))
            tk.Label(empty, text="لیست شما خالی است",
                     font=("Segoe UI", 14, "bold"),
                     bg=BG_SOFT, fg=TEXT_BLACK).pack(pady=(14,4))
            tk.Label(empty, text="اولین کار خود را اضافه کنید و شروع کنید",
                     font=("Segoe UI", 10, "bold"),
                     bg=BG_SOFT, fg=TEXT_SOFT).pack()
        else:
            for i, t in enumerate(self.tasks, 1):
                TaskCard(self.scrollable, i, t["text"], t["done"],
                         on_delete=lambda idx=i-1: self.delete_task(idx),
                         on_toggle=self._on_toggle).pack(fill="x", padx=4)

        self._update_counter()
        self._draw_progress()

    def _on_toggle(self):
        self._update_counter()
        self._draw_progress()

    def _update_counter(self):
        total = len(self.tasks)
        done = sum(1 for t in self.tasks if t["done"])
        self.counter.config(
            text=f"📊  کل: {total}    ✅ انجام‌شده: {done}    ⏳ باقی‌مانده: {total-done}    🕐 {datetime.now().strftime('%H:%M')}"
        )

    # ---------- ACTIONS ----------
    def add_task(self):
        text = self.entry_var.get().strip()
        if not text or text == self.placeholder:
            messagebox.showwarning("ورودی خالی", "لطفاً متن کار را وارد کنید.")
            return
        self.tasks.append({"text": text, "done": False})
        self.entry_var.set("")
        self._set_placeholder()
        self.entry.focus()
        self._render_tasks()

    def delete_task(self, index):
        if 0 <= index < len(self.tasks):
            if messagebox.askyesno("حذف", f"«{self.tasks[index]['text']}» حذف شود؟"):
                self.tasks.pop(index)
                self._render_tasks()

    def clear_done(self):
        done_count = sum(1 for t in self.tasks if t["done"])
        if done_count == 0:
            messagebox.showinfo("اطلاع", "هیچ کار انجام‌شده‌ای وجود ندارد.")
            return
        if messagebox.askyesno("پاکسازی", f"{done_count} کار انجام‌شده حذف شود؟"):
            self.tasks = [t for t in self.tasks if not t["done"]]
            self._render_tasks()


if __name__ == "__main__":
    root = tk.Tk()
    app = ToDoApp(root)
    root.mainloop()