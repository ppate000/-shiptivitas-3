
-- Y Combinator Forage - Task 3
-- Shiptivitas Data Analytics
-- Kanban board release date: 2018-06-02

-- =====================================================
-- PART 1A: Daily Active Users (DAU)
-- Compare daily activity before and after the release.
-- Each user is counted once per day.
-- Include dates with zero logins.
-- =====================================================

WITH RECURSIVE
date_range(day) AS (
    SELECT date(MIN(login_timestamp), 'unixepoch')
    FROM login_history

    UNION ALL

    SELECT date(day, '+1 day')
    FROM date_range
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
    d.day,
    CASE
        WHEN d.day < '2018-06-02'
            THEN 'Before Release'
        ELSE 'After Release'
    END AS release_period,
    COALESCE(l.active_users, 0) AS daily_active_users
FROM date_range d
LEFT JOIN daily_logins l
    ON d.day = l.day
ORDER BY d.day;


-- =====================================================
-- PART 1B: Average Daily Active Users
-- Compare average daily usage before and after launch.
-- =====================================================

WITH RECURSIVE
date_range(day) AS (
    SELECT date(MIN(login_timestamp), 'unixepoch')
    FROM login_history

    UNION ALL

    SELECT date(day, '+1 day')
    FROM date_range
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
),
daily_activity AS (
    SELECT
        d.day,
        CASE
            WHEN d.day < '2018-06-02'
                THEN 'Before Release'
            ELSE 'After Release'
        END AS release_period,
        COALESCE(l.active_users, 0) AS active_users
    FROM date_range d
    LEFT JOIN daily_logins l
        ON d.day = l.day
)
SELECT
    release_period,
    COUNT(*) AS days_observed,
    ROUND(AVG(active_users), 2) AS average_daily_users,
    SUM(active_users) AS total_user_days
FROM daily_activity
GROUP BY release_period
ORDER BY
    CASE release_period
        WHEN 'Before Release' THEN 1
        ELSE 2
    END;


-- =====================================================
-- PART 2A: Daily Status Changes by Card
-- Count actual status changes for each card per day.
-- Exclude initial card creation and priority-only moves.
-- =====================================================

SELECT
    date(h.timestamp, 'unixepoch') AS day,
    h.cardID AS card_id,
    c.name AS card_name,
    COUNT(*) AS status_changes
FROM card_change_history h
LEFT JOIN card c
    ON h.cardID = c.id
WHERE h.oldStatus IS NOT NULL
    AND h.oldStatus <> ''
    AND h.oldStatus <> h.newStatus
GROUP BY
    date(h.timestamp, 'unixepoch'),
    h.cardID,
    c.name
ORDER BY day, card_id;


-- =====================================================
-- PART 2B: Total Daily Status Changes
-- This produces a daily series for the status-change graph.
-- Include dates with zero changes after the release.
-- =====================================================

WITH RECURSIVE
date_range(day) AS (
    SELECT '2018-06-02'

    UNION ALL

    SELECT date(day, '+1 day')
    FROM date_range
    WHERE day < (
        SELECT date(MAX(timestamp), 'unixepoch')
        FROM card_change_history
    )
),
daily_changes AS (
    SELECT
        date(timestamp, 'unixepoch') AS day,
        COUNT(*) AS status_changes
    FROM card_change_history
    WHERE oldStatus IS NOT NULL
        AND oldStatus <> ''
        AND oldStatus <> newStatus
    GROUP BY date(timestamp, 'unixepoch')
)
SELECT
    d.day,
    COALESCE(c.status_changes, 0) AS status_changes
FROM date_range d
LEFT JOIN daily_changes c
    ON d.day = c.day
ORDER BY d.day;
