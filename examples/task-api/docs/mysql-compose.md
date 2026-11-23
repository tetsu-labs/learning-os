# MySQL + Docker Compose lab

## 開始
Docker Engine / Docker Desktop と Composeを用意します。

```bash
cd examples/task-api
cp .env.example .env
# Edit the passwords in .env
docker compose up --build -d
docker compose ps
docker compose logs --tail=100 app
curl -i http://127.0.0.1:8080/tasks
```

## テスト
```bash
curl -i -X POST http://127.0.0.1:8080/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title":"Study MySQL"}'
docker compose restart db
# Wait for DB readiness and check the task list again
curl -i http://127.0.0.1:8080/tasks
```

データは `mysql_data` volume に保存されます。`docker compose down` では残り、`docker compose down -v` では削除されます。

## 実務との差
学習用の `ddl-auto=update` とローカルパスワードは本番環境には使用しません。本番ではFlyway等でDB変更を管理し、Secrets Manager等で秘密情報を保護してください。Docker Composeはローカル検証用です。
