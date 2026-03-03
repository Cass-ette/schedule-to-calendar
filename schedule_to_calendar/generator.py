from datetime import date, datetime, timedelta

from icalendar import Calendar, Event, Alarm

from .config import PERIOD_TIMES
from .parser import Course


def generate_ics(courses: list[Course], semester_start: date) -> bytes:
    """根据课程列表和学期开始日期生成 .ics 日历内容。

    semester_start 应为学期第一周的星期一。
    """
    cal = Calendar()
    cal.add("prodid", "-//ScheduleToCalendar//CN")
    cal.add("version", "2.0")
    cal.add("calscale", "GREGORIAN")

    for course in courses:
        event = Event()
        event.add("summary", course.name)

        # 计算首次上课日期
        # semester_start 是第一周的周一，weekday 0=周一
        first_day = semester_start + timedelta(
            weeks=course.start_week - 1,
            days=course.weekday,
        )

        start_time = PERIOD_TIMES[course.start_period][0]
        end_time = PERIOD_TIMES[course.end_period][1]

        dtstart = datetime.combine(first_day, start_time)
        dtend = datetime.combine(first_day, end_time)

        event.add("dtstart", dtstart)
        event.add("dtend", dtend)

        # 每周重复
        week_count = course.end_week - course.start_week + 1
        event.add("rrule", {"freq": "weekly", "count": week_count})

        if course.location:
            event.add("location", course.location)

        description = f"教师: {course.teacher}" if course.teacher else ""
        if description:
            description += f"\n第{course.start_week}-{course.end_week}周"
        event.add("description", description)

        # 提前 30 分钟 + 15 分钟提醒
        for minutes in (30, 15):
            alarm = Alarm()
            alarm.add("action", "DISPLAY")
            alarm.add("description", f"{course.name} 将在{minutes}分钟后开始")
            alarm.add("trigger", timedelta(minutes=-minutes))
            event.add_component(alarm)

        cal.add_component(event)

    return cal.to_ical()
