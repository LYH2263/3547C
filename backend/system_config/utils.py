import csv
from io import StringIO

from django.http import HttpResponse


def build_csv_response(filename: str, headers: list[str], rows: list[list[str]]) -> HttpResponse:
    stream = StringIO()
    writer = csv.writer(stream)
    writer.writerow(headers)
    for row in rows:
        writer.writerow(row)

    response = HttpResponse(stream.getvalue(), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f"attachment; filename={filename}"
    return response
