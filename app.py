from flask import Flask, render_template
app = Flask(__name__)
app.secret_key = "dev"

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

app.run(debug=True)