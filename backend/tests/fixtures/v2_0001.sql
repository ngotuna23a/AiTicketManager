-- Frozen synthetic v2.0.0 schema/seed; no accounts, sessions, tickets or credentials.
BEGIN TRANSACTION;
CREATE TABLE ai_budget_accounts (
	id VARCHAR(36) NOT NULL, 
	cap_micro_usd INTEGER NOT NULL, 
	usable_micro_usd INTEGER NOT NULL, 
	spent_micro_usd INTEGER NOT NULL, 
	reserved_micro_usd INTEGER NOT NULL, 
	disabled BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	CHECK (cap_micro_usd BETWEEN 0 AND 5000000), 
	CHECK (usable_micro_usd BETWEEN 0 AND cap_micro_usd), 
	CHECK (spent_micro_usd >= 0 AND reserved_micro_usd >= 0)
);
INSERT INTO "ai_budget_accounts" VALUES('9061f878-2aae-4686-9f18-1bf80baf9c6f',5000000,4000000,0,0,0);
CREATE TABLE ai_operations (
	id VARCHAR(36) NOT NULL, 
	grant_id VARCHAR(36) NOT NULL, 
	ticket_id INTEGER, 
	requested_by INTEGER NOT NULL, 
	idempotency_key VARCHAR(128) NOT NULL, 
	request_hash VARCHAR(64) NOT NULL, 
	ticket_version INTEGER NOT NULL, 
	provider VARCHAR(6) NOT NULL, 
	model VARCHAR(80) NOT NULL, 
	state VARCHAR(16) NOT NULL, 
	reserved_micro_usd INTEGER NOT NULL, 
	actual_micro_usd INTEGER, 
	input_tokens INTEGER, 
	output_tokens INTEGER, 
	rate_card_version VARCHAR(32) NOT NULL, 
	persisted_ticket_version INTEGER, 
	created_at DATETIME NOT NULL, 
	settled_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (requested_by, idempotency_key), 
	CHECK (state IN ('RESERVED','DISPATCHED','SETTLED','UNSETTLED','CANCELLED')), 
	FOREIGN KEY(grant_id) REFERENCES live_approval_grants (id), 
	FOREIGN KEY(ticket_id) REFERENCES tickets (id) ON DELETE SET NULL, 
	FOREIGN KEY(requested_by) REFERENCES users (id)
);
CREATE TABLE alembic_version (
	version_num VARCHAR(32) NOT NULL, 
	CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);
INSERT INTO "alembic_version" VALUES('v2_0001');
CREATE TABLE auth_sessions (
	id VARCHAR(36) NOT NULL, 
	user_id INTEGER NOT NULL, 
	expires_at INTEGER NOT NULL, 
	revoked_at INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
CREATE TABLE auth_throttle (
	key_digest VARCHAR(64) NOT NULL, 
	window INTEGER NOT NULL, 
	attempts INTEGER NOT NULL, 
	expires_at INTEGER NOT NULL, 
	PRIMARY KEY (key_digest, window)
);
CREATE TABLE categories (
	id INTEGER NOT NULL, 
	code VARCHAR(16) NOT NULL, 
	name VARCHAR(40) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (code)
);
INSERT INTO "categories" VALUES(1,'TECHNICAL','Technical');
INSERT INTO "categories" VALUES(2,'BILLING','Billing');
INSERT INTO "categories" VALUES(3,'ACCOUNT','Account');
INSERT INTO "categories" VALUES(4,'OTHER','Other');
CREATE TABLE live_approval_grants (
	id VARCHAR(36) NOT NULL, 
	budget_id VARCHAR(36) NOT NULL, 
	provider VARCHAR(6) NOT NULL, 
	model VARCHAR(80) NOT NULL, 
	approval_reference VARCHAR(200) NOT NULL, 
	expires_at INTEGER NOT NULL, 
	revoked_at INTEGER, 
	request_limit INTEGER NOT NULL, 
	requests_consumed INTEGER NOT NULL, 
	cost_limit_micro_usd INTEGER NOT NULL, 
	reservation_micro_usd INTEGER NOT NULL, 
	bounds_verified BOOLEAN NOT NULL, 
	rates_verified BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	CHECK (provider IN ('CLAUDE','GEMINI')), 
	CHECK (request_limit BETWEEN 1 AND 100), 
	CHECK (cost_limit_micro_usd BETWEEN 1 AND 4000000), 
	CHECK (reservation_micro_usd BETWEEN 50000 AND 4000000), 
	FOREIGN KEY(budget_id) REFERENCES ai_budget_accounts (id)
);
CREATE TABLE refresh_tokens (
	digest VARCHAR(64) NOT NULL, 
	session_id VARCHAR(36) NOT NULL, 
	expires_at INTEGER NOT NULL, 
	consumed_at INTEGER, 
	PRIMARY KEY (digest), 
	FOREIGN KEY(session_id) REFERENCES auth_sessions (id)
);
CREATE TABLE tickets (
	id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT, 
	owner_id INTEGER NOT NULL, 
	title VARCHAR(120) NOT NULL, 
	description TEXT NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	priority VARCHAR(6) NOT NULL, 
	category_id INTEGER, 
	summary VARCHAR(300), 
	classification_source VARCHAR(6), 
	classified_at DATETIME, 
	version INTEGER NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	CHECK (length(trim(title)) BETWEEN 1 AND 120), 
	CHECK (length(trim(description)) BETWEEN 1 AND 2000), 
	CHECK (status IN ('OPEN','IN_PROGRESS','RESOLVED')), 
	CHECK (priority IN ('LOW','MEDIUM','HIGH')), 
	CHECK (classification_source IS NULL OR classification_source IN ('MOCK','GEMINI','CLAUDE')), 
	CHECK (summary IS NULL OR length(trim(summary)) BETWEEN 1 AND 300), 
	CHECK ((summary IS NULL AND classification_source IS NULL AND classified_at IS NULL) OR (summary IS NOT NULL AND classification_source IS NOT NULL AND classified_at IS NOT NULL)), 
	CHECK (version BETWEEN 1 AND 9007199254740991), 
	FOREIGN KEY(owner_id) REFERENCES users (id), 
	FOREIGN KEY(category_id) REFERENCES categories (id)
);
CREATE TABLE users (
	id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT, 
	email_normalized VARCHAR(254) NOT NULL, 
	display_name VARCHAR(80) NOT NULL, 
	password_hash VARCHAR(512) NOT NULL, 
	role VARCHAR(8) NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	version INTEGER NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	CHECK (role IN ('CUSTOMER','STAFF','ADMIN')), 
	UNIQUE (email_normalized)
);
CREATE INDEX ix_users_role_active ON users (role, is_active);
CREATE INDEX ix_auth_throttle_expires_at ON auth_throttle (expires_at);
CREATE INDEX ix_auth_sessions_user_id ON auth_sessions (user_id);
CREATE INDEX ix_tickets_status_priority ON tickets (status, priority, created_at, id);
CREATE INDEX ix_tickets_owner_created ON tickets (owner_id, created_at, id);
CREATE INDEX ix_refresh_tokens_session_id ON refresh_tokens (session_id);
CREATE INDEX ix_operations_grant_state ON ai_operations (grant_id, state);
DELETE FROM "sqlite_sequence";
COMMIT;
