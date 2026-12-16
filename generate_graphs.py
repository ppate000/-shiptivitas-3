
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

DB_FILE = "shiptivity.db"
RELEASE_DATE = datetime(2018, 6, 2)

connection = sqlite3.connect(DB_FILE)

# -----------------------------------------------------
# Graph 1: Daily Active Users Before and After Release
# -----------------------------------------------------

daily_users_query = """
WITH RECURSIVE dates(day) AS (
    SELECT date(MIN(login_timestamp), 'unixepoch')
    FROM login_history

    UNION ALL

    SELECT date(day, '+1 day')
    FROM dates
    WHERE day < (
        SELECT date(MAX(login_timestamp), 'unixepoch')
        FROM login_history
    )
),
daily_logins AS (
    SELECT
        date(login_timestamp, 'unixepoch') AS day,
        COUNT(DISTINCT user_id) AS active_users
    FROM login_history
    GROUP BY date(login_timestamp, 'unixepoch')
)
SELECT
    dates.day,
    COALESCE(daily_logins.active_users, 0)
FROM dates
LEFT JOIN daily_logins ON dates.day = daily_logins.day
ORDER BY dates.day
"""

daily_users = connection.execute(daily_users_query).fetchall()

dates = [datetime.strptime(row[0], "%Y-%m-%d") for row in daily_users]
users = [row[1] for row in daily_users]

before = [
    count for date, count in zip(dates, users)
    if date < RELEASE_DATE
]

after = [
    count for date, count in zip(dates, users)
    if date >= RELEASE_DATE
]

avg_before = sum(before) / len(before)
avg_after = sum(after) / len(after)

plt.figure(figsize=(12, 6))
plt.plot(dates, users, alpha=0.5, label="Daily Active Users")
plt.axvline(
    RELEASE_DATE,
    linestyle="--",
    label="Kanban Release: June 2, 2018"
)
plt.axhline(
    avg_before,
    linestyle=":",
    label=f"Before Average: {avg_before:.2f}"
)
plt.axhline(
    avg_after,
    linestyle="-.",
    label=f"After Average: {avg_after:.2f}"
)

plt.title("Shiptivitas: Daily Active Users Before and After Kanban Release")
plt.xlabel("Date")
plt.ylabel("Unique Active Users")
plt.legend()
plt.grid(alpha=0.25)
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
plt.tight_layout()
plt.savefig("daily_active_users.png", dpi=200)
plt.close()

print(f"Average DAU before release: {avg_before:.2f}")
print(f"Average DAU after release: {avg_after:.2f}")
print(f"DAU change: {(avg_after / avg_before - 1) * 100:.1f}%")

# -----------------------------------------------------
# Graph 2: Daily Card Status Changes
# -----------------------------------------------------

status_changes_query = """
WITH RECURSIVE dates(day) AS (
    SELECT '2018-06-02'

    UNION ALL

    SELECT date(day, '+1 day')
    FROM dates
    WHERE day < (
        SELECT date(MAX(timestamp), 'unixepoch')
        FROM card_change_history
    )
),
changes AS (
    SELECT
        date(timestamp, 'unixepoch') AS day,
        COUNT(*) AS change_count
    FROM card_change_history
    WHERE oldStatus IS NOT NULL
      AND oldStatus <> ''
      AND oldStatus <> newStatus
    GROUP BY date(timestamp, 'unixepoch')
)
SELECT
    dates.day,
    COALESCE(changes.change_count, 0)
FROM dates
LEFT JOIN changes ON dates.day = changes.day
ORDER BY dates.day
"""

status_changes = connection.execute(
    status_changes_query
).fetchall()

change_dates = [
    datetime.strptime(row[0], "%Y-%m-%d")
    for row in status_changes
]

change_counts = [row[1] for row in status_changes]

plt.figure(figsize=(12, 6))
plt.bar(change_dates, change_counts, width=1.0)

plt.title("Shiptivitas: Daily Card Status Changes")
plt.xlabel("Date")
plt.ylabel("Number of Status Changes")
plt.grid(axis="y", alpha=0.25)
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
plt.tight_layout()
plt.savefig("daily_status_changes.png", dpi=200)
plt.close()

print(f"Total status changes: {sum(change_counts)}")
print(f"Average daily status changes: {sum(change_counts) / len(change_counts):.2f}")

connection.close()

print("Graphs created successfully:")
print(" - daily_active_users.png")
print(" - daily_status_changes.png")
