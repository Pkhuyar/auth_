import os
from flask import Flask, redirect, url_for, render_template
from flask_dance.contrib.google import make_google_blueprint, google

os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "supersekrit")

blueprint = make_google_blueprint(
    client_id="",
    client_secret="",
    scope=[
        "openid",
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/userinfo.profile",
    ],
)
app.register_blueprint(blueprint, url_prefix="/login")


@app.route("/")
def index():
    if not google.authorized:
        return redirect(url_for("google.login"))

    resp = google.get("/oauth2/v1/userinfo")
    assert resp.ok, resp.text

    user_info = resp.json()
    print(blueprint)

    return render_template(
        "home.html",
        email=user_info["email"],
        name=user_info.get("name"),
        picture=user_info.get("picture"),
    )



@app.route("/logout")
def logout():
    # remove OAuth token from session
    token = blueprint.token
    if token:
        del blueprint.token

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)