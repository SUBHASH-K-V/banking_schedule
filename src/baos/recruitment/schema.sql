PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS recruitment_bodies (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    official_website TEXT NOT NULL,
    careers_url TEXT NOT NULL,
    official_domains_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS recruitment_cycles (
    id INTEGER PRIMARY KEY,
    recruitment_body_id INTEGER NOT NULL REFERENCES recruitment_bodies(id),
    title TEXT NOT NULL,
    recruitment_year TEXT,
    notification_status TEXT NOT NULL CHECK (
        notification_status IN ('awaiting_official_notification', 'officially_announced', 'closed', 'cancelled')
    ),
    official_notification_url TEXT,
    official_source_url TEXT NOT NULL,
    source_checked_at TEXT NOT NULL,
    notification_date TEXT,
    application_start_date TEXT,
    application_end_date TEXT,
    prelims_date TEXT,
    mains_date TEXT,
    interview_date TEXT,
    selection_process TEXT,
    eligibility TEXT,
    salary TEXT,
    notes TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(recruitment_body_id, title, recruitment_year)
);

CREATE INDEX IF NOT EXISTS idx_cycles_body ON recruitment_cycles(recruitment_body_id);
CREATE INDEX IF NOT EXISTS idx_cycles_status ON recruitment_cycles(notification_status);

CREATE TABLE IF NOT EXISTS recruitment_milestones (
    id INTEGER PRIMARY KEY,
    recruitment_cycle_id INTEGER NOT NULL REFERENCES recruitment_cycles(id) ON DELETE CASCADE,
    code TEXT NOT NULL,
    label TEXT NOT NULL,
    starts_on TEXT NOT NULL,
    ends_on TEXT,
    date_confidence TEXT NOT NULL CHECK (
        date_confidence IN ('official_confirmed', 'official_tentative')
    ),
    official_source_url TEXT NOT NULL,
    source_checked_at TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(recruitment_cycle_id, code)
);

CREATE INDEX IF NOT EXISTS idx_milestones_start ON recruitment_milestones(starts_on);

CREATE TABLE IF NOT EXISTS official_sources (
    id INTEGER PRIMARY KEY,
    recruitment_body_id INTEGER NOT NULL REFERENCES recruitment_bodies(id) ON DELETE CASCADE,
    url TEXT NOT NULL UNIQUE,
    source_type TEXT NOT NULL CHECK (source_type IN ('career_page', 'notification')),
    label TEXT NOT NULL,
    last_checked_at TEXT,
    last_http_status INTEGER,
    last_content_sha256 TEXT,
    last_successful_at TEXT,
    last_error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_sources_body ON official_sources(recruitment_body_id);

CREATE TABLE IF NOT EXISTS planned_calendar_events (
    id INTEGER PRIMARY KEY,
    source TEXT NOT NULL,
    source_key TEXT NOT NULL,
    calendar_name TEXT NOT NULL,
    summary TEXT NOT NULL,
    description TEXT NOT NULL,
    url TEXT,
    starts_on TEXT NOT NULL,
    ends_on TEXT,
    status TEXT NOT NULL CHECK (status IN ('CONFIRMED', 'TENTATIVE')),
    categories_json TEXT NOT NULL,
    reminder_days_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(source, source_key)
);

CREATE INDEX IF NOT EXISTS idx_planned_events_calendar ON planned_calendar_events(calendar_name, starts_on);

CREATE TABLE IF NOT EXISTS certification_tracks (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    provider TEXT NOT NULL,
    official_website TEXT NOT NULL,
    official_schedule_status TEXT NOT NULL CHECK (
        official_schedule_status IN ('awaiting_official_notification', 'officially_announced')
    ),
    progress_status TEXT NOT NULL CHECK (
        progress_status IN ('not_started', 'in_progress', 'completed', 'paused')
    ),
    target_date TEXT,
    notes TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS study_profiles (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    exam_focus TEXT NOT NULL,
    daily_minutes INTEGER NOT NULL CHECK (daily_minutes BETWEEN 30 AND 960),
    days_until_exam INTEGER NOT NULL CHECK (days_until_exam BETWEEN 1 AND 1460),
    subject_scores_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
