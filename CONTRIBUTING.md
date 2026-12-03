Contributing

This is a course project (CEN 5035 / CEN 4010, Florida Atlantic University) and a prototype. It is not set up for outside contributions, but suggestions and bug reports are welcome.

Reporting a problem or suggestion

Open a GitHub issue. Please include:

what you ran (the command and the CSV file),
what you expected, and what happened instead,
the terminal output, with any keys or passwords removed.
If you change the code
Set up the environment as described in the README.
Run the tests before and after your change:
powershell
python -m pytest

All tests should pass. They use a fake AI, so they need no API key or internet. 3. Keep the main rules of the design:

The Rules Engine calculates every number. The AI only explains.
A person (the Store Manager) approves every recommendation. The program never places orders.
Supplier cost stays confidential: hidden from the employee role, never sent to the AI, and never saved.
Add or update a test for any behavior you change.
Keep secrets out of the repository

Never commit .env, API keys, or Supabase keys. Use the Supabase anon key only, never the service-role key. Use fictional data only.
