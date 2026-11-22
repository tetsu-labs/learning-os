# Java / Spring Boot 実務最短教材 v0.1

更新: 2026-11-23 | ステータス: **学習用初版**（完成版ではありません）

## 目的
「用語を暗記する」ではなく、Java/Spring Bootで小規模なREST APIを作り、Git・Docker・Linux・AWSの基本的な運用と切り分けを説明できるようにする。CCNA向けLearning OSの本体機能とは独立した教材。

## 学習順
1. Java: 型、class、constructor、interface、List/Map/Set、例外、Optional、Stream
2. SQL: CRUD、WHERE、JOIN、INDEX、Transaction
3. Spring Boot: Controller → Service → Repository → DB、Entity/DTO、Validation
4. Git: branch、commit、diff、push、PR、review
5. Docker: image、container、volume、compose、logs
6. Linux: systemctl、journalctl、ss、curl、grep、df
7. AWS: IAM、VPC、Security Group、EC2/ECS、RDS、CloudWatch、料金
8. 総合演習: Task API

## 1. Java

**型と分岐**
```java
int stock = 3;
String title = "Java";
if (stock > 0) System.out.println(title);
```

**クラスとカプセル化**
```java
public class Task {
    private final long id;
    private final String title;
    public Task(long id, String title) {
        if (title == null || title.isBlank())
            throw new IllegalArgumentException("title required");
        this.id = id;
        this.title = title;
    }
    public long getId() { return id; }
    public String getTitle() { return title; }
}
```

**コレクションとStream**
```java
List<String> tasks = new ArrayList<>();
tasks.add("Study Java");
long count = tasks.stream().filter(s -> s.contains("Java")).count();
Map<Long, String> byId = new HashMap<>();
byId.put(1L, "Study Java");
Set<String> tags = new HashSet<>();
tags.add("study");
```

注意: `String`の値比較は`equals`、`HashMap`/`HashSet`の反復順は保証されない。 `Stream.toList()`の結果は変更不可。必要のないService interfaceを機械的に増やさない。

課題: Taskを3件登録し、タイトルに「Java」を含む件数を数える。

## 2. SQL

```sql
CREATE TABLE tasks (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  title VARCHAR(200) NOT NULL,
  completed BOOLEAN NOT NULL DEFAULT FALSE
);
INSERT INTO tasks(title) VALUES ('Study SQL');
SELECT id, title FROM tasks WHERE completed = FALSE ORDER BY id LIMIT 10;
UPDATE tasks SET completed = TRUE WHERE id = 1;
DELETE FROM tasks WHERE id = 1;
```

JOIN例（下記は`tasks.user_id`列がある拡張スキーマを前提）:
```sql
SELECT u.name, COUNT(t.id)
FROM users u LEFT JOIN tasks t ON t.user_id = u.id
GROUP BY u.id, u.name;
```

注意: UPDATE/DELETEのWHEREを確認。パラメータはPreparedStatement等で束縛する。インデックスはEXPLAINで効果を検証する。

課題: 未完了タスクの先頭10件をID昇順で取得する。

## 3. Spring Boot

標準的な流れ: HTTP → Controller → Service → Repository → DB。APIの入力・出力はDTO、DB用にはEntityを使う。

```java
public record CreateTaskRequest(@NotBlank String title) {}
public record TaskResponse(Long id, String title, boolean completed) {}

@RestController
@RequestMapping("/tasks")
class TaskController {
    private final TaskService service;
    TaskController(TaskService service) { this.service = service; }

    @GetMapping
    List<TaskResponse> all() { return service.all(); }

    @PostMapping
    ResponseEntity<TaskResponse> create(
        @Valid @RequestBody CreateTaskRequest request) {
        return ResponseEntity.status(201).body(service.create(request));
    }
}
```

上記は説明用断片で、必要なimport・Service実装・Entity・Repositoryは省略。

最低限のHTTPレスポンス: GET成功200、POST作成201、DELETE成功204、不正入力400、不存在404。公開する場合は認証・認可・HTTPSと秘密情報管理も必要。

課題: POST /tasksで空白タイトルを400として扱う。

## 4. Git / GitHub

```bash
git status
git switch -c feature/task-create
git diff
git add src/
git commit -m "Add task creation endpoint"
git push -u origin feature/task-create
```

PRに変更理由・テスト結果・未対応事項を書く。共有済みコミットの取り消しは通常`git revert`を優先。資格情報はコミットしない。

## 5. Docker

```bash
docker compose up -d --build
docker compose ps
docker compose logs --tail=100 app
docker compose down
```

Image=実行テンプレート、Container=実行中の実体、Volume=永続データ。Composeの`depends_on`だけではDBの準備完了は保証されない。接続再試行/healthcheckを考慮。永続データを消したくないとき`docker compose down -v`は避ける。

## 6. Linux

```bash
pwd; ls -la
grep -n ERROR app.log
ps aux | grep java
df -h
systemctl status nginx
journalctl -u nginx --since "30 min ago"
ss -lntp
curl -i http://127.0.0.1:8080/tasks
```

障害調査では「症状・発生時刻・影響範囲→状態→ログ→通信→原因→復旧→再発防止」を記録する。

## 7. AWS

- IAM: 最小権限・MFA
- VPC/Subnet/Route Table: ネットワーク設計
- Security Group: 状態保持型の通信許可
- EC2/ECS: アプリ実行
- RDS: マネージドRDB
- CloudWatch: メトリクス/ログ/アラーム
- CloudTrail: API操作履歴の確認
- Cost: NAT Gateway、ALB、RDS等の継続課金を確認。予算を設定して不要リソースを削除。

推奨順: まずローカルDockerで完結させてからAWSへ。

## 8. Task API総合課題

| API | 期待する動作 |
| --- | --- |
| POST /tasks | タイトルを登録して201 |
| GET /tasks | 一覧を取得して200 |
| GET /tasks/{id} | ID取得、なければ404 |
| PATCH /tasks/{id}/complete | 完了状態に変更 |
| DELETE /tasks/{id} | 削除して204 |

**最低合格条件:** 空白タイトルが400、存在しないIDが404、DB再起動後も保存、登録成功テスト・異常系テストの証跡が残る。

## 9. 自己テスト（15問）
1. ListとSetの違いは？
2. Stringの比較でequalsを使う理由は？
3. Optionalの目的は？
4. ControllerとServiceの責務は？
5. DTOとEntityを分ける理由は？
6. WHEREなしUPDATEの危険性は？
7. INNER JOINとLEFT JOINの違いは？
8. @Transactionalの目的は？
9. git statusとgit diffの違いは？
10. Docker Volumeの目的は？
11. depends_onだけでDB起動準備は保証できる？
12. systemctlとjournalctlは何を確認する？
13. Security Groupは何を制御する？
14. CloudWatchとCloudTrailの違いは？
15. POSTの入力不正は通常何番か？

<details><summary>解答</summary>

1. Listは順序あり重複可、Setは重複不可。2. ==は参照比較、equalsは値の等価性比較。3. 値なしの可能性を明示。4. HTTP入出力と業務ロジック。5. 公開契約と永続化実装の分離。6. 全件更新の危険。7. 一致行のみ/左側全行。8. 複数処理の一貫性。9. 状態/差分。10. データ永続化。11. できない。12. サービス状態/ログ。13. リソース通信の許可。14. 監視/監査。15. 400。

</details>

## 10. 学習チェック
- [ ] Javaクラス/コレクション/例外を自力で説明
- [ ] SQL CRUD/JOINを自力で記述
- [ ] Task APIのController/Service/Repositoryを実装
- [ ] 正常系/異常系をテスト
- [ ] Gitのfeature branchとPR
- [ ] Docker ComposeでDB永続化
- [ ] Linuxでログとポート調査
- [ ] AWSの権限/ネットワーク/料金を説明

**初版の制限:** 本書は要点・課題の初稿。コード断片はすべてを結合して実行確認したものではない。完成アプリや400ページ版の完成を意味しない。
