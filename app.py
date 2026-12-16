from flask import Flask, jsonify

import archinfo

app = Flask(__name__)


@app.route("/")
def index():
    data = archinfo.info()
    rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in data.items())
    return f"<h1>{data['machine']}</h1><table>{rows}</table>"


@app.route("/arch")
def arch():
    return jsonify(archinfo.info())


if __name__ == "__main__":
    app.run()
