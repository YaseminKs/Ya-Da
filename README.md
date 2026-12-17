# ya da — Curated Goods & Apparel

*"Ya da"* means *"or"* in Turkish. **ya da** is a concept e-commerce website that shows products in curated pairs (*this, ya da that*), so shoppers choose between two well-considered options instead of scrolling an endless catalog.

## Features (main page)

- Editorial hero that shows two products side by side
- **Comparative Sets**: an interactive *ya da* switcher that swaps between paired products (Outerwear & Knit / Vessels & Light)
- Add-to-bag counter, wishlist toggle and confirmation messages
- Category tiles, brand story, client voices and lookbook sections
- **All Products** page (`products.html`): the full product list with category filter and sorting; the list itself is in `js/products.js`
- Newsletter form with email validation
- Responsive layout for desktop, tablet and mobile, with keyboard support and reduced-motion support

## Built with

- HTML5, CSS3 (custom properties, Grid, Flexbox) and vanilla JavaScript, with no frameworks or build step
- Google Fonts: Newsreader and Manrope
- Design system: [`DESIGN.md`](DESIGN.md) ("Curated Duality")

# Automated Security Testing in CI/CD

## 1. Project Overview

**ya da** is an e-commerce web application used as a testing environment for the Software Test Engineering project **Automated Security Testing in CI/CD** (*CI/CD Sürecinde Otomatik Güvenlik Testleri*).

The main focus of this project is to design, implement, and automate security tests rather than only developing an e-commerce website.

The application provides realistic shopping scenarios where selected security vulnerabilities can be tested in a controlled environment.

Automated tests and security scanning tools will be integrated into GitHub Actions. When developers push changes or open pull requests, the configured tests will run automatically and report their results.

**Course:** Software Test Engineering  
**Application:** ya da — E-Commerce Website  
**Project Type:** Automated Security Testing / CI/CD / DevSecOps  
**Status:** Implementation and local verification; SCA CI verification pending

---

## 2. Project Objectives

The objectives of this project are to:

1. Develop or adapt a functional e-commerce web application.
2. Identify security risks related to common e-commerce operations.
3. Design security test cases with clear inputs and expected results.
4. Implement automated security tests.
5. Integrate security testing tools into a CI/CD pipeline.
6. Automatically execute tests after code changes.
7. Report security findings and failed test cases.
8. Fix selected vulnerabilities and verify the fixes.
9. Evaluate test results, execution time, and detection effectiveness.

---

## 3. E-Commerce Application

### 3.1 Application Description

The **ya da** application is a fashion and lifestyle e-commerce website.

It will allow customers to browse products, manage shopping carts, apply discount coupons, and place simulated orders.

The application will also include user accounts and basic administrative functionality.

Real payment processing is outside the project scope. Checkout operations will be simulated.

### 3.2 Planned Application Features

| Feature | Description |
|---|---|
| User Registration | Create a customer account |
| Login / Logout | Authenticate users |
| Product Catalog | Browse available products |
| Product Details | View descriptions, images, and prices |
| Product Search | Search for products |
| Shopping Cart | Add, remove, and update items |
| Price Calculation | Calculate totals using server-side product data |
| Discount Coupons | Apply and validate discount codes |
| Checkout | Create simulated orders |
| Order History | View the user's previous orders |
| Admin Panel | Manage products and prices |

This table describes the intended scope. Registration and authentication/session components are implemented; remaining features are subject to implementation and verification.

---

## 4. Project Scope

The project consists of three main components.

### 4.1 E-Commerce Application

The application is the **System Under Test (SUT)**.

Its purpose is to provide realistic functionality for security testing.

### 4.2 Automated Security Tests

Security tests will be designed and implemented to verify selected security requirements.

Two main testing approaches will be used:

**Behavioral Security Testing**

Automated tests will send requests to the application and verify its responses.

Examples include:
- Price manipulation
- Unauthorized order access
- Coupon usage restrictions

**Static Security Analysis**

Security scanning tools will analyze source code or dependencies without requiring the complete application to run.

Examples include:
- Unsafe SQL query patterns
- Hardcoded secrets
- Known dependency vulnerabilities

### 4.3 CI/CD Automation

GitHub Actions will execute the configured tests and scanning tools automatically.

GitHub Actions is responsible for test execution and reporting. The test scripts and security scanning tools are responsible for checking the application.

---

## 5. Security Testing Scenarios

The following security test cases define the project plan. SEC-006 has been verified locally; other scenarios below remain planned unless separately documented.

| Test ID | Security Scenario | Test Type | Proposed Tool |
|---|---|---|---|
| SEC-001 | Price Manipulation | Behavioral / API | pytest |
| SEC-002 | SQL Injection | Static Analysis | Semgrep |
| SEC-003 | Broken Access Control | Behavioral / API | pytest |
| SEC-004 | Coupon Abuse | Behavioral / API | pytest |
| SEC-005 | Hardcoded Secrets | Secret Scanning | Gitleaks |
| SEC-006 | Vulnerable Dependencies | Dependency Scanning | pip-audit |
| SEC-007 | Cross-Site Scripting (XSS) | Static Analysis / Security Test | Semgrep / pytest |

The final set of tests will depend on the implemented application features and selected scanning rules.

### SEC-001: Price Manipulation

**Objective:** Verify that customers cannot modify product prices during checkout.

**Preconditions:**
- A test product exists.
- Its server-side price is $100.
- The checkout endpoint is available.

**Test Steps:**

1. Select the product.
2. Prepare a checkout request.
3. Include a manipulated price of $1.
4. Send the request to the application.
5. Check the final price calculated by the server.

**Expected Result:**

The server must use the trusted product price of $100 rather than accepting the manipulated client-side price.

**Failure Condition:**

The application accepts the manipulated price and creates an order with an incorrect total.

**Testing Tool:** pytest

### SEC-002: SQL Injection

**Objective:** Identify unsafe SQL query construction involving untrusted input.

**Test Steps:**

1. Identify database operations that process user input.
2. Configure appropriate Semgrep rules.
3. Scan the application source code.
4. Review reported unsafe query patterns.
5. Replace unsafe queries with parameterized queries where necessary.
6. Run the scan again.

**Expected Result:**

The selected unsafe query patterns are detected in the vulnerable test version and no longer reported after correction.

**Testing Tool:** Semgrep

**Note:** Static analysis cannot guarantee detection of every SQL injection vulnerability.

### SEC-003: Broken Access Control

**Objective:** Verify that users cannot access orders belonging to other users.

**Preconditions:**
- Two test accounts exist: User A and User B.
- User B owns a test order.

**Test Steps:**

1. Log in as User A.
2. Send a request for User B's order.
3. Examine the response.

**Expected Result:**

Access is denied, typically with HTTP 403 or an appropriate non-disclosing response.

**Failure Condition:**

User A receives User B's private order information.

**Testing Tool:** pytest

### SEC-004: Coupon Abuse

**Objective:** Verify that discount coupons follow their defined restrictions.

**Test Steps:**

1. Create a coupon with a limited usage count.
2. Apply the coupon up to the allowed limit.
3. Attempt to use it again.
4. Check the application's response and order total.

**Expected Result:**

The application rejects coupon usage beyond the configured limit.

**Failure Condition:**

The application allows unauthorized additional discounts.

**Testing Tool:** pytest

### SEC-005: Hardcoded Secrets

**Objective:** Detect sensitive credentials accidentally stored in source code.

**Test Steps:**

1. Prepare a controlled test file containing a fake credential matching a configured scanning rule.
2. Run the secret scanner.
3. Review the findings.
4. Remove the test credential.
5. Run the scanner again.

**Expected Result:**

The fake credential is reported in the test version and the finding disappears after removal.

**Testing Tool:** Gitleaks

**Important:** Real passwords, tokens, and credentials must never be introduced for testing.

### SEC-006: Vulnerable Dependencies

**Objective:** Identify known vulnerabilities in third-party Python packages.

**Test Steps:**

1. Prepare the dependency list.
2. Run the dependency scanner.
3. Review the reported vulnerabilities.
4. Update affected packages where compatible fixes exist.
5. Run the scan again.

**Expected Result:**

Known vulnerabilities affecting the selected dependency versions are reported.

**Testing Tool:** pip-audit

### SEC-007: Cross-Site Scripting (XSS)

**Objective:** Check whether untrusted input can be rendered unsafely in application pages.

**Test Steps:**

1. Identify relevant user-input fields.
2. Configure applicable static analysis rules.
3. Add controlled tests for output handling where appropriate.
4. Execute the tests.
5. Correct unsafe output handling.
6. Repeat the tests.

**Expected Result:**

Untrusted input is safely handled and does not execute as unintended browser code.

**Testing Tools:** Semgrep and pytest

---

## 6. Tools and Technologies

| Tool / Technology | Purpose |
|---|---|
| Python (CI: 3.13) | Backend and automated test development |
| FastAPI | Web application framework |
| Uvicorn | ASGI server |
| pwdlib / Argon2 | Password hashing |
| HTTPX | API testing |
| SQLite | Application database |
| HTML / CSS / JavaScript | Frontend development |
| pytest | Automated behavioral and API tests |
| Semgrep | Static application security testing |
| Gitleaks | Secret scanning |
| pip-audit | Python dependency vulnerability scanning |
| GitHub Actions | CI/CD automation |
| Git / GitHub | Version control and repository hosting |

The final technology stack may be adjusted after implementation begins.

---

## 7. How Automated Testing Works

```text
Developer changes application or test code
                    |
                    v
           Push / Pull Request
                    |
                    v
              GitHub Actions
                    |
          +---------+---------+
          |                   |
          v                   v
    Behavioral tests    Security scanners
       (pytest)        (e.g., Semgrep)
          |                   |
          +---------+---------+
                    |
                    v
             Results and logs
          PASS / FAIL / findings
                    |
                    v
          Developer reviews results
              and fixes issues
                    |
                    v
          Next change -> rerun checks
```

The workflow will be configured to run on selected `push` and `pull_request` events.

A failed test or scan can cause the corresponding GitHub Actions job to fail, depending on the configured exit conditions.

A passing workflow means the configured checks passed. It does not guarantee that the entire application is secure.

---

## 8. CI/CD Pipeline Design

The planned CI/CD security pipeline will contain the following stages.

| Stage | Description | Expected Output |
|---|---|---|
| 1. Checkout | Retrieve repository source code | Source code available |
| 2. Environment Setup | Install Python and dependencies | Test environment ready |
| 3. Behavioral Testing | Execute pytest test cases | Test results |
| 4. Static Analysis | Run Semgrep | Code security findings |
| 5. Secret Scanning | Run Gitleaks if included | Secret scanning results |
| 6. Dependency Scanning | Run pip-audit if included | Dependency findings |
| 7. Reporting | Collect logs and results | CI/CD execution report |

### Workflow Triggers

The current workflow is configured for pushes to `main` and `yasemin-development` and pull requests targeting `main`. The new SCA job has not yet been verified on GitHub.

Manual execution may also be enabled using `workflow_dispatch`.

### Planned A/B/C Performance Comparison

- A: pytest
- B: pytest + Semgrep
- C: pytest + Semgrep + pip-audit

Docker packaging and Render demo deployment remain planned. Deployment is intended to run only after required checks pass on main. No performance comparison results are available yet.

### Reporting

Test results will be available through GitHub Actions.

Depending on the final configuration, reports may include:

- Passed and failed tests
- Scanner findings
- Execution logs
- Test execution duration
- Downloadable report artifacts

---

## 9. Experimental Methodology

The project will use controlled experiments to evaluate automated security testing.

### Phase 1: Application Preparation

Prepare the e-commerce application and implement the functions needed for testing.

### Phase 2: Security Test Design

Define test cases with:

- Test ID
- Security objective
- Preconditions
- Input data
- Test steps
- Expected result
- Pass/fail criteria

### Phase 3: Automated Test Implementation

Implement behavioral security tests using pytest.

Configure security scanners and select relevant scanning rules.

### Phase 4: Local Test Execution

Execute tests locally to confirm that they run correctly and produce meaningful results.

### Phase 5: CI/CD Integration

Create a GitHub Actions workflow to execute the same tests automatically.

### Phase 6: Controlled Vulnerability Experiments

Prepare isolated test versions containing selected security weaknesses.

Execute the automated tests and record the findings.

### Phase 7: Vulnerability Correction

Fix the selected vulnerabilities and execute the same tests again.

### Phase 8: Evaluation

Compare the test results before and after the fixes.

All intentionally vulnerable examples will be used only in a controlled testing environment.

---

## 10. Example Experiment: Price Manipulation

The following example demonstrates the planned testing process.

### Scenario

A product has a trusted server-side price of $100.

A modified checkout request attempts to submit a price of $1.

### Expected Test Behavior

| Version | Server Behavior | Expected Test Result |
|---|---|---|
| Vulnerable | Accepts client-provided price of $1 | FAIL |
| Fixed | Calculates trusted price of $100 | PASS |

### Experiment Steps

1. Prepare the vulnerable application version.
2. Run the automated price manipulation test.
3. Confirm that the test detects the incorrect price.
4. Record the failure.
5. Fix the checkout price calculation.
6. Run the same test again.
7. Confirm that the fixed version passes.
8. Compare the results.

These are planned outcomes, not completed experimental results.

---

## 11. Evaluation Metrics

The following metrics will be considered.

| Metric | Description |
|---|---|
| Number of Test Cases | Total planned and implemented tests |
| Test Pass Rate | Percentage of tests that pass |
| Detected Vulnerabilities | Number of confirmed issues detected |
| Vulnerability Types | Categories of security issues |
| Detection Effectiveness | Ability to detect selected known test weaknesses |
| Execution Time | Duration of automated test execution |
| False Positives | Findings that do not represent actual vulnerabilities |
| Before/After Results | Changes after applying security fixes |
| Pipeline Reliability | Consistency of CI/CD test execution |

### Planned Results Table

| Test ID | Vulnerable Version | Fixed Version | Execution Time |
|---|---|---|---|
| SEC-001 | Not tested | Not tested | TBD |
| SEC-002 | Not tested | Not tested | TBD |
| SEC-003 | Not tested | Not tested | TBD |
| SEC-004 | Not tested | Not tested | TBD |
| SEC-005 | Not tested | Not tested | TBD |
| SEC-006 | 6 reported findings; exit 1 | 0 reported findings; exit 0 (2.33.0) | Not measured |
| SEC-007 | Not tested | Not tested | TBD |

Actual measurements will be added after implementation.

---

## 12. Current Project Structure

```text
Ya-Da/
├── .github/workflows/ci.yml
├── app/
│   ├── __init__.py
│   ├── auth.py
│   ├── db.py
│   ├── main.py
│   ├── schemas.py
│   ├── security.py
│   └── sessions.py
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_db.py
│   ├── test_health.py
│   ├── test_security.py
│   └── test_sessions.py
├── docs/
│   ├── authentication-testing.md
│   └── session-management-testing.md
├── experiments/sca/             # SCA branch additions
│   ├── requirements-vulnerable.txt
│   ├── requirements-fixed.txt
│   └── requirements-remediated.txt
├── reports/                     # Generated, ignored by Git
├── assets/
├── css/styles.css
├── js/main.js
├── index.html
├── DESIGN.md
├── requirements.txt
├── requirements-security.txt    # SCA branch addition
└── README.md
```

### Run locally

Install application and test dependencies in an activated virtual environment:

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

API documentation is normally available at http://localhost:8000/docs.
To preview the static storefront independently, open `index.html` or run `python -m http.server 8001` and visit http://localhost:8001.

```bash
python -m pip check
python -m pytest -q
```

---

## 13. Development Roadmap

### Stage 1: Application Development

- [x] Prepare the application repository.
- [ ] Implement or adapt product catalog functionality.
- [ ] Implement shopping cart and checkout.
- [x] Implement user authentication.
- [ ] Implement coupons and order management.

### Stage 2: Security Testing

- [x] Define security test cases.
- [x] Implement automated pytest tests.
- [ ] Configure Semgrep.
- [x] Verify test behavior locally.

### Stage 3: CI/CD Integration

- [x] Create the GitHub Actions workflow.
- [x] Configure automatic execution.
- [ ] Verify successful and failed pipeline runs.
- [ ] Add additional scanners if feasible.

### Stage 4: Experiments and Evaluation

- [ ] Prepare controlled vulnerable test versions.
- [ ] Run automated security tests.
- [ ] Record findings and execution times.
- [ ] Fix selected vulnerabilities.
- [ ] Repeat the tests.
- [ ] Compare results and prepare the final report.

---

## 14. Expected Outcomes

The project is expected to deliver:

1. A functional e-commerce application used as a system under test.
2. A documented collection of security test cases.
3. Automated security test scripts.
4. A GitHub Actions security testing pipeline.
5. Security scanning reports and test execution logs.
6. Controlled experiments involving vulnerable and fixed application versions.
7. An evaluation of automated security testing results.

The project will demonstrate how security testing can be integrated into a software development workflow to provide continuous feedback after code changes.

---

## 15. Project Limitations

- The application is intended for educational and experimental purposes.
- Real payment processing is outside the project scope.
- Security testing will focus on selected vulnerabilities.
- Static analysis cannot detect every type of security issue.
- Automated tests can only verify the behaviors and conditions they cover.
- A successful pipeline does not guarantee complete application security.
- Experimental vulnerabilities will be limited to isolated, controlled test environments.

---

## 16. Project Status

**Current Status: Implementation and local verification**

The static storefront, authentication and session-management components, SQLite database, and automated tests are present. SCA configuration and controlled dependency experiments are complete locally on `sca-integration`. GitHub execution and artifact download remain pending. Other planned features and scanners are not claimed as completed.

Completed features, confirmed test results, and experimental measurements will be documented as implementation progresses.

---

## 17. Academic Information

**Course:** Software Test Engineering

**Project Title:** Integration and Performance Analysis of Automated Security Testing in CI/CD Pipelines: A Mini E-Commerce Application

**Turkish Title:** CI/CD Sürecinde Otomatik Güvenlik Testleri

**Application Name:** ya da

**Project Focus:** Automated Security Testing, CI/CD Integration, and Security Test Evaluation

---

## 18. Software Composition Analysis (SCA)

### Installation and scope

`pip-audit==2.10.1` is pinned in `requirements-security.txt`. The scanned `requirements.txt` includes application and test packages. Security tooling and experimental dependencies are maintained separately.

```bash
python -m pip install -r requirements-security.txt
```

Create the report directory (`New-Item -ItemType Directory -Force -Path reports` in PowerShell or `mkdir -p reports` on Linux), then run:

```bash
python -m pip_audit -r requirements.txt --strict --format json --output reports/pip-audit.json
```

### CI and report access

The separate `sca` job uses Python 3.13 and preserves the existing `tests` job. The scan runs on the configured workflow events. The upload step uses `if: always()` and `if-no-files-found: error` to attempt to preserve available JSON reports without suppressing scan failures.

After a GitHub run, open Actions, select the workflow run, and download `pip-audit-report` from Artifacts. It contains `pip-audit.json`. Actual CI execution and artifact download are pending verification.

### Failure conditions

- Exit code 0: no known vulnerabilities detected in the completed scan.
- Exit code 1 with vulnerability findings: security check failed.
- Dependency resolution, collection or network errors: tool failures, not clean security results. Review logs separately from vulnerability findings. Strict mode prevents silently skipping collection failures. A report may be unavailable if the tool fails before writing it.

The workflow does not use `continue-on-error`, `|| true`, or automatic `--fix`. Dependency changes must be made through reviewable commits.

### SEC-006: Controlled dependency verification

The following local experiments used separate requirement files under `experiments/sca/`, not the application's dependency list. For each file, run the same strict audit command, replacing the input and output paths with the corresponding experiment file and report name.

| Input file | requests version | Reported findings | Exit code | Report file (under reports/) |
|---|---|---:|---:|---|
| requirements-vulnerable.txt | 2.31.0 | 6 | 1 | pip-audit-vulnerable.json |
| requirements-fixed.txt | 2.32.4 | 2 | 1 | pip-audit-fixed.json |
| requirements-remediated.txt | 2.33.0 | 0 | 0 | pip-audit-remediated.json |

CVE-2024-35195 (PYSEC-2026-1873) was detected in 2.31.0 and absent in 2.32.4. The latter still returned two records with the same advisory ID, PYSEC-2026-2275 (CVE-2026-25645), so these are reported findings rather than necessarily distinct vulnerabilities. Version 2.33.0 returned no known vulnerabilities. The vulnerable example correctly failed; the selected remediation was verified; the final scan passed.

### Confirmed local results (December 2026)

| Check | Result |
|---|---|
| pip-audit version | 2.10.1 |
| Strict application dependency scan | 31 dependencies, 0 findings, exit 0 |
| JSON report | Generated and parsed successfully |
| pip check | No broken requirements found |
| pytest | 53 passed, 0 failed, 1 Starlette deprecation warning, 5.98 s |

Local evidence includes the initial scan, strict JSON scan, vulnerable scan, partial remediation and full remediation screenshots. CI evidence and artifact download are pending. Tool-error behavior has not been experimentally tested. A clean audit does not guarantee complete security; findings depend on the advisory data available at scan time.
