import win32evtlog
import os
import json

EVENTS = {
    4608: "WINDOWS_STARTED",
    4609: "WINDOWS_SHUTDOWN",
    4624: "SUCCESSFUL_LOGON",
    4625: "FAILED_LOGON",
    4800: "SESSION_LOCKED",
    4801: "SESSION_UNLOCKED"
}

def collect_events():
    server = 'localhost'
    log_type = 'Security'

    handle = win32evtlog.OpenEventLog(server, log_type)

    print("Successfully connected to Windows Event Log!")

    flags = (
        win32evtlog.EVENTLOG_SEQUENTIAL_READ |
        win32evtlog.EVENTLOG_FORWARDS_READ
    )

    os.makedirs("logs", exist_ok=True)

    if os.path.exists("state.json"):
        with open("state.json", "r", encoding="utf-8") as state_file:
            try:
                state = json.load(state_file)
            except json.JSONDecodeError:
                state = {
                    "Security": 0,
                    "dates": []
                }
    else:
        state = {
            "Security": 0,
            "dates": []
        }


    last_rec_num = state.get("Security", 0)
    processed_dates = set(state.get("dates", []))

    missing_dates = {
        date for date in processed_dates
        if not os.path.exists(os.path.join("logs", f"{date}.log"))
    }


    try:
        while True:
            events = win32evtlog.ReadEventLog(handle, flags, 0)

            if not events:
                break

            for event in events:
                event_date = event.TimeGenerated.date()
                event_date_str = str(event_date)

                if (
                    event.RecordNumber <= last_rec_num
                    and event_date_str not in missing_dates
                ):
                    continue

                event_id = event.EventID & 0xFFFF

                if event_id in EVENTS:
                    processed_dates.add(event_date_str)
                    event_name = EVENTS[event_id]

                    file_path = os.path.join(
                        "logs",
                        f"{event_date_str}.log"
                    )

                    with open(file_path, "a", encoding="utf-8") as log_file:

                        if event_id == 4801:
                            data = event.StringInserts

                            if data and len(data) >= 5:
                                user_sid = data[0]
                                username = data[1]
                                domain = data[2]
                                logon_id = data[3]
                                session_id = data[4]

                                log_file.write(
                                    f"{event.TimeGenerated} | "
                                    f"{event_name} | "
                                    f"ID: {event_id} | "
                                    f"User: {domain}\\{username} | "
                                    f"SID: {user_sid} | "
                                    f"Logon ID: {logon_id} | "
                                    f"Session ID: {session_id}\n"
                                )
                        elif event_id == 4625:
                            data = event.StringInserts

                            if data and len(data) >= 20:
                                logon_type = data[10]
                                workstation = data[13]
                                ip_address = data[19]

                                log_file.write(
                                    f"{event.TimeGenerated} | "
                                    f"{event_name} | "
                                    f"ID: {event_id} | "
                                    f"Logon Type: {logon_type} | "
                                    f"Workstation: {workstation} | "
                                    f"IP: {ip_address}\n"
                                )
                        else:
                            log_file.write(
                                f"{event.TimeGenerated} | "
                                f"{event_name} | "
                                f"ID: {event_id}\n"
                            )

                last_rec_num = event.RecordNumber


            state["Security"] = last_rec_num
            state["dates"] = sorted(processed_dates)

            with open("state.json", "w", encoding="utf-8") as state_file:
                json.dump(state, state_file, indent=4)

    finally:
        print("Log file was written")
        win32evtlog.CloseEventLog(handle)
