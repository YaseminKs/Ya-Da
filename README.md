# Ya-Da — Curated Goods & Apparel

**Integration and Performance Analysis of Automated Security Testing in CI/CD Pipelines Using the Ya-Da Mini E-Commerce Application**

*Ya da* means *or* in Turkish. Ya-Da is a mini e-commerce application built around curated product pairs: this, *ya da* that. Its storefront presents fashion and lifestyle products so users can compare and choose between selected items.

The application is also the **System Under Test (SUT)** for a Software Test Engineering course project at Marmara University. The main focus is automated testing and the integration and evaluation of security checks in a continuous integration pipeline.

**Authors:** Yasemin Koçbıyık and Dalya J. M. Lubbad  
**Course:** Software Test Engineering  
**Application:** Ya-Da Mini E-Commerce  
**Status:** Application development, automated CI checks, controlled security experiments and performance evaluation completed within the defined project scope.

## 1. Project Overview

The project investigates how automated security testing can be added to an existing functional testing workflow and how the additional checks affect security findings and CI execution time.

- **RQ1:** How does adding SAST, SCA and DAST to a CI pipeline affect security issue detection compared with pytest alone?
- **RQ2:** How does integrating automated security testing affect overall CI pipeline execution time?

The evaluation uses four incremental pipeline configurations and five measured runs per configuration (20 measured runs in total). Security experiments are conducted separately from the performance measurements.

The project integrates automated checks into CI. Automated production deployment is not implemented as part of this study.

## 2. Application Features

| Feature | Implementation |
|---|---|
| Storefront | Responsive interface, curated product pairs, category browsing and product presentation |
| Product catalog | Product listing, search, filtering and sorting; product data is available through the backend API |
| User accounts | Registration and login |
| Authentication | Password verification and bearer-token-based sessions |
| Session management | Authenticated identity lookup, session expiration and logout |
| Shopping cart | Authenticated cart operations with user-level data isolation |
| Database | SQLite storage for users, sessions, products and cart data |

The storefront is developed with HTML, CSS and vanilla JavaScript. The Python backend uses FastAPI and SQLite. The catalog includes seeded product data for controlled testing.

Real payments, full order management, discount-coupon workflows and administrative features were not evaluated in this project. They are not presented as completed security-testing scenarios.

## 3. Technologies and Tools

| Technology | Purpose |
|---|---|
| HTML5, CSS3, JavaScript | Frontend |
| Python 3.13 (CI), FastAPI, Uvicorn | Backend and API |
| SQLite | Application and test databases |
| pwdlib / Argon2id | Password hashing and verification |
| FastAPI TestClient / pytest | Automated functional, API and security-related behavioral tests |
| Semgrep | Static Application Security Testing (SAST) |
| pip-audit | Software Composition Analysis (SCA) |
| OWASP ZAP | Dynamic Application Security Testing (DAST) |
| Docker | Isolated running application environment for DAST |
| Git / GitHub | Version control and collaboration |
| GitHub Actions | Automatic CI execution, logs and report artifacts |

Product styling and the storefront design concept are documented in [DESIGN.md](DESIGN.md).

## 4. Project Structure

Selected files and directories relevant to the application and testing workflow:

```text
Ya-Da/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── performance.yaml
├── app/                         # FastAPI application and backend logic
│   ├── main.py
│   ├── auth.py
│   ├── db.py
│   ├── schemas.py
│   ├── security.py
│   ├── sessions.py
│   ├── products.py
│   └── seed_products.py
├── tests/                       # Automated pytest test suite
│   ├── conftest.py
│   └── test_auth.py
├── .zap/                        # API scan specifications, hooks and rules
├── experiments/                 # Controlled experiments
├── reports/                     # Generated test and security reports
├── docs/
├── assets/
├── css/
├── js/
├── index.html
├── login.html
├── products.html
├── .semgrep.yml
├── Dockerfile
├── requirements.txt
├── requirements-security.txt
├── DESIGN.md
└── README.md
```

The tree highlights selected files rather than listing every file in the repository.

- `app/` contains the application being tested.
- `tests/` contains automated test cases and shared test fixtures.
- `.github/workflows/ci.yml` defines automated functional and security checks.
- `.github/workflows/performance.yaml` supports performance evaluation of pipeline configurations.
- `requirements.txt` contains the application and test dependencies targeted by SCA.
- `requirements-security.txt` contains the additional dependency-audit tooling.
- `.semgrep.yml` defines the custom source-code scanning rule.
- `.zap/` contains the configuration for the product and authenticated cart API scans.
- `Dockerfile` defines the application image used in the isolated DAST environment.

## 5. Run the Application and Tests Locally

Use Python 3.13 to match the CI environment. From the repository root, create and activate a virtual environment.

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies and start the application:

```bash
python -m pip install -r requirements.txt
python -m pip check
python -m uvicorn app.main:app --reload --port 8000
```

Open the local application at `http://127.0.0.1:8000/`. FastAPI's interactive API documentation is normally available at `http://127.0.0.1:8000/docs`.

To populate the product database, run the project's seed module from a second terminal with the virtual environment active:

```bash
python -m app.seed_products
```

Run the automated tests from the repository root:

```bash
python -m pytest -q
```

To generate a local JUnit XML report, create the `reports/` directory first, then run:

```bash
python -m pytest -q --junitxml=reports/pytest.xml
```

## 6. Security Implementation and Automated Testing

Security implementation refers to the controls built into the application. Security testing verifies selected controls or detects weaknesses using automated tests and scanning tools.

| Implemented security control | Example verification |
|---|---|
| Argon2id password hashing | Stored password differs from plaintext and can be verified correctly |
| Input validation | Invalid emails and passwords outside the permitted length are rejected |
| Authentication | Incorrect login credentials are rejected |
| Session management | Invalid, expired and revoked sessions are rejected |
| Data isolation | Users can only access or modify their own cart data |
| Parameterized SQL queries | Selected SQL injection inputs are rejected and insecure source patterns are checked |
| Sensitive-data handling | Passwords and hashes are not exposed in the tested API responses |

### 6.1 pytest: Functional and API Testing

The test suite uses pytest and FastAPI's `TestClient` to send API requests directly to the application without opening a browser or starting a separate HTTP server for those tests. Shared fixtures use an isolated temporary SQLite database, keeping test data separate from the main database.

The tests apply several software testing concepts:

- Arrange–Act–Assert (AAA)
- Positive and negative testing
- Equivalence partitioning
- Boundary value analysis
- HTTP status code and response assertions
- Authentication, session, and security-related behavioral testing

For example, an incorrect-password login test first registers a valid user, then attempts login with the wrong password and verifies HTTP `401 Unauthorized` and the expected generic login error.

The final suite contains **123 tests**:

| Test category | Number of tests |
|---|---:|
| Shopping cart | 39 |
| Product API | 23 |
| Registration and login | 22 |
| Sessions | 22 |
| Other tests | 17 |
| **Total** | **123** |

The documented local run completed with 123 passed tests in 15.46 s. The documented GitHub Actions run completed with 123 passed tests in 15.35 s; the full `tests` job took 31 s. These are individual execution examples, not the medians from the separate performance experiment.

Passing tests confirm the expected behavior of covered test cases; they do not guarantee that the application is free of security vulnerabilities.

### 6.2 SAST: Semgrep

Semgrep scans source code without running the application. The project's custom rule detects selected insecure SQL queries constructed with formatted strings.

The CI `sast` job installs Semgrep, scans `app/` using `.semgrep.yml`, and saves the results to `reports/semgrep.json`. The configured `--error` and `--strict` options allow findings or scan failures to fail the check.

To run the equivalent source-code scan locally, ensure the `reports/` directory exists:

```bash
python -m pip install semgrep==1.190.0
semgrep scan --config .semgrep.yml --error --strict --metrics=off --disable-version-check --json-output=reports/semgrep.json app/
```

In a controlled experiment, two insecure SQL examples were introduced in a separate test branch. Semgrep reported two blocking findings even though the pytest suite passed. After replacing the insecure query construction with parameterized queries, the same scan returned zero findings.

### 6.3 SCA: pip-audit

Software Composition Analysis checks known vulnerabilities in third-party dependencies. The project's SCA target is `requirements.txt`, while the audit tool is installed from `requirements-security.txt`.

The documented version of pip-audit is 2.10.1.

Install the audit tool and ensure that the `reports/` directory exists:

```bash
python -m pip install -r requirements-security.txt
python -m pip_audit -r requirements.txt --strict --format json --output reports/pip-audit.json
```

The application dependency audit reported **31 packages and zero findings** at the time of the scan.

A separate controlled experiment used different versions of the `requests` package. This deliberately vulnerable dependency was not part of the application's normal dependency list.

| requests version | Reported records | Distinct advisory IDs | Result |
|---|---:|---:|---|
| 2.31.0 | 6 | 3 | Failed |
| 2.32.4 | 2 | 1 | Failed — partial remediation |
| 2.33.0 | 0 | 0 | Passed |

The reported record count and the number of distinct advisory IDs are different because the scan may contain repeated records. Updating to an intermediate version did not resolve every issue, so the dependency was updated and scanned again.

A controlled pull request (`#6`) also demonstrated that the SCA job could fail while the pytest job passed. The vulnerable example was not merged into the main application.

A successful pip-audit result means no known vulnerabilities were found in the audited dependencies using the available advisory data. It does not guarantee complete security. Manual validation of every SCA record was not performed.

### 6.4 DAST: OWASP ZAP

Dynamic Application Security Testing examines the HTTP behavior of a running application. In CI, Docker is used to build and start an isolated application instance and ZAP scans selected API endpoints.

The configured DAST process:

1. Build the application image (`ya-da:test`).
2. Start the container on an isolated internal Docker network.
3. Wait for the application's health endpoint to respond.
4. Seed test product data.
5. Run the product API scan using the OpenAPI definition and hook.
6. Create a temporary authenticated session and run the cart API scan.
7. Save HTML and JSON reports, then clean up the test environment.

The product scan does not require authentication. The cart scan uses a temporary bearer token that is masked in the CI logs.

ZAP reported a missing `X-Content-Type-Options` response header during the initial scan. The finding was confirmed through HTTP response inspection, the header was added, and the warning was no longer reported in the repeated scan. An additional content-type alert for the homepage was treated as scope-related because the homepage intentionally returns HTML rather than an API response.

## 7. GitHub Actions: Automated CI Workflow

The workflow in `.github/workflows/ci.yml` uses GitHub-hosted Ubuntu runners. Its steps check out the repository, prepare the required environment, run checks and upload reports.

### 7.1 Workflow Triggers

| Trigger | Configuration |
|---|---|
| `push` | `yasemin-development`, `dalya-development`, `main` |
| `pull_request` | Pull requests targeting `main` |
| `workflow_call` | Reusable workflow invoked with a pipeline configuration for performance evaluation |

A normal push or pull request on the configured branches runs all four checks. The reusable workflow allows configurations A–D to be selected. Independent jobs can run in parallel.

### 7.2 Jobs and Reports

| Job | Main check | Report artifact |
|---|---|---|
| `tests` | pytest functional/API tests | `pytest-report` — `reports/pytest.xml` |
| `sast` | Semgrep source-code scan | `semgrep-report` — `reports/semgrep.json` |
| `sca` | pip-audit dependency scan | `pip-audit-report` — `reports/pip-audit.json` |
| `dast` | OWASP ZAP product and authenticated cart scans | `zap-report` — HTML and JSON reports in `reports/dast/` |

The relevant upload steps use `if: always()` to attempt to retain generated reports even when a check fails. If a report was not created, the upload can fail as configured.

To inspect results, open the repository's **Actions** tab, choose a workflow run, select a job to view its logs, and use the run summary to access available artifacts.

### 7.3 Demonstrating Automatic Checks

The project demonstrations show that the checks execute automatically following a configured GitHub event.

- **Successful execution:** 123 pytest tests pass and the report is uploaded.
- **Functional failure and recovery:** a controlled change to the registration response status code (201 to 200) caused the relevant tests to fail. Restoring the expected status code made the checks pass again.
- **SCA failure:** the controlled vulnerable-dependency pull request failed the dependency scan while pytest passed.
- **SAST failure:** the controlled insecure-SQL pull request failed the Semgrep scan while pytest passed.

Experimental weaknesses are kept separate from the main application branch. A failed check provides feedback for correction; it does not by itself prove that a repository enforces merge blocking or production deployment gates.

## 8. Experimental Design and Results

The evaluation separates controlled security detection experiments from execution-time measurements.

### 8.1 Security Detection Results

| Approach | Initial finding | After correction |
|---|---|---|
| SAST | 2 blocking insecure SQL findings in controlled code | 0 findings from the same rule |
| SCA | 6 reported records (3 distinct advisory IDs) in a controlled dependency experiment | 0 findings after remediation |
| DAST | 1 missing security header in the running application | The header warning was resolved |

These results show that the three security testing techniques provide complementary information beyond the functional pytest suite. Selected alerts were manually examined; the study does not establish an overall detection rate or fully measured false-positive rate.

### 8.2 CI Configuration Comparison

| Configuration | Included tools |
|---|---|
| A — Baseline | pytest |
| B | pytest + SAST (Semgrep) |
| C | pytest + SAST + SCA (pip-audit) |
| D | pytest + SAST + SCA + DAST (OWASP ZAP) |

All performance runs used the same application commit (`345ea4c`). One pilot run per configuration was excluded before five measured runs per configuration, for a total of 20 measured runs. Configuration order was varied between rounds.

The measurements use total workflow execution time, not the sum of individual job durations, because independent CI jobs can run in parallel.

| Round | Execution order | A (s) | B (s) | C (s) | D (s) |
|---|---|---:|---:|---:|---:|
| 1 | A B C D | 46 | 45 | 47 | 121 |
| 2 | B C D A | 42 | 41 | 45 | 125 |
| 3 | C D A B* | 44 | 54 | 46 | 103 |
| 4 | D A B C* | 45 | 41 | 47 | 130 |
| 5 | A C B D | 46 | 45 | 51 | 120 |

\* The execution order for rounds 3 and 4 was reconstructed from run IDs.

### 8.3 Performance Results

| Configuration | Minimum (s) | Maximum (s) | Median (s) | Overhead vs. A |
|---|---:|---:|---:|---:|
| A | 42 | 46 | 45 | 0% |
| B | 41 | 54 | 45 | 0% |
| C | 45 | 51 | 47 | 4.4% |
| D | 103 | 130 | 121 | 168.9% |

Performance overhead is calculated as:

```text
Overhead (%) = (Median configuration time - Median baseline time)
               / Median baseline time × 100
```

The median increased from 45 seconds for the baseline to 121 seconds with all security tools enabled. The largest additional measured duration occurred when DAST was included, which involves Docker setup, application startup, test-data preparation and active scanning.

The identical median times for A and B do not mean SAST requires no execution time. This result reflects the measured overall workflow duration and the effects of parallel CI jobs and runner variation.

## 9. Conclusions and Limitations

The experiments demonstrate that automated security testing can identify selected issues that the existing functional tests do not catch. The findings support the benefits of combining functional tests with SAST, SCA and DAST, while showing a measurable trade-off in pipeline execution time.

The results should be interpreted within the following limitations:

- One small educational e-commerce application was studied.
- Only one custom Semgrep rule and selected DAST API endpoints were evaluated.
- SCA findings depend on known vulnerabilities available in advisory databases at scan time.
- Selected findings were manually reviewed; a complete validation of every reported advisory was not conducted.
- Five measurements per configuration provide an initial comparison, but runner and network conditions can vary.
- No comprehensive benchmark of known vulnerabilities was used to calculate overall detection accuracy.
- A passing CI run does not guarantee complete application security.
- Automated production deployment was outside the scope of the completed experiment.

Possible future work includes expanding the SAST rules and DAST scan scope, testing larger applications, increasing the number of performance repetitions, and integrating automated deployment after required checks pass.

## 10. Academic Information

**Project:** Integration and Performance Analysis of Automated Security Testing in CI/CD Pipelines Using the Ya-Da Mini E-Commerce Application

**Turkish topic:** CI/CD Sürecinde Otomatik Güvenlik Testleri

**Course:** Software Test Engineering — Marmara University

**Team:** Yasemin Koçbıyık and Dalya J. M. Lubbad

This repository documents the application, automated testing workflow and experimental evaluation developed for the course project.
