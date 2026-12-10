
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
from email.message import EmailMessage
import csv
import os
import smtplib

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-before-live")

SMTP_SERVER = "smtp.zoho.in"
SMTP_PORT = 587
SMTP_EMAIL = os.environ.get("SMTP_EMAIL")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD")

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
    new = not os.path.exists("enquiries.csv")

    with open("enquiries.csv", "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["date"] + fields)

        if new:
            w.writeheader()

        w.writerow({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            **d
        })

    # Send enquiry email
    try:

        if not SMTP_EMAIL or not SMTP_PASSWORD:
            raise ValueError("SMTP settings are missing in Render")

        msg = EmailMessage()

        msg["Subject"] = "New TGL Industries Website Enquiry"
        msg["From"] = SMTP_EMAIL
        msg["To"] = RECEIVE_EMAIL

        if d["email"]:
            msg["Reply-To"] = d["email"]

        msg.set_content(f"""
NEW WEBSITE ENQUIRY - TGL INDUSTRIES

Customer Name: {d['name']}
Company: {d['company']}
Email: {d['email']}
Phone: {d['phone']}
Project: {d['project']}

Enquiry Details:
{d['message']}
""")

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.send_message(msg)

        app.logger.info("ENQUIRY EMAIL SENT SUCCESSFULLY")

        flash(
            "Thank you! Your enquiry has been sent successfully.",
            "success"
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
