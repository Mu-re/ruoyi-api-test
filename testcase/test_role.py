import pytest
import yaml

from pathlib import Path

ROLE_LIST_DATA=yaml.safe_load(
    (Path(__file__).parent.parent / "data" / "role_list.yaml").read_text("utf-8")
)

@pytest.mark.regression
@pytest.mark.parametrize("case",ROLE_LIST_DATA,ids=[c["case"] for c in ROLE_LIST_DATA])
def test_role_list(client,case):
    params=case["params"]
    resp=client.get("/system/role/list",params=params)
    assert resp.status_code ==200
    body=resp.json()

    assert body["code"]==200
    assert isinstance(body["total"],int)
    assert body["total"]>=len(body["rows"])
    assert len(body["rows"])<=params["pageSize"]

