
import pytest

from app import create_app, db
from app.models import Expense


@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.test_client() as client:
        yield client

    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Expense" in response.data


def test_add_expense(client):
    response = client.post("/add", data={
        "title": "Lunch",
        "amount": "150",
        "category": "Food",
        "expense_date": "2026-11-30",
        "notes": "Lunch expense"
    })

    assert response.status_code == 302

    with client.application.app_context():
        expense = Expense.query.filter_by(title="Lunch").first()

        assert expense is not None
        assert float(expense.amount) == 150.0


def test_invalid_expense(client):
    response = client.post("/add", data={
        "title": "Invalid Expense",
        "amount": "0",
        "category": "Food",
        "expense_date": "2026-11-30",
        "notes": ""
    })

    assert response.status_code == 200

    with client.application.app_context():
        expense = Expense.query.filter_by(
            title="Invalid Expense"
        ).first()

        assert expense is None


def test_delete_expense(client):
    with client.application.app_context():
        expense = Expense(
            title="Travel",
            amount=200,
            category="Travel"
        )

        db.session.add(expense)
        db.session.commit()

        expense_id = expense.id

    response = client.post(f"/delete/{expense_id}")

    assert response.status_code == 302

    with client.application.app_context():
        expense = db.session.get(Expense, expense_id)

        assert expense is None
