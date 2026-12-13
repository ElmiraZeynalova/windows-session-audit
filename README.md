A Python-based Windows activity monitoring tool that collects system and login events from the Windows Event Log and generates daily HTML reports.

## Features

- **Session tracking** – records when a Windows session is locked and unlocked.
- **Login monitoring** – tracks successful and failed login attempts.
- **User tracking** – records the account associated with session unlock events.
- **Daily logs** – stores collected events in separate log files for each day.
- **Activity reports** – generates HTML reports with session statistics and event history.
- **Incremental collection** – remembers the last processed event to avoid collecting the same events repeatedly.
- **Log recovery** – attempts to restore deleted daily log files using events still available in the Windows Event Log.

## Report Preview

![Session Audit Report](screenshots/report.png)

## Technologies

- Python
- Windows Event Log (`pywin32`)
- JSON
- HTML / CSS

## How It Works

1. The script reads events from the Windows Security Event Log.
2. Relevant events are saved to daily `.log` files.
3. A JSON state file keeps track of the last processed event.
4. The logs are analyzed to calculate session statistics.
5. An HTML report is generated for each day.

=======
Python-based Windows activity monitoring tool that collects system and login events from the Windows Event Log and generates daily HTML reports.

## Features

- **Session tracking** – records when a Windows session is locked and unlocked.
- **Login monitoring** – tracks successful and failed login attempts.
- **User tracking** – records the account associated with session unlock events.
- **Daily logs** – stores collected events in separate log files for each day.
- **Activity reports** – generates HTML reports with session statistics and event history.
- **Incremental collection** – remembers the last processed event to avoid collecting the same events repeatedly.
- **Log recovery** – attempts to restore deleted daily log files using events still available in the Windows Event Log.

## Report Preview

![Session Audit Report](screenshots/report.png)

## Technologies

- Python
- Windows Event Log (`pywin32`)
- JSON
- HTML / CSS

## How It Works

1. The script reads events from the Windows Security Event Log.
2. Relevant events are saved to daily `.log` files.
3. A JSON state file keeps track of the last processed event.
4. The logs are analyzed to calculate session statistics.
5. An HTML report is generated for each day.

>>>>>>> 0a063f7cbc7c7387930f61a5cdb58e94b200405c
