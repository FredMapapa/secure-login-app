# Building a Secure Login Application: A Hands-On AppSec Project

## Overview

This project is a small web application built from scratch to understand how authentication works and how application security controls are implemented and tested.

The goal was to move beyond learning security concepts theoretically and build an application that demonstrates how a frontend, backend, and database communicate.

I used Python, HTML, JavaScript, and SQLite to build a basic authentication flow, implement password hashing, manage user sessions, and explore common authentication security considerations.

This is an educational application intended to run locally, not a production-ready authentication system.

## Technologies Used

* **Python:** Backend logic and HTTP request handling
* **HTML:** Login page structure
* **JavaScript:** Form handling and HTTP requests
* **SQLite:** User data storage
* **Burp Suite:** Planned security testing and HTTP traffic inspection

## Application Architecture

The application has three main components:

1. **Frontend:** Collects the username and password through an HTML login form.
2. **Backend:** Receives login requests, verifies credentials, and manages sessions.
3. **Database:** Stores user records, password salts, and password hashes.

### Authentication Flow

```text
USER
  |
  v
HTML Login Form
  |
  v
JavaScript / Fetch
  |
  v
Python Backend
  |
  v
SQLite Database
  |
  v
Verify Credentials
  |
  v
Generate Session ID
  |
  v
Browser Cookie
  |
  v
Validate Session
  |
  v
User Profile
```

## Security Features Implemented

### 1. Password Hashing

Implemented password hashing using Python's `hashlib.scrypt`.

Instead of storing passwords in plaintext, the application:

* Generates a random salt using Python's `secrets` module.
* Hashes the password using scrypt.
* Stores the salt and resulting password hash in SQLite.
* Recalculates the hash during login to verify the submitted password.

The application also uses `hmac.compare_digest()` to compare password hashes.

### 2. SQL Injection Prevention

Database queries use parameterized SQL statements.

Example:

```python
cursor.execute(
    "SELECT salt, password_hash FROM users WHERE username = ?",
    (username,)
)
```

This separates SQL instructions from user-supplied data and helps prevent SQL injection.

### 3. Authentication

The backend verifies both the username and password before allowing a login.

Invalid credentials receive a generic error message:

```text
Invalid username or password!
```

This avoids explicitly revealing whether a particular username exists.

### 4. Session Management

After successful authentication, the backend generates a random session identifier:

```python
session_id = secrets.token_hex(32)
```

The session ID is associated with the authenticated username in a server-side dictionary.

The browser receives the session ID through an HTTP cookie.

### 5. Cookie Security

The session cookie uses the following attributes:

* `HttpOnly`: Prevents JavaScript from directly reading the cookie.
* `SameSite=Strict`: Restricts cross-site cookie sending.
* `Path=/`: Makes the cookie available across application paths.

### 6. Session Validation

Implemented a `/profile` endpoint that:

* Reads the session cookie.
* Extracts the session ID.
* Checks whether the ID exists in the backend's session store.
* Identifies the authenticated user.
* Rejects requests with invalid sessions.

### 7. Logout and Session Invalidation

Implemented a `/logout` endpoint that:

* Reads the session cookie.
* Removes the associated session from the backend.
* Sends a cookie-expiration response.
* Prevents the invalidated session from accessing protected resources.

### 8.  Input Validation

Implemented server-side input validation on the login endpoint.

The application checks:

* Username cannot be empty.
* Username cannot exceed 30 characters.
* Username only accepts letters, numbers, and underscores.
* Password cannot be empty.
* Password cannot exceed 128 characters.

**Testing performed using Burp Suite and curl:**

* Empty username — rejected.
* Whitespace-only username — rejected.
* Username exceeding 30 characters — rejected.
* Username containing special characters — rejected.
* Empty password — rejected.
* Password exceeding 128 characters — rejected.
* Valid username and password — accepted.

These tests demonstrate how backend validation helps prevent unexpected input from being processed.


## Application Endpoints

| Method | Endpoint   | Purpose                                                       |
| ------ | ---------- | ------------------------------------------------------------- |
| POST   | `/login`   | Authenticate a user                                           |
| GET    | `/profile` | Validate a session and retrieve the logged-in user's identity |
| POST   | `/logout`  | Invalidate the active session                                 |

## How to Run the Application

### Prerequisites

* Python 3
* Kali Linux or another Linux environment
* Firefox or another modern browser

The application uses Python standard-library modules and SQLite.

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd appsec-user-app
```

### 2. Initialize the database

```bash
python3 database.py
```

This creates a test user with the following local credentials:

* Username: `frederic`
* Password: `test123`

**Note:** The current database initialization script drops and recreates the users table. Running it again resets the test data.

### 3. Start the frontend

Open a terminal and run:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open:

```text
http://127.0.0.1:8000
```

### 4. Start the backend

Open a second terminal and run:

```bash
python3 app.py
```

The backend listens on port `5000`.

### 5. Test authentication

Use the login page with the test credentials.

You can also test the profile endpoint:

```text
http://127.0.0.1:5000/profile
```

A valid session should return a welcome message. An invalid session should return HTTP `401 Unauthorized`.

## Testing Performed

The following scenarios have been tested manually:

| Test                        | Expected Behavior               | Result |
| --------------------------- | ------------------------------- | ------ |
| Valid username and password | Login succeeds                  | Passed |
| Incorrect password          | Login rejected                  | Passed |
| Unknown username            | Login rejected                  | Passed |
| Successful login            | Session ID generated            | Passed |
| Session cookie              | Cookie received by browser      | Passed |
| Valid session               | Profile accessible              | Passed |
| Invalid session             | Access rejected                 | Passed |
| Logout                      | Server-side session invalidated | Passed |

## Lessons Learned

Through this project, I gained practical experience with:

* Understanding the relationship between frontend and backend components.
* Handling HTTP POST requests and form data.
* Working with SQLite and SQL queries.
* Implementing password hashing and verification.
* Understanding salts and password storage.
* Generating and validating session identifiers.
* Understanding how browsers store and transmit cookies.
* Implementing basic session invalidation.
* Identifying security considerations in authentication workflows.

## Known Limitations and Future Improvements

This application is intentionally simple. Several improvements are needed before it could be considered suitable for real-world deployment.

Current limitations and planned improvements include:

* Sessions are stored in memory and disappear when the backend restarts.
* Add HTTPS and the `Secure` cookie attribute.
* Implement session expiration and rotation.
* Add CSRF protection.
* Add login rate limiting.
* Replace in-memory session storage with persistent server-side storage.
* Implement a proper registration workflow and stronger input validation.
* Add automated tests.
* Use Burp Suite to inspect and manipulate HTTP requests and cookies.
* Test for session hijacking, SQL injection, XSS, and broken access control.
* Implement authorization checks for protected resources.

## Project Purpose

This project is part of my transition toward application security engineering.

My objective is to develop practical experience building, testing, understanding, and securing web applications rather than focusing exclusively on security theory and compliance.

I plan to continue expanding this application as I learn additional application security concepts and testing techniques.
