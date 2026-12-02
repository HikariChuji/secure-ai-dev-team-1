# secure-ai-dev-team-1

研修用の架空システムです。

## Employee search

認証済み社員の所属部署内だけを検索対象とする SQLite 用の Python 関数です。

主な仕様:

- 入力: 検索名（氏名の部分一致）と件数（1〜100）
- 出力: 氏名と業務用メールアドレス
- 結果区分: 不正入力、検索0件、障害
- 部署外の社員情報を返さないサーバー側の認可制御
- 検索名・社員IDなどの個人識別情報をログへ残さない設計

想定するテーブル:

```sql
CREATE TABLE employees (
    employee_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    work_email TEXT NOT NULL,
    department_id TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1
);
```

実装は `employee_search.py` を参照してください。
