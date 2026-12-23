from api import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)

# Assignment 1 observation:
# With --debug, saving a code change causes Flask to reload automatically.
# Without --debug, saving a code change does not restart the server; restart it manually.