import pytest
import requests

from config import settings

@pytest.mark.regression
def test_user_list_without_token():
    resp=requests.get(
        f"{settings.BASE_URL}/system/user/list",
        params={"pageNum":1,"pageSize":10},
        timeout=10
    )
    assert resp.json()["code"]==401

@pytest.mark.regression
@pytest.mark.parametrize(
    "headers",
    [
        {"Authorization": "Bearer fake.token.value"},
        {"Authorization": ""}
    ],
    ids=["伪造token","空token"],
)
def test_user_list_invalid_token(headers):
    resp=requests.get(
        f"{settings.BASE_URL}/system/user/list",
        params={"pageNum":1,"pageSize":10},
        headers=headers,
        timeout=10
    )
    assert resp.json()["code"]==401


