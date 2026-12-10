
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
from email.utils import parseaddr
import csv
import os
import html
import requests

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-before-live")

# Zoho ZeptoMail API
ZEPTO_API_URL = "https://cpaas.zoho.com/v1.1/email"
ZEPTO_API_KEY = os.environ.get("ZEPTO_API_KEY")

SENDER_EMAIL = "marketing@tglindustries.com"
RECEIVE_EMAIL = "marketing@tglindustries.com"


@app.route("/")
def home():
    return render_template("index.html", page="home", title="Home")


@app.route("/about")
def about():
    return render_template("about.html", page="about", title="About Us")


@app.route("/products")
def products():
    return render_template("products.html", page="products", title="Products")


@app.route("/services")
def services():
    return render_template("services.html", page="services", title="Services")


@app.route("/quality")
def quality():
    return render_template("quality.html", page="quality", title="Quality")


@app.route("/gallery")
def gallery():
    return render_template("gallery.html", page="gallery", title="Gallery")


@app.route("/contact")
def contact():
    return render_template("contact.html", page="contact", title="Contact")


@app.route("/enquiry", methods=["POST"])
def enquiry():

    fields = ["name", "company", "email", "phone", "project", "message"]

    d = {
        k: request.form.get(k, "").strip()
        for k in fields
    }

    if not d["name"] or not d["phone"] or not d["message"]:
        flash("Please fill name, phone and enquiry details.", "error")
        return redirect(url_for("contact"))

    # Save enquiry in CSV
    try:
        new = not os.path.exists("enquiries.csv")

        with open("enquiries.csv", "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["date"] + fields)

            if new:
                w.writeheader()

            w.writerow({
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                **d
            })

    except Exception:
        app.logger.exception("ENQUIRY CSV SAVE FAILED")

    # Send enquiry email using ZeptoMail API
    try:

        if not ZEPTO_API_KEY:
            raise ValueError("ZEPTO_API_KEY is missing in Render Environment")

        safe = {
            k: html.escape(v).replace("\n", "<br>")
            for k, v in d.items()
        }

        payload = {
            "from": {
                "address": SENDER_EMAIL,
                "name": "TGL Industries"
            },
            "to": [
                {
                    "email_address": {
                        "address": RECEIVE_EMAIL,
                        "name": "TGL Industries"
                    }
                }
            ],
            "subject": "New TGL Industries Website Enquiry",
            "htmlbody": f"""
                <html>
                <body>
                    <h2>New Website Enquiry - TGL Industries</h2>
                    <p><b>Customer Name:</b> {safe['name']}</p>
                    <p><b>Company:</b> {safe['company']}</p>
                    <p><b>Email:</b> {safe['email']}</p>
                    <p><b>Phone:</b> {safe['phone']}</p>
                    <p><b>Project:</b> {safe['project']}</p>
                    <p><b>Enquiry Details:</b><br>{safe['message']}</p>
                    <hr>
                    <p>Received from www.tglindustries.com</p>
                </body>
                </html>
            """
        }

        headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "authorization": "Zoho-enczapikey " + ZEPTO_API_KEY
        }

        response = requests.post(
            ZEPTO_API_URL,
            json=payload,
            headers=headers,
            timeout=30
        )

        if response.ok:
            app.logger.info(
                "ZEPTO API SUCCESS: %s",
                response.text
            )

            flash(
                "Thank you! Your enquiry has been sent successfully.",
                "success"
            )

        else:
            app.logger.error(
                "ZEPTO API ERROR: Status %s, Response: %s",
                response.status_code,
                response.text
            )

            flash(
                "Enquiry received but email delivery failed. Please contact us.",
                "error"
            )

    except Exception:
        app.logger.exception("ENQUIRY EMAIL FAILED")

        flash(
            "Enquiry received but email delivery failed. Please contact us.",
            "error"
        )

    return redirect(url_for("contact"))


if __name__ == "__main__":
    app.run(debug=False)
