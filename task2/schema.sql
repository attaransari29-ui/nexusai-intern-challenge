CREATE TABLE call_records (

    id SERIAL PRIMARY KEY,

    customer_phone VARCHAR(20) NOT NULL,

    channel VARCHAR(20) NOT NULL
        CHECK (channel IN ('voice','whatsapp','chat')),

    transcript TEXT NOT NULL,

    ai_response TEXT NOT NULL,

    intent_type VARCHAR(50),

    outcome VARCHAR(20) NOT NULL
        CHECK (outcome IN ('resolved','escalated','failed')),

    confidence_score NUMERIC(3,2)
        CHECK (confidence_score >= 0 AND confidence_score <= 1),

    csat_score INTEGER
        CHECK (csat_score BETWEEN 1 AND 5),

    duration INTEGER NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- Index 1
CREATE INDEX idx_customer_recent
ON call_records(customer_phone, created_at DESC);
-- WHY: Speeds up lookup of recent calls for a specific customer


-- Index 2
CREATE INDEX idx_intent_type
ON call_records(intent_type);
-- WHY: Helps analytics queries that group by intent


-- Index 3
CREATE INDEX idx_created_at
ON call_records(created_at DESC);
-- WHY: Improves performance for time-based queries like last 7 days