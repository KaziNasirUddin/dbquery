# README.md structure (this sells your project on GitHub):
#
# # dbq — MySQL Query Runner
# One-line description + a screenshot/GIF of the table output
#
# ## Features
# - Run SQL queries from the command line
# - Table, JSON, and CSV output formats
# - Export results to a file
# - Query history
# - Read-only by default (write guard)
#
# ## Installation
# git clone ...; cd dbquery
# python -m venv venv && source venv/bin/activate
# pip install -e .
#
# ## Configuration
# cp .env.example .env → fill in your DB credentials
#
# ## Usage
# dbq query "SELECT * FROM users LIMIT 10"
# dbq query "SELECT ..." --format json
# dbq query "SELECT ..." --format csv --out report.csv
# dbq tables
# dbq describe users
#
# ## Architecture
# Brief module overview (config, database, formatters, cli)
#
# ## Tech Stack
# Python 3.11, Click, rich, mysql-connector-python