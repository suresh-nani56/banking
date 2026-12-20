from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)
db = "bank.db"

def get_db():
    return sqlite3.connect("bank.db")

try:
    con = get_db()
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS accounts (acc_no INT PRIMARY KEY, name VARCHAR(50), balance FLOAT)")
    cur.execute("CREATE TABLE IF NOT EXISTS users (name VARCHAR(50), email VARCHAR(100) PRIMARY KEY, password VARCHAR(100))")
    con.commit()
    con.close()
except Exception as e:
    print("DB Error:", e)

@app.route("/")
def home():
    return render_template("index.html", result="", accounts=[])

@app.route("/registration", methods=["GET", "POST"])
@app.route("/register", methods=["GET", "POST"])
def registration():
    if request.method == "GET":
        return render_template("registration.html", result="")
    name = request.form.get("name", "")
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    cpassword = request.form.get("cpassword") or request.form.get("confirm_password") or ""

    if password != cpassword:
        return render_template("registration.html", result="Error: Password and Confirm Password do not match!")
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE email=?", (email,))
        if cur.fetchone():
            con.close()
            return render_template("registration.html", result="Error: User Already Registered! Please Login")
        cur.execute("INSERT INTO users (name, email, password) VALUES (?,?,?)", (name, email, password))
        con.commit()
        con.close()
        return render_template("registration.html", result=f"Registration Successful! {name} - Now Login")
    except Exception as e:
        return render_template("registration.html", result=f"Error: {e}")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", result="")

    name = request.form.get("name", "")
    password = request.form.get("password", "")

    if name == "admin" and password == "Admin@123":
        return render_template("login.html", result="Login Successful! Welcome Admin", accounts=[])

    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE name=? AND password=?", (name, password))
        user = cur.fetchone()
        con.close()
        if user:
            return render_template("login.html", result=f"Login Successful! Welcome {name}", accounts=[])
        else:
            return render_template("index.html", result="Invalid username or password! Please Register First")
    except Exception as e:
        return render_template("login.html", result=f"Error: {e}")

@app.route("/createacc", methods=["GET", "POST"])
def createacc():
    if request.method == "GET":
        return render_template("createacc.html", result="")
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("INSERT INTO accounts (acc_no, name, balance) VALUES (?,?,?)", (request.form.get("acc_no"), request.form.get("name"), float(request.form.get("balance", 0))))
        con.commit()
        con.close()
        return render_template("createacc.html", result="Account Created Successfully!")
    except Exception as e:
        return render_template("createacc.html", result=f"Error: {e} - Account Number Already Exists!")

@app.route("/deposit", methods=["GET", "POST"])
def deposit():
    if request.method == "GET":
        return render_template("deposit.html", result="")
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT balance FROM accounts WHERE acc_no=?", (request.form.get("acc_no"),))
        row = cur.fetchone()
        if row:
            new_bal = row[0] + float(request.form.get("amount", 0))
            cur.execute("UPDATE accounts SET balance=? WHERE acc_no=?", (new_bal, request.form.get("acc_no")))
            con.commit()
            con.close()
            return render_template("deposit.html", result=f"Amount Deposited Successfully! New Balance: {new_bal}")
        con.close()
        return render_template("deposit.html", result="Error: Account Not Found")
    except Exception as e:
        return render_template("deposit.html", result=f"Error: {e}")

@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if request.method == "GET":
        return render_template("withdraw.html", result="")
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT balance FROM accounts WHERE acc_no=?", (request.form.get("acc_no"),))
        row = cur.fetchone()
        if row:
            if row[0] >= float(request.form.get("amount", 0)):
                new_bal = row[0] - float(request.form.get("amount", 0))
                cur.execute("UPDATE accounts SET balance=? WHERE acc_no=?", (new_bal, request.form.get("acc_no")))
                con.commit()
                con.close()
                return render_template("withdraw.html", result=f"Amount Withdrawn Successfully! New Balance: {new_bal}")
            con.close()
            return render_template("withdraw.html", result="Error: Insufficient Balance!")
        con.close()
        return render_template("withdraw.html", result="Error: Account Not Found!")
    except Exception as e:
        return render_template("withdraw.html", result=f"Error: {e}")

@app.route("/blnsenqry", methods=["GET", "POST"])
@app.route("/balance_enquiry", methods=["GET", "POST"])
@app.route("/balance", methods=["GET", "POST"])
def blnsenqry():
    if request.method == "GET":
        return render_template("blnsenqry.html", result="", account=[])
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT * FROM accounts WHERE acc_no=?", (request.form.get("acc_no"),))
        row = cur.fetchone()
        con.close()
        if row:
            return render_template("blnsenqry.html", result="Account Found!", account=row)
        return render_template("blnsenqry.html", result="Error: Account Not Found!", account=[])
    except Exception as e:
        return render_template("blnsenqry.html", result=f"Error: {e}", account=[])

@app.route("/displayall", methods=["GET", "POST"])
def displayall():
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT * FROM accounts")
        rows = cur.fetchall()
        con.close()
        if rows:
            return render_template("displayall.html", result="All Accounts Displayed!", accounts=rows)
        return render_template("displayall.html", result="No Accounts Found!", accounts=[])
    except Exception as e:
        return render_template("displayall.html", result=f"Error: {e}", accounts=[])

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8000)