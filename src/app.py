# Copyright © 2026 Devin B. Royal. All Rights Reserved.
"""JAVA1KIND™ Digital Document Approval Platform | J1K-MS-DDA-003 | v1.0.0"""
import os, secrets
from pathlib import Path
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date

DATA_DIR = Path(os.environ.get('DATA_DIR', Path.home() / '.java1kind' / 'J1K-MS-DDA-003'))
DATA_DIR.mkdir(parents=True, exist_ok=True)
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', f'sqlite:///{DATA_DIR}/app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['BRAND_NAME'] = os.environ.get('BRAND_NAME', 'Document Approval')
db = SQLAlchemy(app); login_manager = LoginManager(app); login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    def set_password(self, p): self.password_hash = generate_password_hash(p)
    def check_password(self, p): return check_password_hash(self.password_hash, p)


class Document(db.Model):
    __tablename__ = 'documents'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(30), default='draft')
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ApprovalStep(db.Model):
    __tablename__ = 'approval_steps'
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'))
    step_order = db.Column(db.Integer, nullable=False, default=1)
    approver_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    status = db.Column(db.String(20), default='pending')

class Approval(db.Model):
    __tablename__ = 'approvals'
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'))
    approver_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    decision = db.Column(db.String(20))
    decided_at = db.Column(db.DateTime, default=datetime.utcnow)

class Comment(db.Model):
    __tablename__ = 'comments'
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'))
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


@login_manager.user_loader
def load_user(uid): return db.session.get(User, int(uid))
def first_run(): return User.query.count() == 0

@app.before_request
def check_setup():
    if request.endpoint in ('setup','static'): return
    if first_run(): return redirect(url_for('setup'))

@app.route('/setup', methods=['GET','POST'])
def setup():
    if not first_run(): return redirect(url_for('dashboard'))
    if request.method == 'POST':
        u,e,p = request.form.get('username','').strip(), request.form.get('email','').strip(), request.form.get('password','')
        if not (u and e and p): flash('All fields required.','error'); return render_template('setup.html', brand=app.config['BRAND_NAME'])
        user=User(username=u,email=e,role='admin'); user.set_password(p); db.session.add(user); db.session.commit()
        flash('Admin created.','success'); return redirect(url_for('login'))
    return render_template('setup.html', brand=app.config['BRAND_NAME'])

@app.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('dashboard'))
    if request.method == 'POST':
        user=User.query.filter_by(username=request.form.get('username','').strip()).first()
        if user and user.check_password(request.form.get('password','')): login_user(user); return redirect(url_for('dashboard'))
        flash('Invalid credentials.','error')
    return render_template('login.html', brand=app.config['BRAND_NAME'])

@app.route('/logout')
@login_required
def logout(): logout_user(); return redirect(url_for('login'))


@app.route('/')
@login_required
def dashboard():
    stats = dict(total=Document.query.count(), draft=Document.query.filter_by(status='draft').count(),
                 pending=Document.query.filter_by(status='pending_approval').count(),
                 approved=Document.query.filter_by(status='approved').count(),
                 rejected=Document.query.filter_by(status='rejected').count())
    return render_template('dashboard.html', brand=app.config['BRAND_NAME'], stats=stats,
                           recent=Document.query.order_by(Document.created_at.desc()).limit(5).all())

@app.route('/documents', methods=['GET','POST'])
@login_required
def documents():
    if request.method == 'POST':
        t = request.form.get('title','').strip()
        if t:
            db.session.add(Document(title=t, description=request.form.get('description',''), owner_id=current_user.id))
            db.session.commit(); flash('Document created.','success')
    return render_template('documents.html', brand=app.config['BRAND_NAME'], documents=Document.query.order_by(Document.created_at.desc()).all())

@app.route('/documents/<int:did>', methods=['GET','POST'])
@login_required
def document_detail(did):
    doc = db.session.get(Document, did)
    if not doc: flash('Not found.','error'); return redirect(url_for('documents'))
    if request.method == 'POST':
        b = request.form.get('body','').strip()
        if b: db.session.add(Comment(document_id=did, author_id=current_user.id, body=b)); db.session.commit(); flash('Comment added.','success')
    return render_template('document_detail.html', brand=app.config['BRAND_NAME'], doc=doc,
                           comments=Comment.query.filter_by(document_id=did).all(),
                           approvals=Approval.query.filter_by(document_id=did).order_by(Approval.decided_at).all(),
                           steps=ApprovalStep.query.filter_by(document_id=did).all())

@app.route('/documents/<int:did>/submit', methods=['POST'])
@login_required
def submit_document(did):
    doc = db.session.get(Document, did)
    if doc and doc.status in ('draft', 'rejected'):
        doc.status='pending_approval'; db.session.commit(); flash('Submitted for approval.','success')
    elif doc:
        flash(f'Cannot submit a document with status {doc.status}.','error')
    return redirect(url_for('document_detail', did=did))

@app.route('/documents/<int:did>/approve', methods=['POST'])
@login_required
def approve_document(did):
    doc = db.session.get(Document, did)
    if doc:
        decision = request.form.get('decision','approved')
        if decision not in ('approved', 'rejected'):
            flash('Invalid decision.','error'); return redirect(url_for('document_detail', did=did))
        if doc.status != 'pending_approval':
            flash('Only documents pending approval can be approved or rejected.','error')
            return redirect(url_for('document_detail', did=did))
        doc.status = decision
        db.session.add(Approval(document_id=did, approver_id=current_user.id, decision=decision))
        db.session.commit(); flash(f'Document {decision}.','success')
    return redirect(url_for('document_detail', did=did))


def create_app(testing=False):
    if testing: app.config.update(TESTING=True, SQLALCHEMY_DATABASE_URI='sqlite:///:memory:', WTF_CSRF_ENABLED=False)
    with app.app_context(): db.create_all()
    return app

if __name__ == '__main__':
    with app.app_context(): db.create_all()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5103)), debug=False)
# Copyright © 2026 Devin B. Royal. All Rights Reserved.
