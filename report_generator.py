from html import escape

def generate_report(data, file_path):
    auth_items = []

    for item in data["unlocks"]:
        auth_items.append({
            "time": item["time"],
            "user": item["user"],
            "status": "Unlocked",
            "class": "unlocked"
        })

    for item in data["failed_logons"]:
        auth_items.append({
            "time": item["time"],
            "user": "Unknown",
            "status": "Failed",
            "class": "failed-status"
        })

    auth_items.sort(key=lambda item: item["time"])

    auth_rows = "".join(
        f"""
        <tr>
            <td>{escape(item["time"])}</td>
            <td>{escape(item["user"])}</td>
            <td>
                <span class="status {item["class"]}">
                    {item["status"]}
                </span>
            </td>
        </tr>
        """
        for item in auth_items
    )



    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Session Report - {escape(data["date"])}</title>

        <style>
            * {{
                box-sizing: border-box;
            }}

            body {{
                margin: 0;
                padding: 40px 20px;
                background: #f1f5f9;
                color: #1e293b;
                font-family: Arial, sans-serif;
            }}

            .container {{
                max-width: 900px;
                margin: auto;
            }}

            header {{
                margin-bottom: 30px;
            }}

            h1 {{
                margin-bottom: 8px;
                font-size: 30px;
            }}

            .date {{
                color: #64748b;
            }}

            .stats {{
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 20px;
                margin-bottom: 35px;
            }}

            .card {{
                padding: 25px;
                background: white;
                border-radius: 12px;
                box-shadow: 0 2px 8px #00000008;
            }}

            .card h2 {{
                margin: 0 0 12px;
                font-size: 14px;
                color: #64748b;
            }}

            .number {{
                font-size: 26px;
                font-weight: bold;
            }}

            .unlocks {{
                color: #059669;
            }}

            .locks {{
                color: #d97706;
            }}

            .duration {{
                color: #3b82f6;
            }}

            .failed {{
                color: #dc2626;
            }}

            .section {{
                padding: 25px;
                background: white;
                border-radius: 12px;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                text-align: left;
            }}

            th, td {{
                padding: 15px 12px;
                border-bottom: 1px solid #e2e8f0;
            }}

            th {{
                color: #64748b;
                font-size: 13px;
            }}

            .status {{
                padding: 5px 10px;
                border-radius: 20px;
                font-size: 12px;
            }}

            .unlocked {{
                background: #d1fae5;
                color: #047857;
            }}

            .failed-status {{
                background: #fee2e2;
                color: #b91c1c;
            }}

            @media (max-width: 600px) {{
                body {{
                    padding: 20px 10px;
                }}

                .stats {{
                    grid-template-columns: 1fr;
                }}

                .section {{
                    overflow-x: auto;
                }}
            }}
        </style>
    </head>

    <body>
        <div class="container">

            <header>
                <h1>Session Report</h1>
                <div class="date">{escape(data["date"])}</div>
            </header>

            <div class="stats">
                <div class="card">
                    <h2>Successful Unlocks</h2>
                    <div class="number unlocks">
                        {data["unlocks_count"]}
                    </div>
                </div>

                <div class="card">
                    <h2>Session Locks</h2>
                    <div class="number locks">
                        {data["locks_count"]}
                    </div>
                </div>

                <div class="card">
                    <h2>Failed Login Attempts</h2>
                    <div class="number failed">
                        {data["failed_logons_count"]}
                    </div>
                </div>

                <div class="card">
                    <h2>Total Time Unlocked</h2>
                    <div class="number duration">
                        {data["unlocked_duration"]}
                    </div>
                </div>

            </div>

            <div class="section">
                <h2>Authentication History</h2>

                <table>
                    <thead>
                        <tr>
                            <th>Time</th>
                            <th>User</th>
                            <th>Status</th>
                        </tr>
                    </thead>

                    <tbody>
                        {auth_rows or '<tr><td colspan="3">No authentication events</td></tr>'}
                    </tbody>
                </table>
            </div>

        </div>
    </body>
    </html>
    """

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)
