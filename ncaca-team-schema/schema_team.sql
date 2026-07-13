-- ============================================================
-- NCACA (National Context-Aware Cognitive Assessment) DB
-- Translated from NCANCA_DB.dbml (team schema)
-- ============================================================

-- ================================
-- Reference Tables
-- ================================

CREATE TABLE IF NOT EXISTS grade (
    grade_id    VARCHAR PRIMARY KEY,
    grade_name  VARCHAR NOT NULL
);

CREATE TABLE IF NOT EXISTS schools (
    school_id   VARCHAR PRIMARY KEY,
    zec_code    VARCHAR UNIQUE,
    school_name VARCHAR,
    school_type VARCHAR,
    region      VARCHAR,
    district    VARCHAR,
    country     VARCHAR
);

CREATE TABLE IF NOT EXISTS cycle (
    cycle_id    VARCHAR PRIMARY KEY,
    cycle_name  VARCHAR NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS competency (
    competency_id VARCHAR PRIMARY KEY,       -- e.g. 'E-A1'
    grade_id      VARCHAR NOT NULL REFERENCES grade(grade_id),
    subject       VARCHAR NOT NULL,
    description   TEXT NOT NULL
);

-- ================================
-- Registry
-- ================================

CREATE TABLE IF NOT EXISTS students (
    student_id   VARCHAR PRIMARY KEY,
    school_id    VARCHAR REFERENCES schools(school_id),
    grade_id     VARCHAR REFERENCES grade(grade_id),
    student_code VARCHAR UNIQUE,
    gender       VARCHAR,
    age          INTEGER
);

CREATE TABLE IF NOT EXISTS teachers (
    teacher_id   VARCHAR PRIMARY KEY,
    school_id    VARCHAR REFERENCES schools(school_id),
    grade_id     VARCHAR REFERENCES grade(grade_id),
    teacher_code VARCHAR
);

CREATE TABLE IF NOT EXISTS student_disabilities (
    student_id       VARCHAR REFERENCES students(student_id),
    disability_type  VARCHAR,
    PRIMARY KEY (student_id, disability_type)
);

-- ================================
-- Assessment Cycle & Booklets
-- ================================

CREATE TABLE IF NOT EXISTS assessment_sessions (
    session_id      VARCHAR PRIMARY KEY,
    cycle_id        VARCHAR REFERENCES cycle(cycle_id),
    school_id       VARCHAR REFERENCES schools(school_id),   -- venue
    assessment_date DATE,
    start_time      TIME,
    mode            VARCHAR                                   -- 'online' / 'offline-OMR'
);

CREATE TABLE IF NOT EXISTS booklet_sets (
    booklet_set_id VARCHAR PRIMARY KEY,      -- e.g. '1'..'N'
    grade_id       VARCHAR NOT NULL REFERENCES grade(grade_id),
    cycle_id       VARCHAR NOT NULL REFERENCES cycle(cycle_id)
);

-- ================================
-- Question Bank (shared: SQ / TQ / PQ / AT)
-- ================================

CREATE TABLE IF NOT EXISTS questions (
    question_id     VARCHAR PRIMARY KEY,
    qn_type         VARCHAR NOT NULL,        -- 'SQ' / 'TQ' / 'PQ' / 'AT'
    question_text   TEXT NOT NULL,
    booklet_set_id  VARCHAR REFERENCES booklet_sets(booklet_set_id),   -- AT only
    competency_id   VARCHAR REFERENCES competency(competency_id),      -- AT only
    question_no     INTEGER,
    correct_option  VARCHAR                                            -- letter, e.g. 'A'
);

CREATE TABLE IF NOT EXISTS options (
    option_id       VARCHAR PRIMARY KEY,
    question_id     VARCHAR NOT NULL REFERENCES questions(question_id),
    booklet_set_id  VARCHAR NOT NULL REFERENCES booklet_sets(booklet_set_id),
    option_text     VARCHAR NOT NULL
);

-- ================================
-- Achievement Test
-- flow: booklet_sets -> questions -> at_responses -> at_scores
-- ================================

CREATE TABLE IF NOT EXISTS at_responses (
    response_id      VARCHAR PRIMARY KEY,
    student_id       VARCHAR REFERENCES students(student_id),
    question_id      VARCHAR REFERENCES questions(question_id),
    selected_option   TEXT                                      -- supports multiple, e.g. 'A,D'
);

CREATE TABLE IF NOT EXISTS at_scores (
    score_id        VARCHAR PRIMARY KEY,
    student_id      VARCHAR REFERENCES students(student_id),
    booklet_set_id  VARCHAR REFERENCES booklet_sets(booklet_set_id),
    competency_id   VARCHAR REFERENCES competency(competency_id),
    score           NUMERIC
);

-- ================================
-- Contextual Responses (SQ / TQ / PQ)
-- ================================

CREATE TABLE IF NOT EXISTS sq_responses (
    sq_response_id    VARCHAR PRIMARY KEY,
    school_id         VARCHAR REFERENCES schools(school_id),
    question_id       VARCHAR REFERENCES questions(question_id),
    selected_response TEXT,
    score             NUMERIC
);

CREATE TABLE IF NOT EXISTS tq_responses (
    tq_response_id    VARCHAR PRIMARY KEY,
    teacher_id        VARCHAR REFERENCES teachers(teacher_id),
    question_id       VARCHAR REFERENCES questions(question_id),
    selected_response TEXT,
    score             NUMERIC
);

CREATE TABLE IF NOT EXISTS pq_responses (
    pq_response_id    VARCHAR PRIMARY KEY,
    student_id        VARCHAR REFERENCES students(student_id),
    question_id       VARCHAR REFERENCES questions(question_id),
    selected_response TEXT,
    score             NUMERIC
);

-- ================================
-- Helpful indexes for the mapping workflow
-- ================================
CREATE INDEX IF NOT EXISTS idx_questions_booklet_set ON questions(booklet_set_id);
CREATE INDEX IF NOT EXISTS idx_questions_competency ON questions(competency_id);
CREATE INDEX IF NOT EXISTS idx_options_question ON options(question_id);
CREATE INDEX IF NOT EXISTS idx_options_booklet_set ON options(booklet_set_id);
CREATE INDEX IF NOT EXISTS idx_competency_grade ON competency(grade_id);