# Session report

# 10 December 2026
# USER ACCOUNT

# DESKTOP-93CRI4M\Elmira

# SID: S-1-5-21-XXXXXXXXXX


def generate_report(data, report_file_path):
    file = open(report_file_path, "w", encoding="utf-8")
    file.write(str(data))
    file.close()
    print("generated report")