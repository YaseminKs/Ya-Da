# Ya-Da — Authentication Testing Report

## 1. Implementation Scope

- SQLite database and users table
- User registration and login endpoints
- Argon2id password hashing
- Input validation
- Parameterized SQL queries
- Sensitive data protection

## 2. Testing Tools

- Pytest
- FastAPI TestClient
- pytest-cov
- SQLite isolated test database

## 3. Testing Methodology

- Unit Testing
- API Integration Testing
- Database Integration Testing
- Bottom-Up Integration approach using a Test Driver
- Black-Box Testing
- White-Box Coverage Measurement
- Equivalence Partitioning
- Three-Value Boundary Value Analysis
- Positive and Negative Testing
- Security Testing
- Confirmation Testing
- Regression Testing
- Test Isolation

## 4. Testing Results

| Stage | Passed | Failed |
|---|---:|---:|
| Initial baseline | 1 | 0 |
| Database testing | 4 | 0 |
| Password hashing | 9 | 0 |
| Authentication testing | 29 | 0 |
| Additional security testing | 30 | 1 |
| After defect fixing | 31 | 0 |

## 5. Final Results — December 9, 2026

| Metric | Result |
|---|---:|
| Total test cases | 31 |
| Passed | 31 |
| Failed | 0 |
| Pass rate | 100% |
| Statement coverage | 100% |
| Branch coverage | 100% |
| Covered statements | 83/83 |
| Covered branches | 2/2 |
| Execution time | 3.18 seconds |
| Warnings | 1 |

## 6. Defect Report — BUG-001

**Title:** Password Exposure in Validation Error Responses

**Expected result:** Invalid passwords should be rejected without exposing sensitive input.

**Actual result:** The HTTP 422 validation response contained the original password.

**Resolution:** Implemented a centralized validation exception handler that excludes raw input and context fields from validation error responses.

**Confirmation testing:** Passed in the final test suite.

**Regression testing:** All 31 tests passed after the fix.

**Status:** Fixed and verified for the tested scenario.

## 7. Limitations

- Coverage metrics apply only to the current backend modules.
- Full coverage does not guarantee the absence of defects or vulnerabilities.
- Frontend integration has not been verified.
- Session and token management have not been implemented.
- SQL injection testing remains limited.
- One Starlette/HTTPX deprecation warning remains.
- CI/CD execution has not yet been verified for this implementation.

## 8. Reproducing the Tests

Run:

`python -m pytest --cov=app --cov-branch --cov-report=term-missing`