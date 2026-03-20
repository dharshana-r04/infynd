from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from backend.config import DATABASE_URL


engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def init_db() -> None:
    base_engine = create_engine("mysql+pymysql://root:krishna00@localhost:3306", pool_pre_ping=True)
    with base_engine.connect() as conn:
        conn.execute(text("CREATE DATABASE IF NOT EXISTS agentforge"))
        conn.commit()
    base_engine.dispose()

    with engine.connect() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS agents (
                    id VARCHAR(36) PRIMARY KEY,
                    name VARCHAR(255),
                    description TEXT,
                    task_type VARCHAR(100),
                    config JSON,
                    status VARCHAR(50) DEFAULT 'active',
                    trigger_type VARCHAR(32) DEFAULT 'manual',
                    trigger_config TEXT,
                    department_scope VARCHAR(64),
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP NULL
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS agent_runs (
                    id VARCHAR(36) PRIMARY KEY,
                    agent_id VARCHAR(36),
                    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP NULL,
                    status VARCHAR(50),
                    summary JSON
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS screening_results (
                    id VARCHAR(36) PRIMARY KEY,
                    run_id VARCHAR(36),
                    agent_id VARCHAR(36),
                    candidate_name VARCHAR(255),
                    candidate_email VARCHAR(255),
                    score INTEGER,
                    verdict VARCHAR(20),
                    reason TEXT,
                    email_subject VARCHAR(500),
                    email_body LONGTEXT,
                    email_sent BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS email_logs (
                    id VARCHAR(36) PRIMARY KEY,
                    run_id VARCHAR(36),
                    agent_id VARCHAR(36),
                    task_type VARCHAR(100),
                    to_email VARCHAR(255),
                    from_email VARCHAR(255),
                    subject VARCHAR(500),
                    body LONGTEXT,
                    status VARCHAR(50),
                    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS mcp_connections (
                    id VARCHAR(36) PRIMARY KEY,
                    agent_id VARCHAR(36),
                    tool_name VARCHAR(100),
                    status VARCHAR(50) DEFAULT 'connected',
                    connected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS agent_memory (
                    id VARCHAR(36) PRIMARY KEY,
                    agent_id VARCHAR(36),
                    content TEXT,
                    memory_type VARCHAR(50),
                    importance_score FLOAT,
                    run_id VARCHAR(36),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.commit()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
