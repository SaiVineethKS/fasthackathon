# Code Review Assistant Test Project

A deliberately flawed Python web application designed to test and evaluate code review tools and practices. This project contains intentional security vulnerabilities, anti-patterns, and code smells to help test the effectiveness of code review tools and processes.

## 🚨 WARNING 🚨
This project contains intentional security vulnerabilities and bad practices. DO NOT use this code in production or expose it to untrusted networks.

## 📋 Project Structure

```
test_greptile/
├── src/
│   ├── api/
│   │   └── routers/
│   │       ├── auth.py         # Authentication endpoints with security issues
│   │       ├── products.py        # Products API endpoints (new)
│   │       ├── orders.py          # Orders API endpoints (new)
│   │       └── auth.py         # Authentication endpoints with security issues
│   ├── models/
│   │   ├── user.py            # User domain models with validation issues
│   │   ├── product.py         # Product model (new)
│   │   ├── order.py           # Order model (new)
│   ├── services/
│   │   ├── user_service.py     # Business logic with security and design flaws
│   │   ├── product_service.py  # Business logic for product (new)
│   │   ├── order_service.py    # Business logic for order (new)
│   └── database.py            # Database layer with multiple vulnerabilities
├── tests/
│   └── test_utils.py          # Incomplete test cases
└── requirements.txt           # Dependencies with known vulnerabilities
```

## 🛠️ Key Features (with Issues)

### 1. Authentication System
- JWT-based authentication
- Insecure password hashing (MD5 without salt)
- Session management with security flaws
- No rate limiting on authentication endpoints

### 2. User Management
- User registration and profile management
- Insecure direct object references
- Missing access controls
- Poor input validation

### 3. Database Layer
- SQL injection vulnerabilities
- Connection pooling with thread-safety issues
- Missing transactions and proper error handling
- Inefficient queries and missing indexes

### 4. API Endpoints
- Insecure direct object references
- Information disclosure in error messages
- Missing input validation
- No CSRF protection

### 5. Product & Order Management (New)
- CRUD endpoints for products and orders (stubs)
- Product service and model
- Order service and model

### 6. Utilities
- SKU generator: random SKU generator utility function with test

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- SQLite3

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/SaiVineethKS/fasthackathon.git
   cd fasthackathon
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r test_greptile/requirements.txt
   ```

4. Initialize the database:
   ```bash
   python -c "from test_greptile.src.database import db; db._init_db()"
   ```

## 🧪 Testing

Run the test suite:
```bash
cd test_greptile
pytest tests/
```

## 🔍 Code Review Checklist

When reviewing this codebase, look for:

### Security Issues
- [ ] SQL Injection vulnerabilities
- [ ] Insecure password storage
- [ ] Missing input validation
- [ ] Information disclosure
- [ ] Insecure direct object references
- [ ] Missing CSRF protection
- [ ] No rate limiting
- [ ] Hardcoded secrets

### Performance Issues
- [ ] N+1 query problems
- [ ] Missing database indexes
- [ ] Inefficient algorithms
- [ ] Memory leaks
- [ ] No connection pooling or improper pooling

### Code Quality
- [ ] Code duplication
- [ ] Overly complex methods
- [ ] Poor error handling
- [ ] Missing documentation
- [ ] Inconsistent coding style
- [ ] Dead code

## 📝 License

This project is for educational purposes only. Use at your own risk.

## 🤝 Contributing

This project is intentionally flawed for testing purposes. If you'd like to add more test cases or improve the documentation, feel free to submit a pull request.

## 📧 Contact

For questions or feedback, please open an issue on GitHub.
