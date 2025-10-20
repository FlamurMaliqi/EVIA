import pytest

from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine, Session
from sqlmodel.pool import StaticPool

from .main import app
from .dependencies import get_session


@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override

    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


@pytest.fixture
def create_user(client) -> dict[str, str]:
    response = client.post(
        "/users/",
        json={
            "username": "admin",
            "password": "admin_admin",
            "full_name": "Admin Admin",
            "email": "admin@admin.com"
        }
    )
    return response.json()


@pytest.fixture
def authenticate_user(
        client,
        create_user
) -> dict[str, str]:
    response = client.post(
        "/token/",
        data={
            "username": create_user["username"],
            "password": create_user["password"]
        }
    )
    return response.json()


@pytest.fixture
def create_chat(
        client,
        authenticate_user
) -> dict[str, str]:
    response = client.post(
        "/chat/",
        headers={
            "Authorization": f"{authenticate_user["token_type"].title()} {authenticate_user["access_token"]}"
        }
    )
    return response.json()


@pytest.fixture
def create_attachment(
        client,
        authenticate_user,
        create_chat
) -> dict[str, str]:
    response = client.post(
        "/attachment/",
        data={
            "chat_id": create_chat["id"],
            "description": "Sell me this pen"
        },
        headers={
            "Authorization": f"{authenticate_user["token_type"].title()} {authenticate_user["access_token"]}"
        }
    )
    return response.json()


@pytest.fixture
def upload_file(
        client,
        authenticate_user,
        create_attachment
) -> dict[str, str]:
    test_file_name = "test_file.txt"
    test_file_content = b"Hello, this is a test file!"

    response = client.post(
        url="/file/",
        data={
            "file": (test_file_name, test_file_content, "text/plain"),
            "attachment_id": create_attachment["id"]
        },
        headers={
            "Authorization": f"{authenticate_user["token_type"].title()} {authenticate_user["access_token"]}"
        }
    )
    return response.json()


def test_connect_to_ws(
        client,
        authenticate_user
):
    headers = {
        "Authorization": f"{authenticate_user["token_type"].title()} {authenticate_user["access_token"]}"
    }
    with client.websocket_connect("/ws/", headers=headers) as websocket:
        msg = "Hello, world!"
        websocket.send(msg)
        data = websocket.receive_text()
        assert data == msg
