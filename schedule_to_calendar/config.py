from datetime import time

# 节次 → (开始时间, 结束时间)
PERIOD_TIMES: dict[int, tuple[time, time]] = {
    1:  (time(8, 30),  time(9, 10)),
    2:  (time(9, 20),  time(10, 0)),
    3:  (time(10, 20), time(11, 0)),
    4:  (time(11, 10), time(11, 50)),
    5:  (time(14, 0),  time(14, 40)),
    6:  (time(14, 50), time(15, 30)),
    7:  (time(15, 40), time(16, 20)),
    8:  (time(16, 30), time(17, 10)),
    9:  (time(19, 0),  time(19, 40)),
    10: (time(19, 50), time(20, 30)),
    11: (time(20, 40), time(21, 20)),
}

# 星期列名 → weekday (0=Monday)
WEEKDAY_MAP: dict[str, int] = {
    "星期一": 0,
    "星期二": 1,
    "星期三": 2,
    "星期四": 3,
    "星期五": 4,
    "星期六": 5,
    "星期日": 6,
}
