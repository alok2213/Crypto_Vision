from flask import Flask, render_template, request, session, redirect, url_for
import pymysql as sql
import requests
import random
import smtplib

app = Flask(__name__)
app.secret_key = "crypto123"


def send_otp(receiver_email):

    sender_email = "cryptovision85@gmail.com"

    app_password = "pktu upau vdqa zlns"

    otp = random.randint(100000, 999999)

    message = f"""

Subject: CryptoVision OTP Verification

Your CryptoVision OTP is: {otp}

Do not share this OTP with anyone.

"""
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender_email, app_password)
    server.sendmail(sender_email, receiver_email, message)
    server.quit()
    return otp


@app.route("/")
def home():
    if "username" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        #  yha agr otp verify hoga to chlega
        if request.form.get("otp"):
            user_otp = request.form.get("otp")
            if int(user_otp) == session.get("otp"):
                name = session.get("name")
                email = session.get("email")
                password = session.get("password")
                conn = sql.connect(
                    user="root", password="", port=3306, database="crypto"
                )
                cur = conn.cursor()
                query = (
                    f"""insert into crypto values('{name}','{email}','{password}')"""
                )
                cur.execute(query)
                conn.commit()
                conn.close()
                return redirect(url_for("login"))
            else:
                return render_template(
                    "register.html", otp_box=True, error="Invalid OTP"
                )

        # agr upr wala otp nhi mila to ye chlega
        else:
            name = request.form.get("name")
            email = request.form.get("email")
            password = request.form.get("password")
            try:
                conn = sql.connect(
                    user="root", password="", port=3306, database="crypto"
                )
                cur = conn.cursor()
            except Exception as e:
                print(e)
            else:
                check_query = f"""select * from crypto where email = '{email}' """
                data = cur.execute(check_query)
                if data:
                    return render_template(
                        "register.html", error="Email already registered"
                    )
                else:
                    otp = send_otp(email)
                    session["otp"] = otp
                    session["name"] = name
                    session["email"] = email
                    session["password"] = password
                    return render_template("register.html", otp_box=True)
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        try:
            conn = sql.connect(user="root", password="", port=3306, database="crypto")
            cur = conn.cursor()
            query = f"""
            select * from crypto where email = '{email}' and password = '{password}'"""
            data = cur.execute(query)
        except Exception as e:
            print(e)
        else:
            if data:
                session["username"] = email.split("@")[0]
                return redirect(url_for("dashboard"))
            else:
                return render_template("login.html", error="Invalid Email or Password")

    return render_template("login.html")


@app.route("/auth")
def auth_check():
    if "username" in session:
        return redirect(url_for("dashboard"))
    else:
        return render_template("auth.html")


@app.route("/logout")
def logout():
    session.popitem()
    return redirect(url_for("home"))


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    username = session["username"]
    coin = "ETH"
    if request.method == "POST":
        coin = request.form.get("coin")
    coin = coin.upper()
    url = f"https://api.binance.com/api/v3/ticker/24hr?symbol={coin}USDT"
    try:
        resp = requests.get(url)
        data = resp.json()
    except:
        data = {}
    if "symbol" not in data:
        coin_name = "No such coin found"
        coin_price = "N/A"
        coin_change = "N/A"
    else:
        coin_name = data["symbol"]
        coin_price = round(float(data["lastPrice"]), 4)
        coin_change = round(float(data["priceChangePercent"]), 2)

    btc_url = "https://api.binance.com/api/v3/ticker/24hr?symbol=BTCUSDT"
    try:

        btc_resp = requests.get(btc_url)
        btc_data = btc_resp.json()
    except:
        btc_data = {}
    btc_name = btc_data["symbol"]
    btc_price = round(float(btc_data["lastPrice"]), 4)
    btc_change = round(float(btc_data["priceChangePercent"]), 2)

    fear_url = "https://api.alternative.me/fng/"
    try:

        fear_resp = requests.get(fear_url)
        fear_data = fear_resp.json()
    except:
        fear_data = {}
    fear_name = fear_data["name"]
    fear_value = fear_data["data"][0]["value"]
    fear_sentiment = fear_data["data"][0]["value_classification"]

    news_url = "https://newsapi.org/v2/everything?q=crypto&language=en&apiKey=e4d5a9a39f4c43b6b2999f389466ccfa"
    try:
        news_resp = requests.get(news_url)
        news_data = news_resp.json()
    except:
        news_data = {}
    articles = articles = random.sample(news_data["articles"], 4)
    return render_template(
        "dashboard.html",
        coin_name=coin_name,
        coin_price=coin_price,
        coin_change=coin_change,
        btc_name=btc_name,
        btc_price=btc_price,
        btc_change=btc_change,
        fear_name=fear_name,
        fear_value=fear_value,
        fear_sentiment=fear_sentiment,
        articles=articles,
        username=username,
    )


app.run(debug=True, port=5000)
