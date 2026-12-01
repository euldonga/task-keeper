from sqlalchemy import event


def test_list_tasks_does_not_issue_n_plus_one(client, db_session):
    for i in range(3):
        client.post("/tasks", json={"title": f"할 일 {i}", "tags": [f"태그{i}"]})
    db_session.expire_all()

    statements = []

    def record(conn, cursor, statement, *args):
        statements.append(statement)

    engine = db_session.get_bind()
    event.listen(engine, "before_cursor_execute", record)
    try:
        res = client.get("/tasks")
    finally:
        event.remove(engine, "before_cursor_execute", record)

    assert res.status_code == 200
    assert len(res.json()) == 3
    assert len(statements) == 2
