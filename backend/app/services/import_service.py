import csv
from io import BytesIO, StringIO

from openpyxl import Workbook, load_workbook

from app.models import Player


TEMPLATE_HEADERS = ["player_number", "date", "duration_minutes", "rpe", "heart_rate", "sleep_hours", "pain_score"]
HEADER_ALIASES = {
    "球员号码": "player_number",
    "日期": "date",
    "训练时长": "duration_minutes",
    "RPE评分": "rpe",
    "心率": "heart_rate",
    "睡眠时长": "sleep_hours",
    "疼痛评分": "pain_score",
}


def build_template_workbook():
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "physical_import"
    sheet.append(TEMPLATE_HEADERS)
    sheet.append(["7", "2026-07-06", 90, 6, 156, 7.5, 1])
    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return output


def parse_upload(file_storage):
    filename = (file_storage.filename or "").lower()
    raw = file_storage.read()
    if filename.endswith(".csv"):
        return _parse_csv(raw)
    if filename.endswith(".xlsx"):
        return _parse_xlsx(raw)
    raise ValueError("仅支持 .xlsx 或 .csv 文件")


def _normalize_header(header):
    header = str(header).strip()
    return HEADER_ALIASES.get(header, header)


def _parse_csv(raw):
    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(StringIO(text))
    return [{_normalize_header(key): value for key, value in row.items()} for row in reader]


def _parse_xlsx(raw):
    workbook = load_workbook(BytesIO(raw), data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [_normalize_header(cell) for cell in rows[0]]
    result = []
    for row in rows[1:]:
        if not any(row):
            continue
        result.append({headers[index]: value for index, value in enumerate(row) if index < len(headers)})
    return result


def validate_rows(rows):
    preview = []
    for index, row in enumerate(rows, start=2):
        normalized = {key: row.get(key) for key in TEMPLATE_HEADERS}
        errors = []
        player = Player.query.filter_by(number=str(normalized.get("player_number")).strip()).first()
        if not player:
            errors.append("球员号码不存在")
        normalized["player_id"] = player.id if player else None
        try:
            duration = int(normalized.get("duration_minutes") or 0)
            if duration <= 0:
                errors.append("训练时长必须大于 0")
            normalized["duration_minutes"] = duration
        except (TypeError, ValueError):
            errors.append("训练时长格式错误")
        try:
            rpe = float(normalized.get("rpe") or 0)
            if rpe < 0 or rpe > 10:
                errors.append("RPE 应在 0-10 之间")
            normalized["rpe"] = rpe
        except (TypeError, ValueError):
            errors.append("RPE 格式错误")
        try:
            heart_rate = int(normalized.get("heart_rate") or 0)
            if heart_rate and (heart_rate < 40 or heart_rate > 220):
                errors.append("心率应在 40-220 之间")
            normalized["heart_rate"] = heart_rate or None
        except (TypeError, ValueError):
            errors.append("心率格式错误")
        try:
            sleep_hours = float(normalized.get("sleep_hours") or 0)
            if sleep_hours and (sleep_hours < 0 or sleep_hours > 14):
                errors.append("睡眠时长应在 0-14 小时之间")
            normalized["sleep_hours"] = sleep_hours or None
        except (TypeError, ValueError):
            errors.append("睡眠时长格式错误")
        try:
            normalized["pain_score"] = float(normalized.get("pain_score") or 0)
        except (TypeError, ValueError):
            errors.append("疼痛评分格式错误")

        if not normalized.get("date"):
            errors.append("日期不能为空")

        normalized["row_no"] = index
        normalized["valid"] = len(errors) == 0
        normalized["errors"] = errors
        preview.append(normalized)
    return preview

