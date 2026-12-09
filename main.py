import win32evtlog
from datetime import date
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

today = date.today()

server = 'localhost'
log_type = 'Security'

handle = win32evtlog.OpenEventLog(server, log_type)

print("Successfully connected to Windows Event Log!")

flags = (
    win32evtlog.EVENTLOG_SEQUENTIAL_READ |
    win32evtlog.EVENTLOG_FORWARDS_READ
)

os.makedirs("logs", exist_ok=True)
cwd = os.getcwd() 
file_path = os.path.join(cwd, "logs", f"{today}.log")
log_file = open(file_path, "a", encoding="utf-8")

if os.path.exists("state.json"):
    with open("state.json", "r") as state_file:
        state = json.load(state_file)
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

            if event_id in EVENTS:
                event_date = event.TimeGenerated.date()

                if event_date == today:
                    event_name = EVENTS[event_id]

                    log_file.write(
                            f"{event.TimeGenerated} | "
                            f"{event_name} | "
                            f"ID: {event_id}\n"
                    )

                    print(
                        f"{event.TimeGenerated} | "
                        f"{event_name} | "
                        f"ID: {event_id}"
                    )
            last_rec_num = event.RecordNumber
            
        state["Security"] = last_rec_num
        with open("state.json", "w") as state_file:
            json.dump(state, state_file, indent=4)

finally:
    win32evtlog.CloseEventLog(handle)
    log_file.close()
