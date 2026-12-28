# 若依（RuoYi-Vue）接口自动化测试

基于 pytest + requests 的若依后台管理系统接口自动化测试项目，共 **23 条用例**、覆盖 **8 个接口**，支持 YAML 数据驱动、测试数据自动清理、数据库断言与 HTML 测试报告。

## 技术栈

Python · pytest · requests · PyYAML · pymysql · pytest-html

## 目录结构

```
ruoyi-api-test/
├── common/
│   ├── __init__.py
│   ├── db_client.py        # pymysql 查询封装（参数化 SQL）
│   └── http_client.py      # Session 请求封装（统一 base_url / token）
├── config/
│   ├── __init__.py
│   └── settings.py         # 环境配置（数据库密码走环境变量）
├── data/
│   ├── role_list.yaml      # 角色列表参数化数据
│   ├── user_detail.yaml    # 用户详情参数化数据
│   └── user_list.yaml      # 用户列表参数化数据
├── testcase/
│   ├── test_auth.py        # 未登录 / 伪造 token / 空 token 鉴权用例
│   ├── test_login.py       # 登录与当前用户信息
│   ├── test_role.py        # 角色列表分页查询
│   └── test_user.py        # 用户增删改查、异常校验、落库与逻辑删除
├── conftest.py             # fixture：base_url / token / client，报告标题 hook
├── pytest.ini              # 用例发现、mark、html 报告、中文 id
├── requirements.txt
└── README.md
```

## 快速开始

前置：本地已启动若依后端（`http://localhost:8080`）与 MySQL（默认 `3307` 端口，库名 `ry-vue`，按需修改 `config/settings.py`）。

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 数据库密码通过环境变量传入，不要写进代码
$env:DB_PASSWORD="你的数据库密码"

pytest                    # 全量 23 条，并生成报告
pytest -m smoke           # 只跑冒烟：2 条（登录与鉴权）
pytest -m regression      # 只跑回归：21 条
```

报告输出：`report/report.html`（已在 `.gitignore` 中忽略，运行后生成）。

## 用例覆盖

共 23 条用例，覆盖 8 个接口：

| 模块 | 接口 | 用例数 | 覆盖场景 |
| --- | --- | --- | --- |
| 登录鉴权 | `POST /login`、`GET /getInfo` | 2 | 登录拿 token、带 token 获取当前用户信息 |
| 鉴权校验 | `GET /system/user/list` | 3 | 无 token、伪造 token、空 token 均返回业务 code 401 |
| 用户查询 | `GET /system/user/list` | 5 | YAML 参数化分页 4 组（含 `pageSize=0` 边界）、按用户名过滤 |
| 用户详情 | `GET /system/user/{userId}` | 3 | 存在的用户、不存在的用户、负数 ID |
| 用户写操作 | `POST /system/user`、`PUT /system/user`、`DELETE /system/user/{userId}` | 6 | 新增成功、修改昵称、缺必填参数、重复用户名、落库校验、逻辑删除校验 |
| 角色管理 | `GET /system/role/list` | 4 | YAML 参数化分页 4 组（含 `pageSize=0` 边界） |
| **合计** | **8 个接口** | **23** | smoke 2 条 / regression 21 条 |

## 设计亮点

- **会话级登录复用**：`conftest.py` 的 `scope="session"` 登录 fixture，全程只登录一次，`HttpClient` 统一注入 `Authorization: Bearer <token>`。
- **请求二次封装**：`common/http_client.py` 封装 `get/post/put/delete`，用例只写接口路径；切换环境只改 `config/settings.py` 的 `BASE_URL`。
- **数据驱动**：YAML 存放请求参数与预期值，`parametrize` + 中文 `ids`，新增用例不改代码。
- **用例可重复运行**：`temp_user` fixture 用 `yield` 实现「新增造数 → 用例执行 → 删除清理」，断言失败也会清理；连续两轮全量均 23 passed。
- **接口层 + 数据库层双重断言**：`pymysql` 查询 `sys_user`，验证字段正确落库、密码以 BCrypt 密文存储（非明文）、删除为逻辑删除（`del_flag='2'`）。
- **异常与安全用例**：无 token / 伪造 token / 空 token；缺必填参数；重复用户名（只让一个字段违规，保证失败原因唯一）。
- **报告与标记**：`smoke` / `regression` 分级执行，pytest-html 生成单文件报告。

## 测试记录与发现

- `pageSize=0` 时 `GET /system/user/list` 返回 `code=200` 与空列表，分页参数边界未做校验（返回空数据而非参数错误），已记录为待与接口文档确认项。
- 删除用户为**逻辑删除**：`DELETE` 后列表过滤该用户，`sys_user.del_flag` 变为 `'2'`，记录仍保留在数据库中。
- 未登录或无效 token 时返回 HTTP 200 + 业务 `code=401`，鉴权结果体现在业务码而非 HTTP 状态码。

## 后续改进

- 接入 GitHub Actions，push 时自动运行 `pytest -m smoke`
- 继续补充菜单、字典、部门等模块接口用例
- 引入 `pytest-xdist` 并行执行与 `allure` 报告
