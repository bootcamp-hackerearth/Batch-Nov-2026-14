from api import create_app

development_app = create_app("config.DevelopmentConfig")
test_app = create_app("config.TestConfig")

development_app.config["DEMO_SETTING"] = "development"
test_app.config["DEMO_SETTING"] = "testing"

print("Development app setting:", development_app.config["DEMO_SETTING"])
print("Test app setting:", test_app.config["DEMO_SETTING"])
print("Are these different app objects?", development_app is not test_app)

# Reflection: This independence is useful when pytest needs a fresh app with TestConfig instead of reusing the development application's settings.