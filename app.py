from flask import Flask, render_template, redirect, url_for, request, session, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import webbrowser
from threading import Timer

app = Flask(__name__)
app.secret_key = "secret123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lab_issues.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# =====================
# Database Models
# =====================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(80), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin' or 'student'


class Issue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    room = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default='Pending')
    fixed_date = db.Column(db.String(50), nullable=True)
    report_date = db.Column(db.String(50), nullable=True)  # ✅ added column


# =====================
# Database Setup
# =====================
with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        db.session.add(User(username='admin', password='admin123', role='admin'))
    if not User.query.filter_by(username='student').first():
        db.session.add(User(username='student', password='student123', role='student'))
    db.session.commit()


# =====================
# Routes
# =====================
@app.route('/')
def home():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')

        user = User.query.filter_by(username=username, password=password).first()

        if user:
            session['user'] = user.username
            session['role'] = user.role
            return jsonify({"success": True, "role": user.role})
        else:
            return jsonify({"success": False}), 401

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# =====================
# ADMIN DASHBOARD
# =====================
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    issues = Issue.query.order_by(Issue.id.desc()).all()
    return render_template('admin_dashboard.html', issues=issues)


# =====================
# STUDENT DASHBOARD
# =====================
@app.route('/student/dashboard', methods=['GET', 'POST'])
def student_dashboard():
    if 'user' not in session or session.get('role') != 'student':
        return redirect(url_for('login'))

    if request.method == 'POST':
        room = request.form.get('room')
        pc_number = request.form.get('pc_number')
        description = request.form.get('description')

        if not room or not pc_number or not description:
            return jsonify({"success": False, "message": "Please fill out all fields."})

        # ✅ Add report_date here
        issue = Issue(
            room=f"{room} - PC{pc_number}",
            description=description,
            status='Pending',
            report_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        db.session.add(issue)
        db.session.commit()
        return jsonify({"success": True, "message": "Issue reported successfully!"})

    return render_template('student_dashboard.html')


# =====================
# MARK AS FIXED
# =====================
@app.route('/mark_fixed/<int:issue_id>', methods=['POST'])
def mark_fixed(issue_id):
    if 'user' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))

    issue = Issue.query.get(issue_id)
    if issue and issue.status != 'Fixed':
        issue.status = 'Fixed'
        issue.fixed_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        db.session.commit()
        flash(f"Issue #{issue.id} marked as fixed on {issue.fixed_date}")
    return redirect(url_for('admin_dashboard'))


# =====================
# DELETE ISSUE
# =====================
@app.route('/delete/<int:issue_id>', methods=['POST'])
def delete(issue_id):
    if 'user' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))

    issue = Issue.query.get(issue_id)
    if issue:
        db.session.delete(issue)
        db.session.commit()

    return redirect(url_for('admin_dashboard'))


# =====================
# REPORT ISSUE ENDPOINT
# =====================
@app.route('/report_issue', methods=['POST'])
def report_issue():
    if 'user' not in session or session['role'] != 'student':
        return jsonify({'success': False, 'message': 'Unauthorized'})

    room = request.form.get('room')
    pc_number = request.form.get('pc_number')
    description = request.form.get('description')

    if not room or not pc_number or not description:
        return jsonify({'success': False, 'message': 'Missing data'})

    issue = Issue(
        room=f"{room} - {pc_number}",
        description=description,
        report_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.session.add(issue)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Report submitted successfully!'})



# =====================
# ROOM-SPECIFIC ROUTE (ML / PL / 308)
# =====================
@app.route('/room/<room_name>')
def room_issues(room_name):
    if 'user' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))

    issues = Issue.query.filter(Issue.room.like(f"{room_name}%")).order_by(Issue.id.desc()).all()
    return render_template('room_issues.html', room_name=room_name, issues=issues)


# =====================
# RUN APP
# =====================
if __name__ == '__main__':
    def open_browser():
        webbrowser.open_new('http://127.0.0.1:5000')
    Timer(1, open_browser).start()
    app.run(debug=True, port=5000, use_reloader=False)
