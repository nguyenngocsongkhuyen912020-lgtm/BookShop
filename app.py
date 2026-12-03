"""Khởi tạo Flask và đăng ký các module. Chỉ nhóm trưởng sửa file này."""
from flask import Flask, render_template

from config import Config
from modules.books import books_bp
from modules.authors import authors_bp
from modules.categories import categories_bp
from modules.suppliers import suppliers_bp
from modules.publishers import publishers_bp
from modules.warehouses import warehouses_bp
from modules.imports import imports_bp
from modules.exports import exports_bp

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

for bp in (books_bp, authors_bp, categories_bp, suppliers_bp,
           publishers_bp, warehouses_bp, imports_bp, exports_bp):
    app.register_blueprint(bp)


@app.route("/")
def dashboard():
    return render_template("dashboard.html")


if __name__ == "__main__":
    app.run(debug=True)