from urllib.parse import quote


def never_rendered_download_headers(file_name: str) -> dict[str, str]:
    return {
        "Content-Type": "application/octet-stream",
        "Content-Disposition": f"attachment; filename*=utf-8''{quote(file_name, safe='')}",
        "X-Content-Type-Options": "nosniff",
    }
