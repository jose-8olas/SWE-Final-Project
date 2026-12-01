"""Tests for role-based access control (NFR-02, NFR-08, T-05)."""
import pytest

from access import (
    ACTION_REVIEW, ACTION_UPLOAD, ACTION_VIEW, ACTION_VIEW_CONFIDENTIAL, ROLE_EMPLOYEE,
    ROLE_MANAGER, authenticate, can, filter_item, login, require,
)

MANAGER = {"username": "manager", "role": ROLE_MANAGER}
EMPLOYEE = {"username": "employee", "role": ROLE_EMPLOYEE}
ITEM = {"item_name": "AA Batteries", "current_stock": 10, "supplier_cost": 9.99}


def test_correct_logins():
    assert authenticate("manager", "manager123") == MANAGER
    assert authenticate("employee", "employee123") == EMPLOYEE
    assert authenticate(" Manager ", "manager123") == MANAGER  # name ignores case and spaces


@pytest.mark.parametrize("username, password", [
    ("manager", "wrong"), ("manager", ""), ("manager", None), ("nobody", "manager123"),
    ("", ""), (None, None), ("employee", "manager123"),
])
def test_bad_logins_fail(username, password):
    assert authenticate(username, password) is None


def test_passwords_are_not_stored_as_text():
    from access import USERS
    assert "manager123" not in str(USERS) and "employee123" not in str(USERS)


def test_manager_can_do_everything():
    for action in (ACTION_UPLOAD, ACTION_VIEW, ACTION_VIEW_CONFIDENTIAL, ACTION_REVIEW):
        assert can(MANAGER, action)


def test_employee_can_upload_and_view_only():
    assert can(EMPLOYEE, ACTION_UPLOAD) and can(EMPLOYEE, ACTION_VIEW)
    assert not can(EMPLOYEE, ACTION_REVIEW)
    assert not can(EMPLOYEE, ACTION_VIEW_CONFIDENTIAL)


def test_require_logs_allowed_and_denied():
    log = []
    require(EMPLOYEE, ACTION_VIEW, log)
    with pytest.raises(PermissionError, match="Access denied"):
        require(EMPLOYEE, ACTION_REVIEW, log)
    assert [(e["action"], e["result"]) for e in log] == [
        (ACTION_VIEW, "allowed"), (ACTION_REVIEW, "denied")]
    assert log[1]["username"] == "employee" and log[1]["role"] == ROLE_EMPLOYEE
    assert "timestamp" in log[1]


def test_unknown_role_is_denied_everything():
    stranger = {"username": "x", "role": "Visitor"}
    assert not can(stranger, ACTION_VIEW)


def test_supplier_cost_hidden_from_employee_but_not_manager():
    assert "supplier_cost" not in filter_item(ITEM, EMPLOYEE)
    assert filter_item(ITEM, MANAGER)["supplier_cost"] == 9.99
    assert ITEM["supplier_cost"] == 9.99  # the original is not changed


def test_login_succeeds_after_a_typo():
    answers = iter(["manager", "bad", "manager", "manager123"])
    user = login(ask=lambda p: next(answers), ask_password=lambda p: next(answers), show=lambda m: None)
    assert user == MANAGER


def test_login_gives_up_after_three_failures():
    shown = []
    user = login(ask=lambda p: "manager", ask_password=lambda p: "nope", show=shown.append)
    assert user is None
    assert shown.count("Incorrect username or password.") == 3


def test_login_handles_no_input():
    def eof(prompt):
        raise EOFError
    assert login(ask=eof, ask_password=eof, show=lambda m: None) is None