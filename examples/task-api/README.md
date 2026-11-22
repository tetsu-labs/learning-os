# Task API – Java/Spring Boot ハンズオン v0.1

Java 21 / Spring Boot 3.5.16 / Spring Data JPA / H2 / JUnit

## 学ぶ内容
Controller → Service → Repository → Entity、DTO、Bean Validation、HTTPステータス、トランザクション、永続化、テスト。

## 起動
JDK 21、Maven 3.9系を用意し、このディレクトリで実行。

```bash
mvn test
mvn spring-boot:run
```

```bash
curl -i -X POST http://localhost:8080/tasks -H 'Content-Type: application/json' -d '{"title":"Study Java"}'
curl -i http://localhost:8080/tasks
curl -i http://localhost:8080/tasks/1
curl -i -X PATCH http://localhost:8080/tasks/1/complete
curl -i -X DELETE http://localhost:8080/tasks/1
```

## 動作仕様
- POST /tasks: 201とLocation、空白や201文字以上は400
- GET /tasks: 200
- GET /tasks/{id}: 不存在404
- PATCH /tasks/{id}/complete: 完了に変更、なければ404
- DELETE /tasks/{id}: 204、なければ404
- H2は `tasks-db.mv.db` にファイル保存するため再起動後も保持される

## 演習
1. タスクのタイトル変更APIを設計する
2. ページング・ソートを追加する
3. PostgreSQLのDocker ComposeへDBを切り替える
4. GitHub Actionsで `mvn test` を自動実行する

## 制限
ローカル学習用で認証・認可は未実装。公開インターネットにそのままデプロイしないこと。
`ddl-auto=update`は開発専用。実務ではFlyway等によるマイグレーションを採用する。
この提出環境ではMavenが無いためSpring Bootのビルド・テストは未実行。
