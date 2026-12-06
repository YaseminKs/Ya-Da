# ya da — Curated Goods & Apparel

*"Ya da"* means *"or"* in Turkish. **ya da** is a concept e-commerce website that shows products in curated pairs (*this, ya da that*), so shoppers choose between two well-considered options instead of scrolling an endless catalog.

## Features (main page)

- Editorial hero that shows two products side by side
- **Comparative Sets**: an interactive *ya da* switcher that swaps between paired products (Outerwear & Knit / Vessels & Light)
- Add-to-bag counter, wishlist toggle and confirmation messages
- Category tiles, brand story, client voices and lookbook sections
- Newsletter form with email validation
- Responsive layout for desktop, tablet and mobile, with keyboard support and reduced-motion support

## Software Test Engineering Project

**Project title:** Integration and Performance Analysis of Automated
Security Testing in CI/CD Pipelines: A Mini E-Commerce Application

### Purpose

Use Ya Da as a small application for automated security testing.
Integrate tests and security scanners into GitHub Actions, demonstrate
selected vulnerabilities and their fixes, and compare pipeline durations.

### Planned Features

- User registration
- Login and logout
- Product listing
- Shopping cart
- Simulated checkout
- Order history

### Planned Technologies

- Python 3.13, FastAPI, and Uvicorn
- HTML, CSS, and JavaScript
- SQLite with Python's sqlite3 module
- pwdlib with Argon2 for password hashing
- pytest and HTTPX for automated tests
- Semgrep for static security analysis
- pip-audit for dependency vulnerability scanning
- Git and GitHub for collaboration
- GitHub Actions for CI/CD
- Docker for packaging
- Render for automated demo deployment

### Current Status

The static storefront is available. Backend functionality, database,
automated tests, security scanning, and deployment are planned.

### Pipeline Comparison

- A: pytest
- B: pytest + Semgrep
- C: pytest + Semgrep + pip-audit

Deployment will run only after the required checks pass on main.

## Built with

- HTML5, CSS3 (custom properties, Grid, Flexbox) and vanilla JavaScript, with no frameworks or build step
- Google Fonts: Newsreader and Manrope
- Design system: [`DESIGN.md`](DESIGN.md) ("Curated Duality")

## Project structure

```
ya-da/
├── index.html              Main page
├── css/styles.css          All styles (design tokens at the top)
├── js/main.js              Interactions + comparative set data
├── assets/
│   ├── brand/              Logo files (transparent PNG)
│   └── products/           Optimised product photos (WebP)
├── DESIGN.md               Brand identity / design system
├── mainpage.png            Original page mockup
└── publish_to_github.py    Script that uploads the project to GitHub
```

## Run locally

Open `index.html` in a browser, or start a small local server:

```bash
python -m http.server 8000
```

Then visit http://localhost:8000.

## Upload to GitHub

```bash
python publish_to_github.py https://github.com/<user>/<repo>.git -m "Add main page"
```
