import os

from api import create_app

# Check DevelopmentConfig.
development_app = create_app("config.DevelopmentConfig")
print("Development DEBUG:", development_app.config["DEBUG"])
print("Development DATABASE_URL:", development_app.config["DATABASE_URL"])

# Check TestConfig.
test_app = create_app("config.TestConfig")
print("Test TESTING:", test_app.config["TESTING"])
print("Test DATABASE_URL:", test_app.config["DATABASE_URL"])

# Check ProductionConfig while DATABASE_URL is available in .env.
production_app = create_app("config.ProductionConfig")
print("Production DEBUG:", production_app.config["DEBUG"])
print("Production DATABASE_URL:", production_app.config["DATABASE_URL"])

# Prove production fails immediately when DATABASE_URL is missing.
saved_database_url = os.environ.pop("DATABASE_URL", None)
try:
    create_app("config.ProductionConfig")
except KeyError as error:
    print("Missing production setting:", error)
finally:
    if saved_database_url is not None:
        os.environ["DATABASE_URL"] = saved_database_url

# Reflection: Development can use a safe local default to make setup easier.
# Production must fail if DATABASE_URL is missing because a live app must not
# start with an unknown or incorrect database connection.

# Matching .gitignore entry: .env
# This keeps the local environment values out of Git.