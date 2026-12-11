# Session Management and Authentication Security Testing

**Project:** Ya-Da E-Commerce Application
**Course:** Software Test Engineering
**Phase:** 2 — Session Management and Logout
**Contributor:** Dalya Lubbad
**Branch:** `dalya-session-management`
**Verification date:** 11 December 2026
**Status:** Implementation and local verification complete; integration review pending.

## 1. Objective and scope

Phase 1 implemented registration, credential verification and password protection. Successful login previously returned user identity without establishing an authenticated session. Phase 2 extends this foundation with database-backed sessions, reusable authenticated-user validation and server-side logout. The resulting identity dependency is intended for future cart and order endpoints.

Acceptance criteria are successful session creation after valid login; rejection of missing, invalid and expired tokens with HTTP 401; retrieval of only the authenticated user's ID and email; server-side invalidation on logout; rejection of the same token after logout; and automated verification without exposing password data.

## 2. Architecture and implementation

| Module | Responsibility |
|---|---|
| `app/db.py` | SQLite connection, foreign-key enforcement, schema initialization |
| `app/security.py` | Argon2 password protection, secure token generation and SHA-256 token hashing |
| `app/sessions.py` | Session creation, validation and revocation |
| `app/auth.py` | Authentication endpoints and reusable FastAPI dependencies |
| `app/schemas.py` | Request validation and response contracts |
| `app/main.py` | Existing application lifespan and sanitized validation-error handler, retained unchanged |
| `tests/test_auth.py` | Maintained authentication regression suite |
| `tests/test_sessions.py` | New session and security tests |

### 2.1 Database design

The existing users table is preserved. `init_db()` creates the sessions table and its index if absent. `get_db_connection()` enables SQLite foreign-key enforcement for each connection and configures row-based access.

```mermaid
erDiagram
    USERS ||--o{ SESSIONS : has
    USERS {
        INTEGER id PK
        TEXT email UK
        TEXT password_hash
    }
    SESSIONS {
        INTEGER id PK
        INTEGER user_id FK
        TEXT token_hash UK
        INTEGER created_at
        INTEGER expires_at
        INTEGER revoked_at
    }
```

| Session field | Constraint and meaning |
|---|---|
| id | Integer primary key, autoincrement |
| user_id | Non-null foreign key referencing users.id |
| token_hash | Non-null unique SHA-256 digest |
| created_at | Non-null Unix timestamp in seconds |
| expires_at | Non-null Unix timestamp in seconds; greater than created_at |
| revoked_at | Nullable Unix timestamp; NULL means not explicitly revoked |

`ON DELETE CASCADE` removes sessions when their owner is deleted. `idx_sessions_user_id` indexes the foreign key. Parameterized SQL separates values from SQL statements. The one-to-many relationship permits independent sessions for the same user.

### 2.2 Security design decisions

- Opaque server-side sessions were selected instead of JWTs to support direct revocation through SQLite.
- `generate_session_token()` uses `secrets.token_urlsafe(32)`, producing a 43-character token from 256 bits of random input.
- `hash_session_token()` computes a 64-character SHA-256 hexadecimal digest. Only the digest is stored in the sessions table. SHA-256 is appropriate here because tokens are randomly generated with high entropy; user passwords continue to use Argon2id.
- The fixed lifetime is 3,600 seconds from creation. This is a project design choice, not an explicit stakeholder requirement. There is no sliding expiration.
- Clients transmit tokens in the Authorization header using the Bearer scheme. Login responses include `Cache-Control: no-store`.
- Logout revokes only the supplied session, retaining its database record. Other sessions remain valid independently.

### 2.3 Session engine

| Function | Implementation and outcome |
|---|---|
| `create_session(user_id)` | Generates a token and digest, calculates creation and expiration timestamps, inserts the session, commits, returns the original token and closes the connection in finally. |
| `validate_session(token)` | Rejects empty input, hashes the token, joins sessions with users and requires a matching digest, NULL revoked_at and expires_at greater than current time. Returns a dictionary containing ID and email, or None. |
| `revoke_session(token)` | Rejects empty input; updates revoked_at only for a matching, unrevoked and unexpired session. Commits and returns whether exactly one row was updated. |
| `get_session_token()` | Extracts credentials through HTTPBearer(auto_error=False); missing or unsupported credentials produce the common 401 response. |
| `get_current_user()` | Calls validate_session and rejects invalid sessions. FastAPI Depends allows reuse in protected endpoints. |
| `unauthorized_exception()` | Returns HTTP 401 with detail `Invalid or expired session` and WWW-Authenticate: Bearer. |

### 2.4 API contracts

| Method and path | Authentication | Successful response | Relevant rejection |
|---|---|---|---|
| POST /auth/register | None | 201, id and email | 409 duplicate; 422 invalid input |
| POST /auth/login | Email/password | 200, id, email, access_token, token_type | 401 invalid credentials; 422 invalid input |
| GET /auth/me | Bearer token | 200, id and email only | 401 invalid session |
| POST /auth/logout | Bearer token | 200, message | 401 invalid session |
| GET /health | None | 200, status and commit | Unchanged |

Login retains the existing dummy-hash verification path for unknown accounts and creates a session only after successful credential verification. `LoginResponse` inherits `UserResponse` and adds access_token and the literal bearer token type. `LogoutResponse` contains a message. The existing validation handler omits raw input values from validation errors.

```mermaid
sequenceDiagram
    participant C as Client
    participant A as Authentication API
    participant D as SQLite
    C->>A: POST /auth/login
    A->>D: Retrieve user and verify credentials
    A->>D: Insert token digest and expiration
    A-->>C: 200 and bearer token
    C->>A: GET /auth/me with token
    A->>D: Validate digest and session state
    A-->>C: 200, ID and email
    C->>A: POST /auth/logout with token
    A->>D: Set revoked_at
    A-->>C: 200, logged out
    C->>A: GET /auth/me with same token
    A->>D: Validate session
    A-->>C: 401 Unauthorized
```

## 3. Test strategy and environment

Testing combines direct component checks, API integration tests using FastAPI TestClient, database assertions, regression testing, structural coverage measurement and manual API verification through Swagger UI. The autouse fixture in `tests/conftest.py` redirects DB_PATH to a temporary database and initializes the schema for each test. This prevents test data from contaminating the local application database.

Environment: Windows, Python 3.14.6, pytest 9.2.0, pytest-cov 7.1.0, SQLite and FastAPI. The manual application runs locally at `http://127.0.0.1:8000/docs`.

### 3.1 Test design techniques

- **Equivalence partitioning:** valid, missing, invalid, expired and unsupported authorization inputs.
- **Boundary value analysis:** one second before expiration, exactly at expiration and one second after expiration. These are the three selected values around the expiration threshold; this does not claim exhaustive coverage of every possible time-domain boundary.
- **State transition testing:** active sessions become revoked on logout or invalid at expiration; repeated access is checked after transitions.
- **Security testing:** response data minimization, hashed token storage, failed-login behavior and rejection of revoked credentials.
- **Database integrity testing:** foreign-key rejection and cascade deletion.
- **Structural testing:** statement and branch coverage measured with pytest-cov.
- **Regression and confirmation testing:** preserve earlier authentication behavior and rerun tests after correcting development errors.

```mermaid
stateDiagram-v2
    [*] --> Active: Successful login
    Active --> Active: Valid authenticated request
    Active --> Revoked: Successful logout
    Active --> Expired: Expiration reached
    Revoked --> Revoked: Reuse rejected (401)
    Expired --> Expired: Reuse rejected (401)
```

Expiration is evaluated dynamically against the stored timestamp; it does not require a database status update. Tests use monkeypatch to simulate time without waiting an hour. The current patch changes the shared time module's time function temporarily; a dedicated injectable clock would improve isolation in future work.

## 4. Automated test inventory and traceability

The new suite contains 20 test functions and 22 collected cases. All 22 passed in the reported full-suite run.

| ID | Test function (test_ prefix omitted) | Expected result | Technique |
|---|---|---|---|
| S01 | login_creates_session | 43-character token, bearer type, correct owner, active record, correct TTL | Integration / DB |
| S02 | me_with_valid_session | 200; exact ID and email | Positive / EP |
| S03 | me_without_token | 401; Bearer challenge | Negative / EP |
| S04 | me_with_invalid_token | 401 | Negative / EP |
| S05 | me_with_wrong_authorization_scheme | 401 | Negative / EP |
| S06 | me_with_expired_session | 401 | EP / state |
| S07 | successful_logout | 200; success message; revoked_at populated | State / DB |
| S08 | token_cannot_be_reused_after_logout | Access 200, logout 200, subsequent access 401 | State / security |
| S09 | repeated_logout | First 200, second 401 | State |
| S10 | me_does_not_expose_sensitive_data | Exact ID/email fields; no password, Argon2 marker or token | Security |
| S11 | session_token_is_stored_as_hash | Stored digest differs from raw token and matches SHA-256 result | Security / DB |
| S12 | multiple_sessions_are_independent | Distinct tokens; revoked token 401, other token 200 | State / integration |
| S13 | failed_login_does_not_create_session | 401; zero sessions | Negative / DB |
| S14 | session_expiration_boundaries (-1) | 200 | BVA |
| S15 | session_expiration_boundaries (0) | 401 | BVA |
| S16 | session_expiration_boundaries (+1) | 401 | BVA |
| S17 | session_requires_existing_user | SQLite IntegrityError | DB integrity |
| S18 | user_deletion_removes_sessions | Zero remaining sessions | DB integrity |
| S19 | validate_empty_token | None | Defensive component test |
| S20 | revoke_empty_token | False | Defensive component test |
| S21 | logout_with_invalid_token | 401 | Negative / EP |
| S22 | logout_without_token | 401 | Negative / EP |

### 4.1 Requirements traceability matrix

| Requirement | Automated evidence | Manual evidence |
|---|---|---|
| Create session after valid login | S01, S13 | MT-03 |
| Authenticate current user | S02, S12 | MT-04 |
| Reject missing, invalid and expired credentials | S03–S06, S14–S16 | MT-02 (missing token) |
| Server-side logout | S07, S09, S21, S22 | MT-05 |
| Reject revoked token | S08, S12 | MT-06 |
| Protect sensitive information | S10, S11; maintained authentication tests | MT-01, MT-03, MT-04 |
| Maintain database integrity | S17, S18 | Not manually tested |

## 5. Manual API verification

Six manual test cases were executed through Swagger UI. Configuring Swagger's Authorize dialog was a preparatory action, not a seventh test. The same local test account and token were used across the authenticated lifecycle.

| ID | Action | Expected | Observed | Result |
|---|---|---|---|---|
| MT-01 | Register test account | 201, ID/email | 201, ID 1 and email | PASS |
| MT-02 | GET /auth/me without token | 401 | 401, invalid or expired session | PASS |
| MT-03 | Login with valid credentials | 200, bearer token | 200, token returned, no-store header | PASS |
| MT-04 | GET /auth/me with token | 200, correct identity | 200, ID 1 and email | PASS |
| MT-05 | POST /auth/logout with token | 200 | 200, Logged out successfully | PASS |
| MT-06 | GET /auth/me with same revoked token | 401 | 401, invalid or expired session | PASS |

The final test retained the authorization header after logout, distinguishing server-side invalidation from merely clearing credentials in the client. Automated S07 independently checks the database revocation timestamp.

Suggested evidence filenames (screenshots must be redacted and saved separately; they are not embedded in this document): `MT-01-registration-success.png`, `MT-02-unauthorized-access.png`, `MT-03-login-success.png`, `MT-04-authenticated-user.png`, `MT-05-logout-success.png`, `MT-06-revoked-token-reuse.png`. Remove raw tokens, credentials and sensitive request headers before sharing evidence.

## 6. Results and coverage

| Metric | Phase 1 baseline | Phase 2 final local run |
|---|---:|---:|
| Collected and passed | 31 | 53 |
| Failed | 0 | 0 |
| Executable statements | 83 | 158 |
| Measured branches | 2 | 14 |
| Statement coverage | 100% | 100% |
| Branch coverage | 100% | 100% |
| Warnings | 1 | 1 |
| Execution time | 3.71 s | 5.49 s |

The test suite increased by 22 cases (70.97%). The final run reported no missing statements or partial branches. Runtime measurements are individual local observations, not a performance benchmark.

| Test file | Cases |
|---|---:|
| test_auth.py | 22 |
| test_db.py | 3 |
| test_health.py | 1 |
| test_security.py | 5 |
| test_sessions.py | 22 |
| Total | 53 |

| Application module | Statements | Branches | Coverage |
|---|---:|---:|---:|
| auth.py | 56 | 8 | 100% |
| db.py | 19 | 0 | 100% |
| main.py | 22 | 0 | 100% |
| schemas.py | 10 | 0 | 100% |
| security.py | 13 | 0 | 100% |
| sessions.py | 38 | 6 | 100% |
| Total | 158 | 14 | 100% |

Coverage is limited to measured Python application code; it is not proof of complete security, all possible execution paths, SQL coverage or frontend correctness.

## 7. Development incidents and corrective actions

| Incident | Detection | Cause and correction | Confirmation |
|---|---|---|---|
| DEF-002: ImportError during collection | Pytest collection interrupted | Security code was placed in schemas.py; restored schema definitions and checked security.py | 31 tests passed after correction |
| TM-01: Login response assertion mismatch | Regression test failure | Existing assertion expected only ID/email; updated test to include token fields while retaining sensitive-data checks | Corrected regression suite passed |
| TM-02: Missing registration security test | Collection count fell from 31 to 30 | Registration response protection test was absent during maintenance; restored and strengthened assertions | Original count restored; 31 tests passed |

The first incident was an implementation/file-editing error. The latter two were test-maintenance issues rather than demonstrated vulnerabilities in the new session engine. The final full run passed 53 cases.

## 8. Reproduction instructions

From the repository root with the project virtual environment active and dependencies installed:

```powershell
python -m pytest tests/test_sessions.py -v
python -m pytest --cov=app --cov-branch --cov-report=term-missing
python -m uvicorn app.main:app --reload
```

Open `/docs` on the local server. Register a disposable account, call /auth/me without authorization, log in, copy the token into Swagger Authorize, call /auth/me, call /auth/logout and call /auth/me again without clearing the token. Expected statuses: 201, 401, 200, 200, 200, 401. Do not commit the local database or live tokens.

## 9. Limitations and remaining work

- The existing Starlette TestClient/httpx deprecation warning remains unresolved; it did not cause test failures.
- The 401 response is not explicitly documented in OpenAPI, although runtime behavior was verified.
- Frontend integration, HTTPS deployment, browser token storage and cart/order authorization are not verified by this phase.
- Concurrent request behavior, cross-account resource authorization, load testing and comprehensive penetration testing are outside the executed suite.
- No automatic cleanup of expired/revoked sessions, refresh tokens, idle timeout or global logout is implemented.
- The test clock patch could be narrowed through dependency injection; explicit expired-token logout and additional database constraint tests could strengthen the suite.
- Local results are verified from supplied terminal and Swagger evidence, not an independently rerun environment.
- Phase 2 commit, push, CI execution and peer review remain pending as of this report. The earlier authentication PR's merge status must be checked before selecting the final PR base.

## 10. Conclusion

The implemented session engine satisfies the locally tested functional acceptance criteria and provides reusable authenticated identity for future e-commerce features. All 53 automated tests and six manual API cases passed, with 100% measured statement and branch coverage. The strongest evidence for logout correctness is the combination of the persisted revocation timestamp and rejection of the same previously valid token. Final integration acceptance remains subject to CI and peer review.
