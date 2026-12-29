"""Only display real Arabic headlines in the Arabic edition."""
import re
_AR = re.compile(r"[\u0621-\u064a]")
def has_arabic_headline(row):
    if row.get("translation_status") == "unavailable":
        return False
    title = row.get("title_ar")
    if isinstance(title,str) and len(_AR.findall(title))>=4:
        return True
    original=row.get("title") or row.get("original_title")
    return (row.get("translation_status") != "unavailable"
            and isinstance(original,str) and len(_AR.findall(original))>=4
            and row.get("language") != "en")
