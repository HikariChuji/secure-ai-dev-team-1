import sqlite3
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional


class SearchError(Enum):
    """検索処理のユーザー向け分類。"""

    INVALID_INPUT = "invalid_input"
    NOT_FOUND = "not_found"
    INTERNAL_ERROR = "internal_error"


@dataclass(frozen=True)
class SearchResult:
    ok: bool
    employees: List[dict]
    error: Optional[SearchError] = None


def search_employees(
    db: sqlite3.Connection,
    authenticated_employee_id: str,
    search_name: str,
    limit: int,
) -> SearchResult:
    """
    ログイン中社員と同じ部署に所属する社員を氏名の部分一致で検索する。

    戻り値には氏名と業務用メールアドレスのみを含める。
    個人識別情報をログへ残さないことを想定し、検索名や社員IDは受け取らないログ処理にする。
    """
    if not isinstance(search_name, str):
        return SearchResult(False, [], SearchError.INVALID_INPUT)

    search_name = search_name.strip()
    if not 1 <= len(search_name) <= 100:
        return SearchResult(False, [], SearchError.INVALID_INPUT)

    if isinstance(limit, bool) or not isinstance(limit, int):
        return SearchResult(False, [], SearchError.INVALID_INPUT)
    if not 1 <= limit <= 100:
        return SearchResult(False, [], SearchError.INVALID_INPUT)

    try:
        department_row = db.execute(
            """
            SELECT department_id
            FROM employees
            WHERE employee_id = ?
              AND active = 1
            """,
            (authenticated_employee_id,),
        ).fetchone()

        if department_row is None:
            return SearchResult(False, [], SearchError.INTERNAL_ERROR)

        department_id = department_row[0]
        escaped_name = escape_like(search_name)

        rows = db.execute(
            """
            SELECT name, work_email
            FROM employees
            WHERE department_id = ?
              AND active = 1
              AND name LIKE ? ESCAPE '\\'
            ORDER BY name
            LIMIT ?
            """,
            (department_id, "%" + escaped_name + "%", limit),
        ).fetchall()

        if not rows:
            return SearchResult(False, [], SearchError.NOT_FOUND)

        employees = [{"name": name, "email": email} for name, email in rows]
        return SearchResult(True, employees, None)

    except sqlite3.Error:
        return SearchResult(False, [], SearchError.INTERNAL_ERROR)


def escape_like(value: str) -> str:
    """LIKE検索でワイルドカードとして扱う文字をエスケープする。"""
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
