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
            state = {"Security": 0}
else:
    state = {"Security": 0}

last_rec_num = state["Security"]

try:
    while True:
        events = win32evtlog.ReadEventLog(handle, flags, 0)

        if not events:
            break

        for event in events:

            if event.RecordNumber <= last_rec_num:
                continue

            event_id = event.EventID & 0xFFFF
            event_date = event.TimeGenerated.date()

            if event_id in EVENTS:
                event_name = EVENTS[event_id]

                file_path = os.path.join(
                    "logs",
                    f"{event_date}.log"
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
                    else:
                        log_file.write(
                            f"{event.TimeGenerated} | "
                            f"{event_name} | "
                            f"ID: {event_id}\n"
                        )

            last_rec_num = event.RecordNumber

        state["Security"] = last_rec_num

        with open("state.json", "w", encoding="utf-8") as state_file:
            json.dump(state, state_file, indent=4)

finally:
    win32evtlog.CloseEventLog(handle)
