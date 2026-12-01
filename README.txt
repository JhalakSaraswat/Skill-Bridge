SKILLBRIDGE STEP 1A - SOCIAL PROFILE LINKS

This package is based on the uploaded backend.zip and frontend.zip source.
It adds mandatory LinkedIn and GitHub URLs during public registration for student, company and faculty roles.
It adds company/faculty DB columns with an additive Alembic migration, validates links in backend schemas, and adds company/student profile editing fields.

IMPORTANT: Back up backend/skillbridge.db before copying files. Stop the API first. Do not copy .env, venv, database files, or __pycache__.
Migration parent: 399e33e976ee (existing uploaded Alembic revision).
Existing users are not deleted or blocked from login. Existing profile links may remain null until users complete their profiles.

Files are arranged in backend/ and frontend/ paths to merge into the project root.
