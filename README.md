# ya da — E-Commerce Web Application

## 1. Project Overview

**ya da** is a web-based e-commerce application designed to provide users with a simple and convenient online shopping experience.

The website focuses on fashion and lifestyle products, including clothing, accessories, and home-related items.

Users will be able to browse products, view product details, add items to their shopping cart, and place orders through a simulated checkout process.

The application will also serve as a testing environment for our **Automated Security Testing in CI/CD** project, where we will identify, test, and fix security vulnerabilities using automated tools.

## 2. Website Features

The planned website will include the following features:

### 2.1 User Authentication
- User registration.
- User login and logout.
- Basic account management.

### 2.2 Product Catalog
- Display available products with images, descriptions, and prices.
- Organize products into categories.
- Search for specific products.
- View detailed product information.

### 2.3 Shopping Cart
- Add products to the shopping cart.
- Update product quantities.
- Remove products from the cart.
- Calculate the total order price.

### 2.4 Discount Coupons
- Apply discount codes during checkout.
- Validate coupon conditions.
- Calculate the final price after applying discounts.

### 2.5 Checkout and Orders
- Enter shipping information.
- Review the order summary.
- Complete a simulated checkout without processing real payments.
- View previous orders.

### 2.6 Product Administration
- Add new products.
- Update product information and prices.
- Remove products.
- Manage product availability.

## 3. Project Objectives

The main objectives of this application are:

1. Develop a functional e-commerce website with essential shopping features.
2. Provide a controlled environment for testing different security vulnerabilities.
3. Integrate automated security testing tools into a CI/CD pipeline.
4. Detect security issues automatically when code changes are pushed to GitHub.
5. Fix identified vulnerabilities and verify the fixes through repeated testing.
6. Evaluate and compare security testing results before and after applying fixes.

## 4. Security Testing Scope

The application will be used to investigate the following security issues:

- **SQL Injection:** Unsafe database queries.
- **Cross-Site Scripting (XSS):** Improper handling of user input in web pages.
- **Hardcoded Secrets:** Sensitive credentials stored directly in source code.
- **Price Manipulation:** Incorrect trust in client-provided product prices.
- **Coupon Abuse:** Improper validation of discount rules.
- **Broken Access Control:** Unauthorized access to user orders or administrative functions.

Static analysis tools and automated security tests will be used to evaluate these scenarios. Not all vulnerabilities can be detected through static analysis alone.

## 5. Expected Outcome

The expected result is a functional e-commerce application integrated with an automated security testing pipeline using GitHub Actions.

The project will demonstrate how security vulnerabilities can be detected, reported, fixed, and retested automatically during software development.
