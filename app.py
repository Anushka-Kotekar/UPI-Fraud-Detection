from flask import Flask
from flask import request
from flask import session
from flask import url_for
from flask import redirect
from flask import flash
from flask import render_template
from markupsafe import escape
from sklearn.model_selection import train_test_split
import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier

model = None

app = Flask(__name__)
app.secret_key = 'e^c$D}+HLEP6!ZU2pt;#R-'


@app.route("/")
def get_index():
    return render_template('index.html')


@app.get("/logout")
def get_logout():
    session.pop('logged_in', None)
    session.pop('email', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('get_index'))


@app.get("/login")
def get_login():
    return render_template('login.html')


@app.post("/login")
def post_login():
    email = request.form['email']
    password = request.form['pwd']
    if email == 'admin@admin.com' and password == 'admin!23':
        session['logged_in'] = True
        session['user'] = email
        flash("Login successful", "success")
        return redirect(url_for('get_index'))
    else:
        flash("Invalid credentials!", "danger")
        return render_template('login.html')



@app.get("/verify")
def get_verify():
    if 'logged_in' in session:
        return render_template('verify.html')
    else:
        flash("You are not logged in!", "danger")
        return redirect(url_for('get_login'))


@app.post("/verify")
def post_verify():
    if 'logged_in' in session:
        upi_id = request.form['upi_id']
        txn_amount = request.form['txn_amount']
        txn_Obalance = request.form['txn_Obalance']
        New_Balance_orig = request.form['New_Balance_orig']
        upi_state = request.form['upi_state']
        upi_pincode = request.form['upi_pincode']
        txn_date = request.form['txn_date']
        txn_seller_name = request.form['txn_seller_name']
        txn_seller_category = request.form['txn_seller_category']
        

        features = np.array([[int(upi_id) , float(txn_amount) , float(txn_Obalance) , float(New_Balance_orig)]])
        prediction = model.predict(features)[0]


        if prediction == 'Fraud':
            flash("Fraud Transaction", "danger")
        else:
            flash("Valid Transaction","success")
        return render_template('verify.html')
    else:
        flash("You are not logged in!", "danger")
        return redirect(url_for('get_login'))


if __name__ == "__main__":
    print("Reading Data")
    data = pd.read_csv("C:\\Users\\Admin\\Desktop\\Project\\balanced_dataset_50_50.csv")

    print("Mapping Data based on Columns")
    data["type"] = data["type"].map({"CASH_OUT": 1,"PAYMENT": 2,"CASH_IN": 3,"TRANSFER": 4,"DEBIT": 5})
    data["isFraud"] = data["isFraud"].map({0: "No Fraud" ,1: "Fraud"})
    
    print("Converting to np array")
    x = np.array(data[["type","amount","oldbalanceOrg","newbalanceOrig"]])
    y = np.array(data[["isFraud"]])

    print("Training the model")
    xtrain, xtest, ytrain, ytest = train_test_split(x, y, test_size=0.10, random_state=42)
    model = DecisionTreeClassifier()
    model.fit(xtrain, ytrain)
    score = model.score(xtest, ytest)
    print("Score:",score)
    

    app.run(host="0.0.0.0", debug=True)