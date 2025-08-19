from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps
import bank_database as db

app = Flask(__name__)
app.secret_key = 'your-secret-key'

# -------------------- Login Auth -------------------- #
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if db.validate_user(username, password):

            session['username'] = username
            return redirect(url_for('index'))
        flash('Invalid credentials')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

# -------------------- Account Operations -------------------- #
@app.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        accNo = int(request.form['accNo'])
        name = request.form['name']
        acc_type = request.form['type'].upper()
        deposit = int(request.form['deposit'])
        try:
            db.create_account(accNo, name, acc_type, deposit)
            flash('Account created successfully')
        except Exception as e:
            flash(str(e))
        return redirect(url_for('create'))
    return render_template('create.html')

@app.route('/delete', methods=['GET', 'POST'])
@login_required
def delete():
    if request.method == 'POST':
        accNo = int(request.form['accNo'])
        db.delete_account(accNo)
        flash('Account deleted')
        return redirect(url_for('delete'))
    return render_template('delete.html')

@app.route('/deposit', methods=['GET', 'POST'])
@login_required
def deposit():
    if request.method == 'POST':
        accNo = int(request.form['accNo'])
        amount = int(request.form['amount'])
        try:
            db.update_balance(accNo, amount, mode=1)
            flash('Deposited successfully')
        except Exception as e:
            flash(str(e))
        return redirect(url_for('deposit'))
    return render_template('deposit.html')

@app.route('/withdraw', methods=['GET', 'POST'])
@login_required
def withdraw():
    if request.method == 'POST':
        accNo = int(request.form['accNo'])
        amount = int(request.form['amount'])
        try:
            db.update_balance(accNo, amount, mode=2)
            flash('Withdrawn successfully')
        except Exception as e:
            flash(str(e))
        return redirect(url_for('withdraw'))
    return render_template('withdraw.html')

@app.route('/balance', methods=['GET', 'POST'])
@login_required
def balance():
    bal = None
    if request.method == 'POST':
        accNo = int(request.form['accNo'])
        bal = db.get_balance(accNo)
        if bal is None:
            flash('Account not found')
    return render_template('balance.html', balance=bal)

@app.route('/modify', methods=['GET', 'POST'])
@login_required
def modify():
    if request.method == 'POST':
        accNo = int(request.form['accNo'])
        name = request.form['name']
        acc_type = request.form['type'].upper()
        deposit = int(request.form['deposit'])
        db.modify_account(accNo, name, acc_type, deposit)
        flash('Account modified')
        return redirect(url_for('modify'))
    return render_template('modify.html')

# -------------------- Dashboard -------------------- #
@app.route('/dashboard')
@login_required
def dashboard():
    total_accounts, total_balance, saving_count, current_count = db.get_dashboard_stats()
    return render_template('dashboard.html',
                           total_accounts=total_accounts,
                           total_balance=total_balance,
                           saving_count=saving_count,
                           current_count=current_count)

# -------------------- Forgot Password -------------------- #
@app.route('/forgot_password')
def forgot_password():
    flash('This is a placeholder. Implement password reset logic.')
    return redirect(url_for('login'))

# -------------------- Signup -------------------- #
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if db.register_user(username, password):
            flash('Account created successfully. Please log in.')
            return redirect(url_for('login'))
        else:
            flash('Username already exists. Choose another.')
    return render_template('signup.html')


if __name__ == '__main__':
    app.run(debug=True)
