from flask import Flask, render_template

app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    return render_template("board.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    return render_template("login.html")

@app.route("/login/otp", methods=["GET", "POST"])
def verify_otp():
    return render_template("verify_otp.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    return render_template("signup.html")



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)