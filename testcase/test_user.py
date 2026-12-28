from pathlib import Path
from common.db_client import  query_one

import pytest
import yaml

USER_LIST_DATA=yaml.safe_load(
    (Path(__file__).parent.parent /"data"/"user_list.yaml").read_text(encoding="utf-8")
)

USER_DETAIL_DATA=yaml.safe_load(
    (Path(__file__).parent.parent /"data"/"user_detail.yaml").read_text(encoding="utf-8")
)

@pytest.mark.regression
@pytest.mark.parametrize("case",USER_LIST_DATA,ids=[c["case"]for c in USER_LIST_DATA])
def test_user_list(client,case):
    params =case["params"]
    resp=client.get("/system/user/list",params=params)
    body=resp.json()
    assert resp.status_code == 200
    assert body["code"]==200
    assert isinstance(body["total"],int)
    assert body["total"]>=len(body["rows"])
    assert len(body["rows"])<=params["pageSize"]

@pytest.mark.regression
def test_user_list_filter_by_username(client):
    resp=client.get(
        "/system/user/list",
        params={"pageNum":1,"pageSize":10,"userName":"admin"}
    )
    assert resp.status_code == 200
    body=resp.json()
    assert body["code"]==200
    assert body["total"]>=1
    assert len(body["rows"]) >= 1
    assert all("admin" in u["userName"] for u in body["rows"])

@pytest.mark.regression
@pytest.mark.parametrize("case",USER_DETAIL_DATA,ids=[c["case"]for c in USER_DETAIL_DATA])
def test_user_detail(client,case):
    resp=client.get(f"/system/user/{case['userId']}")
    assert resp.status_code == 200
    body=resp.json()
    assert body["code"]==case["expect_code"]

    data=body.get("data")
    if case["expect_has_data"]:
        assert data is not None
        assert data["userId"]==case["userId"]
        assert data["userName"]==case["expect_userName"]
        assert data["deptId"]==case["expect_deptId"]
        assert isinstance(body["roles"],list) and len(body["roles"]) > 0
        assert isinstance(body["postIds"],list)
    else:
        assert data is None

@pytest.fixture()
def temp_user(client):
    username="auto_test_001"
    payload={
        "userName": username,
        "nickName": "自动化测试用户",
        "password": "Test@123456",
        "deptId": 103,
        "phonenumber": "13800000001",
        "email": "auto_test_001@example.com",
        "sex": "0",
        "status": "0",
        "postIds": [1],
        "roleIds": [2],
        "remark": "pytest 自动化测试创建"
    }

    #前置：新增用户
    add_resp=client.post("/system/user",json=payload)
    assert add_resp.json()["code"]==200,add_resp.json()

    #列表反查userId
    list_resp=client.get(
        "/system/user/list",
        params={"pageNum":1,"pageSize":10,"userName":username}
    )
    rows=list_resp.json()["rows"]
    assert len(rows)==1
    user_id=rows[0]["userId"]

    yield {"userId":user_id,"userName":username}

    #后置：清理，不管用例通过还是失败都会执行
    client.delete(f"/system/user/{user_id}")

#新增成功用例
@pytest.mark.regression
def test_user_add_success(client,temp_user):
    resp=client.get(
         "/system/user/list",
         params={"pageNum":1,"pageSize":10,"userName":temp_user["userName"]},
    )
    body=resp.json()
    assert body["code"]==200
    assert body["total"]==1
    row=body["rows"][0]
    assert row["userId"]==temp_user["userId"]
    assert row["userName"]==temp_user["userName"]
    assert row["status"]=="0"

#修改成功用例
@pytest.mark.regression
def test_user_update_nickname(client,temp_user):
    user_id=temp_user["userId"]

    detail=client.get(f"/system/user/{user_id}").json()["data"]
    payload={
        "userId": user_id,
        "deptId": detail["deptId"],
        "userName": detail["userName"],
        "nickName": "auto_test_nick",
        "phonenumber": detail["phonenumber"],
        "email": detail["email"],
        "sex": detail["sex"],
        "status": detail["status"],
        "roleIds": detail["roleIds"],
        "postIds": detail["postIds"],
        "remark": detail["remark"]
    }

    put_resp=client.put("/system/user",json=payload)
    assert put_resp.json()["code"]==200

    after=client.get(f"/system/user/{user_id}").json()["data"]
    assert after["nickName"]=="auto_test_nick"
    assert after["userName"]==temp_user["userName"]

@pytest.mark.regression
def test_user_add_missing_username(client):
    payload = {
        "nickName": "缺用户名测试",
        "password": "Test@123456",
        "deptId": 103,
        "phonenumber": "13800000002",
        "email": "missing_username@example.com",
        "sex": "0",
        "status": "0",
        "postIds": [1],
        "roleIds": [2],
    }
    resp = client.post("/system/user", json=payload)
    body = resp.json()
    assert body["code"] == 500
    assert "用户账号" in body["msg"]


@pytest.mark.regression
def test_user_add_duplicate_username(client, temp_user):
    payload = {
        "userName": temp_user["userName"],
        "nickName": "重复用户名",
        "password": "Test@123456",
        "deptId": 103,
        "phonenumber": "13800000002",
        "email": "auto_test_002@example.com",
        "sex": "0",
        "status": "0",
        "postIds": [1],
        "roleIds": [2],
    }
    resp = client.post("/system/user", json=payload)
    body = resp.json()
    assert body["code"] == 500
    assert "存在" in body["msg"]


@pytest.mark.regression
def test_user_add_persisted_in_db(client, temp_user):
    row = query_one(
        "SELECT user_id, user_name, phonenumber, del_flag, password "
        "FROM sys_user WHERE user_id = %s",
        (temp_user["userId"],),
    )
    assert row is not None
    assert row["user_name"] == temp_user["userName"]
    assert row["phonenumber"] == "13800000001"
    assert row["del_flag"] == "0"
    assert row["password"] != "Test@123456"

@pytest.mark.regression
def test_user_delete_logic_in_db(client, temp_user):
    user_id = temp_user["userId"]

    del_resp = client.delete(f"/system/user/{user_id}")
    assert del_resp.json()["code"] == 200

    list_body = client.get(
        "/system/user/list",
        params={"pageNum": 1, "pageSize": 10, "userName": temp_user["userName"]},
    ).json()
    assert list_body["total"] == 0

    row = query_one(
        "SELECT del_flag FROM sys_user WHERE user_id = %s",
        (user_id,),
    )
    assert row is not None
    assert row["del_flag"] == "2"
