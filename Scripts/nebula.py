"""
NEBULA // Personal Command Center
A self-contained animated desktop dashboard built with Python + Tkinter.
Run: python nebula.py
No third-party packages required.
"""

import tkinter as tk
from tkinter import simpledialog, messagebox
from datetime import datetime
import math
import platform
import random
import time

BG = "#080d18"
PANEL = "#101a2b"
PANEL2 = "#0c1422"
LINE = "#20334d"
TEXT = "#e8f1ff"
MUTED = "#7f94b2"
CYAN = "#55e6ff"
BLUE = "#638cff"
PURPLE = "#b58cff"
GREEN = "#61e6ad"
ORANGE = "#ffbd69"


class Nebula:
    def __init__(self, root):
        self.root = root
        self.root.title("NEBULA // Command Center")
        self.root.geometry("1120x760")
        self.root.minsize(900, 650)
        self.root.configure(bg=BG)

        self.started = time.time()
        self.tasks = [
            {"text": "오늘의 우선순위 정리하기", "done": False},
            {"text": "집중 작업 1회 완료하기", "done": False},
            {"text": "잠깐 스트레칭하기", "done": True},
        ]
        self.focus_seconds = 25 * 60
        self.remaining = self.focus_seconds
        self.timer_running = False
        self.timer_job = None
        self.particles = []
        self.pulse = 0.0

        self.build_ui()
        self.create_particles()
        self.update_clock()
        self.animate()
        self.update_system_info()

    def label(self, parent, text, size=10, color=TEXT, bold=False, **kwargs):
        return tk.Label(
            parent, text=text, bg=parent.cget("bg"), fg=color,
            font=("맑은 고딕", size, "bold" if bold else "normal"),
            **kwargs
        )

    def panel(self, parent, **kwargs):
        return tk.Frame(parent, bg=PANEL, highlightbackground=LINE,
                        highlightthickness=1, **kwargs)

    def build_ui(self):
        # Header
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 12))
        left = tk.Frame(header, bg=BG)
        left.pack(side="left")
        self.label(left, "N E B U L A", 19, CYAN, True).pack(anchor="w")
        self.label(left, "PERSONAL COMMAND CENTER  /  VERSION 1.0", 8, MUTED).pack(anchor="w", pady=(3, 0))
        self.clock_label = self.label(header, "--:--:--", 22, TEXT, True)
        self.clock_label.pack(side="right", anchor="e")
        self.date_label = self.label(header, "----. --. --", 9, MUTED)
        self.date_label.pack(side="right", padx=(0, 18), anchor="e", pady=(7, 0))

        # Thin accent line
        accent = tk.Frame(self.root, bg=CYAN, height=1)
        accent.pack(fill="x", padx=28, pady=(0, 18))

        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=28, pady=(0, 20))
        main.grid_columnconfigure(0, weight=3)
        main.grid_columnconfigure(1, weight=2)
        main.grid_rowconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        # Animated hero panel
        hero = self.panel(main)
        hero.grid(row=0, column=0, sticky="nsew", padx=(0, 12), pady=(0, 12))
        self.space = tk.Canvas(hero, bg=PANEL2, highlightthickness=0, height=280)
        self.space.pack(fill="both", expand=True, padx=1, pady=1)
        self.space.bind("<Configure>", lambda e: self.create_particles())
        self.space.bind("<Button-1>", self.add_burst)
        self.space.bind("<Motion>", self.track_mouse)
        self.mouse = None
        self.hero_text = self.space.create_text(
            26, 25, anchor="nw", text="SYSTEM // ONLINE",
            fill=GREEN, font=("Consolas", 9, "bold")
        )
        self.space.create_text(
            26, 49, anchor="nw", text="Make today count.",
            fill=TEXT, font=("맑은 고딕", 22, "bold")
        )
        self.space.create_text(
            28, 84, anchor="nw",
            text="A small command center for your next big thing.",
            fill=MUTED, font=("맑은 고딕", 9)
        )
        self.space.create_text(
            26, 250, anchor="sw",
            text="INTERACTIVE FIELD  //  CLICK TO CREATE A PULSE",
            fill="#55718f", font=("Consolas", 8)
        )

        # Focus timer
        focus = self.panel(main)
        focus.grid(row=0, column=1, sticky="nsew", padx=(0, 0), pady=(0, 12))
        self.section_title(focus, "01", "FOCUS SESSION", "25 MINUTE CYCLE")
        timer_area = tk.Frame(focus, bg=PANEL)
        timer_area.pack(fill="both", expand=True, padx=18, pady=(8, 0))
        self.timer_canvas = tk.Canvas(timer_area, width=190, height=160,
                                      bg=PANEL, highlightthickness=0)
        self.timer_canvas.pack(pady=(0, 4))
        self.timer_text = self.timer_canvas.create_text(
            95, 76, text="25:00", fill=TEXT,
            font=("Consolas", 29, "bold")
        )
        self.timer_sub = self.timer_canvas.create_text(
            95, 108, text="READY WHEN YOU ARE", fill=MUTED,
            font=("Consolas", 8)
        )
        controls = tk.Frame(focus, bg=PANEL)
        controls.pack(pady=(0, 17))
        self.action_button(controls, "START", self.toggle_timer, CYAN).pack(side="left", padx=4)
        self.action_button(controls, "RESET", self.reset_timer, "#344965").pack(side="left", padx=4)

        # Tasks panel
        task_panel = self.panel(main)
        task_panel.grid(row=1, column=0, sticky="nsew", padx=(0, 12), pady=(0, 0))
        self.section_title(task_panel, "02", "MISSION LIST", "YOUR NEXT MOVES")
        task_top = tk.Frame(task_panel, bg=PANEL)
        task_top.pack(fill="x", padx=18, pady=(2, 7))
        self.task_progress = self.label(task_top, "0 / 0 COMPLETED", 8, CYAN, True)
        self.task_progress.pack(side="left")
        self.action_button(task_top, "+ ADD MISSION", self.add_task, "#263e5d", small=True).pack(side="right")
        self.task_list = tk.Frame(task_panel, bg=PANEL)
        self.task_list.pack(fill="both", expand=True, padx=18, pady=(0, 15))
        self.render_tasks()

        # System panel
        system = self.panel(main)
        system.grid(row=1, column=1, sticky="nsew")
        self.section_title(system, "03", "SYSTEM STATUS", "LOCAL ENVIRONMENT")
        self.sys_rows = {}
        info = [
            ("PLATFORM", platform.system() + " " + platform.release()),
            ("PYTHON", platform.python_version()),
            ("SESSION", "00:00:00"),
            ("LOCAL TIME", "SYNCING"),
        ]
        for key, value in info:
            row = tk.Frame(system, bg=PANEL)
            row.pack(fill="x", padx=20, pady=8)
            self.label(row, key, 8, MUTED, True).pack(side="left")
            val = self.label(row, value, 9, TEXT, True)
            val.pack(side="right")
            self.sys_rows[key] = val
        tk.Frame(system, bg=LINE, height=1).pack(fill="x", padx=20, pady=9)
        self.label(system, "STATUS MESSAGE", 8, MUTED, True).pack(anchor="w", padx=20)
        self.status_message = self.label(
            system, "You are cleared for takeoff.", 10, GREEN, True
        )
        self.status_message.pack(anchor="w", padx=20, pady=(7, 0))
        self.label(system, "TIP: CLICK THE STARFIELD.", 8, "#55718f").pack(
            anchor="w", padx=20, pady=(14, 0)
        )

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=28, pady=(0, 13))
        self.label(footer, "NEBULA SYSTEMS  /  BUILT WITH PYTHON", 8, "#52647e").pack(side="left")
        self.label(footer, "ALL SYSTEMS NOMINAL  ●", 8, GREEN, True).pack(side="right")

    def section_title(self, parent, number, title, subtitle):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", padx=18, pady=(16, 8))
        self.label(row, number, 9, CYAN, True).pack(side="left", padx=(0, 10))
        self.label(row, title, 10, TEXT, True).pack(side="left")
        self.label(row, subtitle, 7, MUTED).pack(side="right")

    def action_button(self, parent, text, command, color, small=False):
        return tk.Button(
            parent, text=text, command=command,
            bg=color, fg=BG if color == CYAN else TEXT,
            activebackground=CYAN, activeforeground=BG,
            relief="flat", bd=0, cursor="hand2",
            font=("Consolas", 8 if small else 9, "bold"),
            padx=10 if small else 16, pady=6 if small else 9
        )

    def render_tasks(self):
        for child in self.task_list.winfo_children():
            child.destroy()
        completed = sum(1 for t in self.tasks if t["done"])
        self.task_progress.config(text=f"{completed:02d} / {len(self.tasks):02d} COMPLETED")
        for i, task in enumerate(self.tasks):
            row = tk.Frame(self.task_list, bg=PANEL)
            row.pack(fill="x", pady=4)
            var = tk.BooleanVar(value=task["done"])
            check = tk.Checkbutton(
                row, variable=var, command=lambda n=i, v=var: self.toggle_task(n, v),
                bg=PANEL, activebackground=PANEL, selectcolor=PANEL2,
                fg=CYAN, activeforeground=CYAN, relief="flat",
                highlightthickness=0, bd=0, cursor="hand2"
            )
            check.pack(side="left")
            color = MUTED if task["done"] else TEXT
            text = self.label(row, task["text"], 9, color)
            text.pack(side="left", padx=(5, 0))
            if task["done"]:
                text.config(font=("맑은 고딕", 9, "overstrike"))
            delete = tk.Label(row, text="×", bg=PANEL, fg="#657b98",
                              font=("Arial", 14), cursor="hand2")
            delete.pack(side="right", padx=6)
            delete.bind("<Button-1>", lambda e, n=i: self.delete_task(n))

    def toggle_task(self, index, var):
        self.tasks[index]["done"] = var.get()
        self.render_tasks()
        if all(t["done"] for t in self.tasks) and self.tasks:
            self.status_message.config(text="All missions completed. Excellent.", fg=GREEN)

    def add_task(self):
        value = simpledialog.askstring("Add mission", "What needs to get done?", parent=self.root)
        if value and value.strip():
            self.tasks.append({"text": value.strip(), "done": False})
            self.render_tasks()
            self.status_message.config(text="New mission added to the list.", fg=CYAN)

    def delete_task(self, index):
        del self.tasks[index]
        self.render_tasks()

    def update_clock(self):
        now = datetime.now()
        self.clock_label.config(text=now.strftime("%H:%M:%S"))
        self.date_label.config(text=now.strftime("%Y. %m. %d  /  %A").upper())
        self.sys_rows["LOCAL TIME"].config(text=now.strftime("%H:%M:%S"))
        self.root.after(250, self.update_clock)

    def update_system_info(self):
        elapsed = int(time.time() - self.started)
        h, rem = divmod(elapsed, 3600)
        m, s = divmod(rem, 60)
        self.sys_rows["SESSION"].config(text=f"{h:02}:{m:02}:{s:02}")
        self.root.after(1000, self.update_system_info)

    def toggle_timer(self):
        if self.timer_running:
            self.timer_running = False
            if self.timer_job:
                self.root.after_cancel(self.timer_job)
                self.timer_job = None
            self.status_message.config(text="Focus session paused.", fg=ORANGE)
        else:
            self.timer_running = True
            self.status_message.config(text="Focus mode engaged. Stay on target.", fg=CYAN)
            self.tick_timer()
        self.update_timer_display()

    def tick_timer(self):
        if not self.timer_running:
            return
        if self.remaining > 0:
            self.remaining -= 1
            self.update_timer_display()
            self.timer_job = self.root.after(1000, self.tick_timer)
        else:
            self.timer_running = False
            self.timer_job = None
            self.status_message.config(text="Session complete. Take a short break.", fg=GREEN)
            self.timer_canvas.itemconfig(self.timer_sub, text="SESSION COMPLETE")
            messagebox.showinfo("NEBULA", "집중 세션이 끝났습니다. 잠시 휴식하세요.")

    def reset_timer(self):
        self.timer_running = False
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None
        self.remaining = self.focus_seconds
        self.update_timer_display()
        self.status_message.config(text="Timer reset. Ready for a new session.", fg=GREEN)

    def update_timer_display(self):
        mins, secs = divmod(self.remaining, 60)
        self.timer_canvas.itemconfig(self.timer_text, text=f"{mins:02}:{secs:02}")
        if self.timer_running:
            subtitle = "FOCUS IN PROGRESS"
        elif self.remaining == self.focus_seconds:
            subtitle = "READY WHEN YOU ARE"
        else:
            subtitle = "PAUSED"
        self.timer_canvas.itemconfig(self.timer_sub, text=subtitle)
        self.timer_canvas.delete("ring")
        fraction = self.remaining / self.focus_seconds
        self.timer_canvas.create_arc(
            34, 12, 156, 134, start=90, extent=-360,
            style="arc", outline="#263b55", width=5, tags="ring"
        )
        self.timer_canvas.create_arc(
            34, 12, 156, 134, start=90, extent=-360 * fraction,
            style="arc", outline=CYAN, width=5, tags="ring"
        )
        self.timer_canvas.tag_lower("ring")

    def create_particles(self):
        if not hasattr(self, "space"):
            return
        self.space.delete("particle")
        w = max(self.space.winfo_width(), 400)
        h = max(self.space.winfo_height(), 250)
        self.particles = []
        for _ in range(65):
            self.particles.append([
                random.uniform(0, w), random.uniform(0, h),
                random.uniform(-0.22, 0.22), random.uniform(-0.18, 0.18),
                random.choice([1, 1, 1, 2])
            ])

    def add_burst(self, event):
        for _ in range(18):
            angle = random.random() * math.tau
            speed = random.uniform(0.5, 2.4)
            self.particles.append([
                event.x, event.y, math.cos(angle) * speed,
                math.sin(angle) * speed, random.choice([1, 2])
            ])
        self.status_message.config(text="Signal pulse detected.", fg=PURPLE)

    def track_mouse(self, event):
        self.mouse = (event.x, event.y)

    def animate(self):
        c = self.space
        w = max(c.winfo_width(), 400)
        h = max(c.winfo_height(), 250)
        c.delete("animated")
        self.pulse += 0.045

        # Subtle grid
        for x in range(0, w, 48):
            c.create_line(x, 0, x, h, fill="#142238", tags="animated")
        for y in range(0, h, 48):
            c.create_line(0, y, w, y, fill="#142238", tags="animated")

        # Move and render particles
        for p in self.particles[:]:
            p[0] += p[2]
            p[1] += p[3]
            if p[0] < 0 or p[0] > w:
                p[2] *= -1
            if p[1] < 0 or p[1] > h:
                p[3] *= -1
            x, y = p[0], p[1]
            r = p[4]
            c.create_oval(x-r, y-r, x+r, y+r, fill="#78baff",
                          outline="", tags="animated")

        # Connect nearby stars
        for i, a in enumerate(self.particles):
            for b in self.particles[i+1:]:
                dx, dy = a[0]-b[0], a[1]-b[1]
                d2 = dx*dx + dy*dy
                if d2 < 75*75:
                    c.create_line(a[0], a[1], b[0], b[1],
                                  fill="#1c3c5a", width=1, tags="animated")

        # Cursor glow
        if self.mouse:
            mx, my = self.mouse
            for radius in (12, 22, 34):
                c.create_oval(mx-radius, my-radius, mx+radius, my+radius,
                              outline="#28516b", tags="animated")

        # Orbiting visual element
        cx, cy = w - 105, h - 90
        radius = 28 + math.sin(self.pulse) * 3
        c.create_oval(cx-radius, cy-radius, cx+radius, cy+radius,
                      outline="#3d7d9c", width=2, tags="animated")
        c.create_oval(cx-5, cy-5, cx+5, cy+5, fill=CYAN,
                      outline="", tags="animated")
        for angle in (self.pulse, self.pulse + 2.1, self.pulse + 4.2):
            px = cx + math.cos(angle) * 48
            py = cy + math.sin(angle) * 29
            c.create_oval(px-3, py-3, px+3, py+3,
                          fill=PURPLE, outline="", tags="animated")

        self.root.after(45, self.animate)


if __name__ == "__main__":
    root = tk.Tk()
    app = Nebula(root)
    root.mainloop()
