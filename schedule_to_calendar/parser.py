import re
from dataclasses import dataclass

import pdfplumber

from .config import WEEKDAY_MAP


@dataclass
class Course:
    name: str
    weekday: int        # 0=Monday
    start_period: int   # 起始节次
    end_period: int     # 结束节次
    start_week: int     # 起始周
    end_week: int       # 结束周
    location: str       # 教室
    teacher: str        # 教师


def _parse_cell(text: str, weekday: int) -> list[Course]:
    """解析单元格文本，提取课程信息。"""
    if not text or not text.strip():
        return []

    courses = []
    # 课程名在第一行，可能带 * # & 后缀
    lines = text.strip()

    # 课程名：[*#&] 之前的所有内容（课程名可能跨行）
    name_match = re.match(r"(.+?)[*#&]\s*\n", lines, re.DOTALL)
    if not name_match:
        return []
    name = re.sub(r"\s*\n\s*", "", name_match.group(1)).strip()

    # 节次范围：(起始-结束节)
    period_match = re.search(r"\((\d+)-(\d+)节\)", lines)
    if not period_match:
        return []
    start_period = int(period_match.group(1))
    end_period = int(period_match.group(2))

    # 周次范围：数字-数字周
    week_match = re.search(r"(\d+)-(\d+)周", lines)
    if not week_match:
        return []
    start_week = int(week_match.group(1))
    end_week = int(week_match.group(2))

    # 场地/教室
    location = ""
    loc_match = re.search(r"场\s*\n?地[:：]([^/]+)", lines)
    if loc_match:
        location = loc_match.group(1).strip()

    # 教师（名字可能跨行）
    teacher = ""
    teacher_match = re.search(r"教师[:：]([^/]+)", lines)
    if teacher_match:
        teacher = re.sub(r"\s*\n\s*", " ", teacher_match.group(1)).strip()

    courses.append(Course(
        name=name,
        weekday=weekday,
        start_period=start_period,
        end_period=end_period,
        start_week=start_week,
        end_week=end_week,
        location=location,
        teacher=teacher,
    ))
    return courses


def parse_pdf(pdf_path: str) -> list[Course]:
    """解析课表 PDF，返回课程列表。"""
    courses: list[Course] = []

    with pdfplumber.open(pdf_path) as pdf:
        # 收集所有页面的表格行
        all_rows: list[list] = []
        header_row: list[str] = []

        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    # 识别表头行
                    if row and row[0] == "时间段":
                        header_row = row
                        continue
                    # 跳过标题行和注脚
                    if not row or (row[0] and ("课表" in str(row[0]) or "*:" in str(row[0]))):
                        continue
                    all_rows.append(row)

        if not header_row:
            return courses

        # 建立列索引 → weekday 映射
        col_weekday: dict[int, int] = {}
        for ci, col_name in enumerate(header_row):
            if col_name and col_name in WEEKDAY_MAP:
                col_weekday[ci] = WEEKDAY_MAP[col_name]

        # 遍历每行每列，解析课程
        for row in all_rows:
            for ci, weekday in col_weekday.items():
                if ci < len(row) and row[ci]:
                    cell_text = str(row[ci])
                    parsed = _parse_cell(cell_text, weekday)
                    courses.extend(parsed)

    # 去重（跨行合并单元格会导致同一课程出现多次）
    seen = set()
    unique: list[Course] = []
    for c in courses:
        key = (c.name, c.weekday, c.start_period, c.end_period, c.start_week, c.end_week)
        if key not in seen:
            seen.add(key)
            unique.append(c)

    return unique
