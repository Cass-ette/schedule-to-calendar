import os
import subprocess
import sys
from datetime import date
from pathlib import Path
from tkinter import Tk, StringVar, filedialog, messagebox
from tkinter import ttk

from .parser import parse_pdf
from .generator import generate_ics


def _default_semester_start() -> date:
    """推算当前学期的第一周周一。"""
    today = date.today()
    # 春季学期一般 2 月底/3 月初开学，秋季 9 月初
    if today.month >= 8:
        # 秋季学期：9月第一个周一
        d = date(today.year, 9, 1)
    else:
        # 春季学期：2月最后一个周一附近
        d = date(today.year, 2, 24)
    # 调整到最近的周一
    d -= __import__("datetime").timedelta(days=d.weekday())
    return d


class App:
    def __init__(self) -> None:
        self.root = Tk()
        self.root.title("课表 → 日历")
        self.root.resizable(False, False)

        self._pdf_path = StringVar()
        self._semester_start = StringVar(value=_default_semester_start().isoformat())

        self._build_ui()

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=20)
        frame.grid()

        # PDF 选择
        ttk.Label(frame, text="课表 PDF:").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self._pdf_path, width=40, state="readonly").grid(
            row=0, column=1, padx=(8, 0)
        )
        ttk.Button(frame, text="选择文件", command=self._pick_pdf).grid(
            row=0, column=2, padx=(8, 0)
        )

        # 学期开始日期
        ttk.Label(frame, text="学期第一周周一:").grid(row=1, column=0, sticky="w", pady=(12, 0))
        ttk.Entry(frame, textvariable=self._semester_start, width=40).grid(
            row=1, column=1, padx=(8, 0), pady=(12, 0)
        )

        # 生成按钮
        ttk.Button(frame, text="生成日历", command=self._generate).grid(
            row=2, column=0, columnspan=3, pady=(16, 0)
        )

    def _pick_pdf(self) -> None:
        path = filedialog.askopenfilename(
            title="选择课表 PDF",
            filetypes=[("PDF 文件", "*.pdf")],
        )
        if path:
            self._pdf_path.set(path)

    def _generate(self) -> None:
        pdf_path = self._pdf_path.get()
        if not pdf_path:
            messagebox.showwarning("提示", "请先选择课表 PDF 文件")
            return

        try:
            semester_start = date.fromisoformat(self._semester_start.get())
        except ValueError:
            messagebox.showerror("错误", "日期格式不正确，请使用 YYYY-MM-DD 格式")
            return

        # 确保是周一
        if semester_start.weekday() != 0:
            messagebox.showerror("错误", "学期开始日期必须是周一")
            return

        try:
            courses = parse_pdf(pdf_path)
            if not courses:
                messagebox.showwarning("提示", "未能从 PDF 中解析出任何课程")
                return

            ics_data = generate_ics(courses, semester_start)

            # 保存到 PDF 同目录
            output_path = Path(pdf_path).with_suffix(".ics")
            output_path.write_bytes(ics_data)

            messagebox.showinfo("完成", f"已生成 {len(courses)} 门课程的日历文件\n{output_path}")

            # 用系统默认程序打开（macOS 会触发日历导入）
            if sys.platform == "darwin":
                subprocess.run(["open", str(output_path)])
            elif sys.platform == "win32":
                os.startfile(str(output_path))
            else:
                subprocess.run(["xdg-open", str(output_path)])

        except Exception as e:
            messagebox.showerror("错误", f"生成失败:\n{e}")

    def run(self) -> None:
        self.root.mainloop()
