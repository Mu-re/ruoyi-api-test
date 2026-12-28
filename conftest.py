import pytest
import requests

from common.http_client import HttpClient
from config import settings

def pytest_html_report_title(report):
    report.title = "若依接口自动化测试报告"

@pytest.fixture(scope="session")
def base_url():
    return settings.BASE_URL

@pytest.fixture(scope="session")
def token(base_url):
    resp=requests.post(
        f"{base_url}/login",
        json={"username": settings.USERNAME, "password": settings.PASSWORD},
    )
    return resp.json()["token"]

@pytest.fixture(scope="session")
def client(base_url, token):
    c=HttpClient(base_url, token)
    yield c
    c.close()