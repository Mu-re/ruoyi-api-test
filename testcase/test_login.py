import pytest

@pytest.mark.smoke
def test_login_success(token):
    assert isinstance(token,str)
    assert len(token)>0

@pytest.mark.smoke
def test_token_can_get_user_info(client):
    resp=client.get("/getInfo")
    assert resp.status_code==200
    assert resp.json()["user"]["userName"] == "admin"