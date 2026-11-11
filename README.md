# ya da — Automated Security Testing in CI/CD

## 1. Project Overview

This project focuses on implementing **Automated Security Testing in a CI/CD Pipeline** using a web-based e-commerce application called **ya da**.

The main objective is not only to develop an e-commerce website, but to design and integrate automated security tests that help identify vulnerabilities during software development.

The application will serve as a controlled testing environment where security issues can be introduced, detected, fixed, and retested.

GitHub Actions will be used to execute security tests automatically whenever changes are pushed to the repository.

**Course:** Software Test Engineering

## 2. Project Objectives

The main objectives are:

- Develop or adapt a functional e-commerce web application.
- Identify possible security vulnerabilities.
- Design and implement automated security test cases.
- Integrate security testing tools into a CI/CD pipeline.
- Automatically execute security tests after code changes.
- Report detected security issues.
- Fix vulnerabilities and verify the effectiveness of the fixes.
- Evaluate and compare testing results.

## 3. E-Commerce Application Features

The planned application will include:

### User Authentication
- User registration.
- Login and logout.
- User account management.

### Product Management
- Display products and prices.
- Search and filter products.
- View product details.
- Manage products through an admin interface.

### Shopping Cart
- Add products to the cart.
- Update quantities.
- Remove products.
- Calculate the total price.

### Checkout and Orders
- Apply discount coupons.
- Enter shipping information.
- Place simulated orders without real payments.
- View order history.

## 4. Security Testing Scenarios

The following security scenarios are planned:

| Test ID | Security Scenario | Testing Approach |
|---|---|---|
| SEC-001 | Price Manipulation | Automated API Test |
| SEC-002 | SQL Injection | Static Analysis and Security Tests |
| SEC-003 | Broken Access Control | Automated API Test |
| SEC-004 | Coupon Abuse | Automated API Test |
| SEC-005 | Hardcoded Secrets | Secret Scanning |
| SEC-006 | Vulnerable Dependencies | Dependency Scanning |

### SEC-001: Price Manipulation

**Objective:** Verify that product prices cannot be manipulated by users.

**Test Scenario:**
1. Select a product priced at $100.
2. Send a modified checkout request containing a price of $1.
3. Verify that the server calculates the correct price using trusted product data.

**Expected Result:** The final price remains $100.

### SEC-002: SQL Injection

**Objective:** Identify unsafe SQL queries that use untrusted input.

**Testing Approach:** Use Semgrep to analyze the source code and appropriate security tests to check vulnerable database operations.

**Expected Result:** Unsafe query patterns are detected, and corrected queries use parameterized statements.

### SEC-003: Broken Access Control

**Objective:** Verify that users cannot access another user's orders.

**Test Scenario:**
1. Create two test user accounts.
2. Log in as User A.
3. Attempt to access an order belonging to User B.

**Expected Result:** Access is denied.

### SEC-004: Coupon Abuse

**Objective:** Verify that discount coupons follow their defined usage rules.

**Test Scenario:**
1. Create a coupon with a limited number of uses.
2. Apply the coupon up to its allowed limit.
3. Attempt to apply it again.

**Expected Result:** The application rejects usage beyond the allowed limit.

### SEC-005: Hardcoded Secrets

**Objective:** Detect credentials or secrets accidentally stored in source code.

**Testing Approach:** Use a secret-scanning tool such as Gitleaks.

**Expected Result:** Test secrets matching the configured detection rules are reported.

### SEC-006: Vulnerable Dependencies

**Objective:** Identify known vulnerabilities in third-party dependencies.

**Testing Approach:** Use pip-audit to scan Python dependencies.

**Expected Result:** Known vulnerabilities are reported when affected dependency versions are present.

## 5. Tools and Technologies

| Technology | Purpose |
|---|---|
| Python | Application and test development |
| Flask | Web application framework |
| SQLite | Database |
| pytest | Automated security test execution |
| Semgrep | Static application security testing |
| Gitleaks | Secret scanning |
| pip-audit | Dependency vulnerability scanning |
| GitHub Actions | CI/CD automation |
| GitHub | Version control and repository management |

## 6. CI/CD Security Testing Workflow

The planned workflow is:

1. A developer modifies the application code.
2. The developer pushes the changes to GitHub.
3. GitHub Actions automatically starts the configured workflow.
4. The workflow installs the required dependencies.
5. Automated security tests and scanning tools are executed.
6. Test results are collected.
7. The workflow reports whether the configured checks passed or failed.
8. Developers review the results and fix identified issues.
9. The tests run again after the corrected code is pushed.

**Important:** GitHub Actions executes the tests and tools configured by the developers. It does not independently identify every security vulnerability.

## 7. Testing Methodology

The project will follow a controlled experimental approach.

### Phase 1: Application Preparation

Develop or adapt the e-commerce application and prepare the testing environment.

### Phase 2: Security Test Development

Define security test cases and implement automated test scripts.

### Phase 3: CI/CD Integration

Configure GitHub Actions to execute the selected security tests automatically.

### Phase 4: Vulnerability Testing

Introduce selected vulnerabilities into isolated test versions of the application and execute the security tests.

### Phase 5: Vulnerability Fixing

Correct the identified security issues and rerun the same tests.

### Phase 6: Results Evaluation

Compare the results before and after fixing the vulnerabilities.

## 8. Evaluation Criteria

The project will evaluate:

- Number of planned and executed security test cases.
- Number and types of detected vulnerabilities.
- Passed and failed test cases.
- Detection effectiveness for the selected scenarios.
- Security test execution time.
- Results before and after vulnerability fixes.
- Reliability of automated execution through GitHub Actions.

A passed security scan does not guarantee that the entire application is secure. Results apply to the vulnerabilities and test conditions covered by the configured tools.

## 9. Expected Results

The expected outcome is an e-commerce application integrated with an automated security testing pipeline.

The project aims to demonstrate how automated testing can identify selected security issues, provide feedback to developers, and verify fixes during software development.

## 10. Development Roadmap

- [ ] Prepare the e-commerce application.
- [ ] Implement the essential application features.
- [ ] Define security test cases.
- [ ] Develop automated security tests using pytest.
- [ ] Configure Semgrep.
- [ ] Integrate tests into GitHub Actions.
- [ ] Add secret and dependency scanning if feasible.
- [ ] Execute controlled vulnerability experiments.
- [ ] Fix detected vulnerabilities and rerun tests.
- [ ] Analyze results and prepare the final report.

## 11. Project Status

**Status: Planning and Development**

The security scenarios, tools, and implementation steps described above are planned components. Experimental results will be added after implementation and validation.

## 12. Academic Context

This project is developed as part of the **Software Test Engineering** course.

**Project Topic:** CI/CD Sürecinde Otomatik Güvenlik Testleri

**Application:** ya da — E-Commerce Web Application
