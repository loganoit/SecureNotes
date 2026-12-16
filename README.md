# SecureNotes

IT375 Final Project

## Track

Track A: Build secure from the start

## Overview

SecureNotes is a simple web applicatoin that allows users to create, view, and delete private notes. These notes are also encrypted. Admins can also view registered user accounts.

## Technologies

- python
- flask
- SQLite
- cryptography (fernet)
- flask-WTF
- bandit

## Installation and setup

Run these commands from a fresh copy of the project:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python database.py
python create_users.py
```

Enter the demonstration passwords listed below when asked for

Generate the encryption key once:

```bash
(umask 077; python -c 'from cryptography.fernet import Fernet; open("instance/notes.key", "xb").write(Fernet.generate_key())')
```

Keep this key to access exisiting encrypted notes

Generate a session secret in the current terminal:

```bash
export SECURENOTES_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

Start the application:

```bash
python -m flask --app app run
```
open http://127.0.0.1:5000 in a browser

## Test accounts

the test accounts are for local demonstration only

Username, password, role

student, StudentTest2026!, User
admin, AdminTest2026!, Administrator

Admin page is /admin


## Security features

- hashed and salted passwords
- role based access control
- fernet encryption for private notes
- parameterized SQL queries
- CSRF protection
- error messages
- user notes access
- server side input validation
- protection of sensitive files using .gitignore

## Security testing 

run the bandit static security scan:

```bash
bandit app.py database.py create_users.py
```

the scan identifies zero security issues. I also tested it manually for authentication, authorization, note isolation, input validation, and error handling. 

## Limitations

this application is for local educational use. It is not intended for production deployment. Future improvments include HTTPS, login rate limiting, and stronger encryption key management. 