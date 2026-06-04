import json
from datetime import datetime

def convert_to_12hr(time_str):
    """Convert 'HH:MM' to 'H[AM|PM]'."""
    dt = datetime.strptime(time_str, "%H:%M")
    return dt.strftime("%-I%p")  # Use %-I to remove leading zero

def convert_time_field(time_field):
    if " - " in time_field:
        start, end = time_field.split(" - ")
        return f"{convert_to_12hr(start)} - {convert_to_12hr(end)}"
    else:
        return convert_to_12hr(time_field)

def update_json_times(filename):
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    for entry in data:
        fields = entry.get("fields", {})
        time_val = fields.get("time")
        if time_val:
            fields["time"] = convert_time_field(time_val)

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Updated times in '{filename}' ✅")
    
update_json_times("april_events_updated.json")