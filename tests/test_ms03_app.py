# Copyright © Devin B. Royal. All Rights Reserved.
"""Tests for Digital Document Approval Platform (J1K-MS-DDA-003)"""
import sys, os, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

@pytest.fixture
def app():
    import sys as _sys
    _sys.modules.pop('app', None)
    os.environ['DATABASE_URL'] = 'sqlite://'
    from app import create_app, db
    application = create_app(testing=True)
    with application.app_context(): db.create_all(); yield application; db.drop_all()

@pytest.fixture
def client(app): return app.test_client()

@pytest.fixture
def auth_client(app, client):
    from app import db, User
    with app.app_context(): u=User(username='admin',email='admin@test.com',role='admin'); u.set_password('pass123'); db.session.add(u); db.session.commit()
    client.post('/login', data={'username':'admin','password':'pass123'}); return client

def test_app_creates(app): assert app is not None
def test_db_init(app):
    from app import User
    with app.app_context(): assert User.query.count() == 0
def test_login_200(client, app):
    from app import db, User
    with app.app_context(): u=User(username='a',email='a@a.com'); u.set_password('p'); db.session.add(u); db.session.commit()
    assert client.get('/login').status_code == 200
def test_setup_200(client): assert client.get('/setup').status_code == 200
def test_first_run_redirect(client):
    r=client.get('/', follow_redirects=False); assert r.status_code in (301,302) and b'setup' in r.headers.get('Location','').encode()
def test_create_admin(client, app):
    client.post('/setup', data={'username':'admin','email':'a@a.com','password':'p'}, follow_redirects=True)
    from app import User
    with app.app_context(): assert User.query.count() == 1
def test_authenticate(client, app):
    from app import db, User
    with app.app_context(): u=User(username='admin',email='admin@test.com'); u.set_password('pass'); db.session.add(u); db.session.commit()
    assert client.post('/login', data={'username':'admin','password':'pass'}, follow_redirects=True).status_code == 200
def test_dashboard_requires_auth(client): assert client.get('/', follow_redirects=False).status_code in (301,302)
def test_create_document(auth_client, app):
    auth_client.post('/documents', data={'title':'Test Doc','description':'Desc'}, follow_redirects=True)
    from app import Document
    with app.app_context(): assert Document.query.filter_by(title='Test Doc').count() == 1
def test_doc_default_draft(app):
    from app import db, Document
    with app.app_context(): d=Document(title='Draft'); db.session.add(d); db.session.commit(); assert d.status == 'draft'
def test_submit_doc(auth_client, app):
    from app import db, Document
    with app.app_context(): d=Document(title='Sub'); db.session.add(d); db.session.commit(); did=d.id
    auth_client.post(f'/documents/{did}/submit', follow_redirects=True)
    with app.app_context(): assert db.session.get(Document, did).status == 'pending_approval'
def test_approve_doc(auth_client, app):
    from app import db, Document
    with app.app_context(): d=Document(title='App',status='pending_approval'); db.session.add(d); db.session.commit(); did=d.id
    auth_client.post(f'/documents/{did}/approve', data={'decision':'approved'}, follow_redirects=True)
    with app.app_context(): assert db.session.get(Document, did).status == 'approved'
def test_add_comment(auth_client, app):
    from app import db, Document, Comment
    with app.app_context(): d=Document(title='Cmt'); db.session.add(d); db.session.commit(); did=d.id
    auth_client.post(f'/documents/{did}', data={'body':'Great!'}, follow_redirects=True)
    with app.app_context(): assert Comment.query.filter_by(document_id=did).count() == 1
def test_data_persists(app):
    from app import db, Document
    with app.app_context(): d=Document(title='P'); db.session.add(d); db.session.commit(); did=d.id
    with app.app_context(): assert db.session.get(Document, did).title == 'P'
# Copyright © Devin B. Royal. All Rights Reserved.
