import os
import json
import report_generator
import time
from datetime import datetime, timedelta

def analyze(file_path):
    data = {
        "date": "",
        "unlocks": [],
        "locks": [],
        "users": {},
        "failed_logons": [],
        "unlocked_duration": "0h 0m 0s"
    }

    unlocked_since = None
    total_seconds = 0
    day = None

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(" | ")

            if len(parts) < 3:
                continue

            timestamp = parts[0]
            event_name = parts[1]

            dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")

            if day is None:
                day = dt.date()
                data["date"] = dt.strftime("%d %B %Y")

            match event_name:
                case "SESSION_UNLOCKED":
                    if len(parts) >= 5:
                        user = parts[3].replace("User: ", "", 1)

                        data["unlocks"].append({
                            "time": timestamp,
                            "user": user
                        })

                        data["users"][user] = (
                            data["users"].get(user, 0) + 1
                        )

                        if unlocked_since is None:
                            unlocked_since = dt

                case "SESSION_LOCKED":
                    data["locks"].append({
                        "time": timestamp
                    })

                    if unlocked_since is not None:
                        total_seconds += (
                            dt - unlocked_since
                        ).total_seconds()

                        unlocked_since = None

                case "WINDOWS_SHUTDOWN":
                    if unlocked_since is not None:
                        total_seconds += (
                            dt - unlocked_since
                        ).total_seconds()

                        unlocked_since = None

                case "FAILED_LOGON":
                    if len(parts) >= 5:
                        user = parts[3].replace("User: ", "", 1)

                        data["failed_logons"].append({
                            "time": timestamp,
                            "user": user
                        })

    if unlocked_since is not None and day is not None:
        now = datetime.now()

        if day == now.date():
            end_time = now
        else:
            end_time = datetime.combine(
                day + timedelta(days=1),
                datetime.min.time()
            )

        total_seconds += (
            end_time - unlocked_since
        ).total_seconds()

    hours, remainder = divmod(int(total_seconds), 3600)
    minutes, seconds = divmod(remainder, 60)

    data["unlocked_duration"] = (
        f"{hours}h {minutes}m {seconds}s"
    )

    data["unlocks_count"] = len(data["unlocks"])
    data["locks_count"] = len(data["locks"])
    data["failed_logons_count"] = len(data["failed_logons"])

    return data

def generate_reports():
    os.makedirs("reports", exist_ok=True)

    if os.path.exists("reports_state.json"):
        with open("reports_state.json", "r", encoding="utf-8") as state_file:
            try:
                state = json.load(state_file)
            except json.JSONDecodeError:
                state = {}
    else:
        state = {}


    logs_dir_path = "./logs"
    logs_dir_list = os.listdir(logs_dir_path)

    reports_dir_path = "./reports"
    reports_dir_list = os.listdir(reports_dir_path)

    for file_name in logs_dir_list:
        if not file_name.endswith(".log"):
            continue

        file_path = os.path.join(logs_dir_path, file_name)

        file_date = os.path.splitext(file_name)[0]

        report_name = f"{file_date}.html"
        report_file_path = os.path.join(reports_dir_path, report_name)

        log_mtime = os.path.getmtime(file_path)

        reports_state_entry = state.get(file_date)

        report_exists = os.path.exists(report_file_path)

        if report_exists and reports_state_entry:
            if os.path.getmtime(file_path) < reports_state_entry["generated"]:
                continue

        print(f"Generating report for {file_date}...")

        data = analyze(file_path)
        print(data)
        report_generator.generate_report(data, report_file_path)

        state[file_date] = {
            "generated": time.time()
        }

        with open("reports_state.json", "w", encoding="utf-8") as state_file:
            json.dump(state, state_file, indent=4)
