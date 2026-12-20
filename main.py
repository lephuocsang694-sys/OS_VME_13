"""Run python main.py for the desktop app or python main.py --cli for a trace."""
import argparse
from models import PAGES, POLICIES
from simulator import compare

DEFAULT = " ".join(map(str, PAGES))


def show(value):
    return "-" if value is None else str(value)


def rows(result):
    for i, s in enumerate(result.steps, 1):
        clock = s.clock
        yield [str(i), str(s.page), *map(show, s.frames), "Hit" if s.hit else "Fault",
               show(s.victim), "F%d" % (s.slot + 1),
               "".join(map(str, clock.bits)) if clock else "-",
               "F%d" % (clock.pointer + 1) if clock else "-"]


def headings(n):
    return ["Step", "Page"] + ["F%d" % (i+1) for i in range(n)] + [
        "Result", "Victim", "Slot", "Bits", "Pointer"]


def summary(result):
    total = len(result.steps)
    return (f"{result.request.policy:<14} Fault {result.faults:3} ({100*result.faults/total:6.2f}%)"
            f"   Hit {result.hits:3} ({100*result.hits/total:6.2f}%)")


def console(results, policy):
    for result in results.values():
        print(summary(result))
    result = results[policy]
    print("\n" + policy)
    data = [headings(result.request.count), *rows(result)]
    widths = [max(map(len, column)) for column in zip(*data)]
    for row in data:
        print("  ".join(value.rjust(w) for value, w in zip(row, widths)))


def desktop(root, args):
    import tkinter as tk
    from tkinter import ttk
    root.title("OS_VME_13 | Mô phỏng thay thế trang")
    root.geometry("1060x690")
    root.minsize(740, 540)
    panel = ttk.Frame(root, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="Mô phỏng thay thế trang", font=("Segoe UI", 17, "bold"),
              foreground="#15324a").pack(anchor="w")
    form = ttk.Frame(panel)
    form.pack(fill="x", pady=8)
    form.columnconfigure(0, weight=1)
    pages = tk.StringVar(value=args.pages)
    count = tk.StringVar(value=str(args.frames))
    policy = tk.StringVar(value=args.policy)
    for col, label in enumerate(["Chuỗi tham chiếu", "Số frame", "Thuật toán"]):
        ttk.Label(form, text=label).grid(row=0, column=col, sticky="w")
    ttk.Entry(form, textvariable=pages).grid(row=1, column=0, sticky="ew", padx=(0,10))
    ttk.Entry(form, textvariable=count, width=8).grid(row=1, column=1, padx=(0,10))
    options = ttk.Combobox(form, textvariable=policy, values=POLICIES, state="readonly")
    options.grid(row=1, column=2, padx=(0,10))
    message = ttk.Label(panel, foreground="#aa3311")
    message.pack(anchor="w")
    bars = ttk.LabelFrame(panel, text="So sánh trên toàn chuỗi • Độ dài thanh biểu thị tỷ lệ lỗi", padding=6)
    bars.pack(fill="x", pady=6)
    bars.columnconfigure(1, weight=1)
    metrics = {}
    for i, name in enumerate(POLICIES):
        label = ttk.Label(bars, font=("Consolas", 10))
        label.grid(row=i, column=0, sticky="w", padx=6)
        bar = ttk.Progressbar(bars, maximum=100)
        bar.grid(row=i, column=1, sticky="ew", padx=8)
        metrics[name] = label, bar
    nav = ttk.Frame(panel)
    nav.pack(fill="x", pady=8)
    status = ttk.Label(nav, font=("Segoe UI", 10, "bold"))
    status.pack(side="right")
    ttk.Label(panel, text="Victim = trang bị thay    •    Slot = frame truy cập    •    Dấu – hoặc - = trống    •    Pointer = frame xét tiếp").pack(anchor="w")
    box = ttk.Frame(panel)
    box.pack(fill="both", expand=True, pady=6)
    box.columnconfigure(0, weight=1)
    box.rowconfigure(0, weight=1)
    table = ttk.Treeview(box, show="headings", selectmode="none")
    table.grid(row=0, column=0, sticky="nsew")
    for direction in ("x", "y"):
        horizontal = direction == "x"
        scroll = ttk.Scrollbar(box, orient="horizontal" if horizontal else "vertical",
                               command=table.xview if horizontal else table.yview)
        scroll.grid(row=int(horizontal), column=int(not horizontal), sticky="ew" if horizontal else "ns")
        table.configure(**{direction + "scrollcommand": scroll.set})
    table.tag_configure("Hit", background="#dff5ec")
    table.tag_configure("Fault", background="#fff0e5")
    data, current = [], 0

    def move(target):
        nonlocal current
        if not data:
            return
        target = max(1, min(target, len(data)))
        for i in range(current, target):
            table.insert("", "end", iid=str(i+1), values=data[i], tags=(data[i][-5],))
        for i in range(current, target, -1):
            table.delete(str(i))
        current = target
        table.see(str(current))
        status.configure(text=f"{policy.get()}   •   Bước {current}/{len(data)}")

    def run(event=None):
        nonlocal data, current
        for child in table.get_children():
            table.delete(child)
        data, current = [], 0
        status.configure(text="")
        try:
            n = int(count.get())
            results = compare(pages.get(), n)
        except ValueError:
            message.configure(text="Nhập 1–500 số trang nguyên không âm, cách nhau bằng dấu phẩy hoặc khoảng trắng và 1–50 frame.")
            for label, bar in metrics.values():
                label.configure(text="")
                bar.configure(value=0)
            return
        message.configure(text="")
        for name, result in results.items():
            label, bar = metrics[name]
            label.configure(text=summary(result))
            bar.configure(value=100*result.faults/len(result.steps))
        data = list(rows(results[policy.get()]))
        columns = headings(n)
        table.configure(columns=columns)
        for j, name in enumerate(columns):
            width = max(len(name), max(len(row[j]) for row in data))
            table.heading(name, text=name)
            table.column(name, width=max(65, 10*width+14), anchor="center", stretch=False)
        move(len(data))

    for title, command in [("Về đầu", lambda: move(1)), ("Bước trước", lambda: move(current-1)),
                           ("Bước sau", lambda: move(current+1)), ("Xem tất cả", lambda: move(len(data)))]:
        ttk.Button(nav, text=title, command=command).pack(side="left", padx=3)
    ttk.Button(form, text="Chạy", command=run).grid(row=1, column=3)
    options.bind("<<ComboboxSelected>>", run)
    root.bind("<Return>", run)
    run()
    root.mainloop()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", default=DEFAULT)
    parser.add_argument("--frames", default=3, type=int)
    parser.add_argument("--policy", choices=POLICIES, default="FIFO")
    parser.add_argument("--cli", action="store_true")
    args = parser.parse_args()
    if not args.cli:
        try:
            import tkinter as tk
            from tkinter import ttk
        except ImportError:
            print("Tkinter unavailable. Using console.")
        else:
            try:
                root = tk.Tk()
            except tk.TclError:
                print("Display unavailable. Using console.")
            else:
                desktop(root, args)
                return
    try:
        console(compare(args.pages, args.frames), args.policy)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
