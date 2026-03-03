# schedule-to-calendar

将教务系统导出的 PDF 课表自动解析为 `.ics` 日历文件，双击即可导入 macOS/iOS 日历，支持上课提醒。

## 功能

- 解析教务系统导出的 PDF 课表（pdfplumber 表格提取）
- 生成标准 `.ics` 日历文件（每门课按周重复）
- 每节课提前 30 分钟 + 15 分钟双重提醒
- 事件包含课程名、教室地点、教师信息
- 简洁的 GUI 界面，选择 PDF + 设置学期开始日期即可

## 安装

```bash
pip install -r requirements.txt
```

## 使用

```bash
python main.py
```

1. 点击「选择文件」选择课表 PDF
2. 确认「学期第一周周一」日期（自动推算，可手动修改）
3. 点击「生成日历」
4. 生成的 `.ics` 文件会自动打开，触发系统日历导入

## 依赖

- Python 3.10+
- pdfplumber — PDF 表格解析
- icalendar — .ics 日历生成
- tkinter — GUI（Python 内置）
