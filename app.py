import io
import os

import pandas as pd
from flask import Flask, redirect, render_template, request, send_file, session, url_for

from utils.lead_generator import generate_leads


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-me-for-prod")
app.config["SESSION_PERMANENT"] = False


@app.route("/", methods=["GET", "POST"])
def index():
    """Render the search form and display any generated leads."""
    error = ""
    leads = session.get("last_leads", [])
    keyword = session.get("last_keyword", "")

    if request.method == "POST":
        keyword = request.form.get("keyword", "").strip()
        if not keyword:
            error = "Please enter a product keyword before searching."
            leads = []
        else:
            try:
                leads = generate_leads(keyword)
                # Store the latest results so the /download route can reuse them.
                session["last_leads"] = leads
                session["last_keyword"] = keyword
            except Exception:
                app.logger.exception("Lead generation failed")
                error = "Unable to generate leads right now. Please try again in a moment."
                leads = []

    return render_template("index.html", keyword=keyword, leads=leads, error=error)


@app.route("/download")
def download():
    """Provide the latest leads as a CSV download."""
    leads = session.get("last_leads", [])
    keyword = session.get("last_keyword", "leads").replace(" ", "_")

    # Redirect back if the user tries to download without any generated leads.
    if not leads:
        return redirect(url_for("index"))

    df = pd.DataFrame(leads)
    csv_buffer = io.BytesIO(df.to_csv(index=False).encode("utf-8"))
    csv_buffer.seek(0)
    filename = f"{keyword}_leads.csv"

    return send_file(
        csv_buffer,
        mimetype="text/csv",
        as_attachment=True,
        download_name=filename,
    )


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
