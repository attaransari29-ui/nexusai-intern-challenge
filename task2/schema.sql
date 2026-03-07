CREATE DATABASE IF NOT EXISTS telecom_support;

USE telecom_support;

CREATE TABLE IF NOT EXISTS call_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_phone VARCHAR(20) NOT NULL,
    channel VARCHAR(20) NOT NULL,
    transcript TEXT NOT NULL,
    ai_response TEXT NOT NULL,
    intent_type VARCHAR(50),
    outcome VARCHAR(20),
    confidence_score FLOAT,
    csat_score INT,
    duration INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);