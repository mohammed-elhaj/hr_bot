import pandas as pd


def _write_vacations(path):
    pd.DataFrame([{
        "employee_id": 1001, "name": "Test User", "position": "Engineer",
        "department": "IT", "annual_balance": 30, "used_days": 5,
        "remaining_balance": 25, "last_updated": "2025-01-01",
    }]).to_csv(path, index=False)


# --- VacationTool -----------------------------------------------------------

def test_check_balance_returns_employee(tmp_path, vacation_tool_module):
    f = tmp_path / "vacations.csv"
    _write_vacations(f)
    tool = vacation_tool_module.VacationTool(str(f))

    result = tool.check_balance("1001")

    assert result["status"] == "success"
    assert result["remaining_balance"] == 25.0
    assert result["used_days"] == 5.0


def test_check_balance_unknown_employee(tmp_path, vacation_tool_module):
    f = tmp_path / "vacations.csv"
    _write_vacations(f)
    tool = vacation_tool_module.VacationTool(str(f))

    assert tool.check_balance("4242")["status"] == "not_found"


def test_update_balance_moves_days(tmp_path, vacation_tool_module):
    f = tmp_path / "vacations.csv"
    _write_vacations(f)
    tool = vacation_tool_module.VacationTool(str(f))

    assert tool.update_balance("1001", 3)["status"] == "success"
    after = tool.check_balance("1001")
    assert after["used_days"] == 8.0
    assert after["remaining_balance"] == 22.0


def test_missing_vacations_file_is_created(tmp_path, vacation_tool_module):
    f = tmp_path / "new.csv"
    vacation_tool_module.VacationTool(str(f))
    assert f.exists()
    assert "remaining_balance" in pd.read_csv(f).columns


# --- TicketTool (vacation requests) ------------------------------------------

def test_vacation_request_counts_days_inclusively(tmp_path, ticket_tool_module):
    f = tmp_path / "tickets.csv"
    tool = ticket_tool_module.TicketTool(str(f))

    result = tool.create_ticket("1001", "2025-03-10", "2025-03-14", "annual")

    assert result["status"] == "success"
    saved = pd.read_csv(f)
    assert saved.loc[0, "days_count"] == 5
    assert saved.loc[0, "status"] == "pending"


def test_single_day_request_is_one_day(tmp_path, ticket_tool_module):
    f = tmp_path / "tickets.csv"
    tool = ticket_tool_module.TicketTool(str(f))

    tool.create_ticket("1001", "2025-03-10", "2025-03-10", "sick")

    assert pd.read_csv(f).loc[0, "days_count"] == 1


def test_end_before_start_is_rejected(tmp_path, ticket_tool_module):
    f = tmp_path / "tickets.csv"
    tool = ticket_tool_module.TicketTool(str(f))

    result = tool.create_ticket("1001", "2025-03-14", "2025-03-10", "annual")

    assert result["status"] == "error"
    assert pd.read_csv(f).empty


def test_update_ticket_status(tmp_path, ticket_tool_module):
    f = tmp_path / "tickets.csv"
    tool = ticket_tool_module.TicketTool(str(f))
    ticket_id = tool.create_ticket("1001", "2025-03-10", "2025-03-11", "annual")["ticket_id"]

    assert tool.update_ticket_status(ticket_id, "approved", "9001")["status"] == "success"
    assert pd.read_csv(f).loc[0, "status"] == "approved"


# --- SupportTicketTool -------------------------------------------------------

def test_support_ticket_has_st_prefix(tmp_path, support_ticket_tool_module):
    f = tmp_path / "support.csv"
    tool = support_ticket_tool_module.SupportTicketTool(str(f))

    result = tool.create_ticket("1001", "Laptop", "Screen is broken")

    assert result["status"] == "success"
    assert result["ticket_id"].startswith("ST-")
    assert pd.read_csv(f).loc[0, "status"] == "open"
