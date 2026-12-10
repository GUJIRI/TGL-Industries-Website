from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import csv, os
app=Flask(__name__)
app.secret_key=os.environ.get("SECRET_KEY","change-this-before-live")
@app.route("/")
def home(): return render_template("index.html",page="home",title="Home")
@app.route("/about")
def about(): return render_template("about.html",page="about",title="About Us")
@app.route("/products")
def products(): return render_template("products.html",page="products",title="Products")
@app.route("/services")
def services(): return render_template("services.html",page="services",title="Services")
@app.route("/quality")
def quality(): return render_template("quality.html",page="quality",title="Quality")
@app.route("/gallery")
def gallery(): return render_template("gallery.html",page="gallery",title="Gallery")
@app.route("/contact")
def contact(): return render_template("contact.html",page="contact",title="Contact")
@app.route("/enquiry",methods=["POST"])
def enquiry():
    fields=["name","company","email","phone","project","message"]
    d={k:request.form.get(k,"").strip() for k in fields}
    if not d["name"] or not d["phone"] or not d["message"]:
        flash("Please fill name, phone and enquiry details.","error"); return redirect(url_for("contact"))
    new=not os.path.exists("enquiries.csv")
    with open("enquiries.csv","a",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["date"]+fields)
        if new:w.writeheader()
        w.writerow({"date":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),**d})
    flash("Thanks! Your enquiry has been received.","success"); return redirect(url_for("contact"))
if __name__=="__main__": app.run(debug=True)
