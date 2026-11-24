# Task API 総合実践教材 v1.0-rc1

## 到達目標
Javaのコードを説明し、REST APIを実装し、SQL・Docker・CI・AWS構成・障害対応を一巡する。AWS実環境の検証は別途必要。

|章|実習|合格条件|
|---|---|---|
|1 Java|Task、DTO、List、例外を読む|各クラスの責務を説明|
|2 Spring Boot|POST/GET/PATCH/DELETE|201/200/204/400/404を確認|
|3 SQL/JPA|V1 migrationとRepository|DDLとCRUDを説明|
|4 Docker|Composeで起動|MySQL接続と永続性を確認|
|5 CI|JUnitとsmoke workflow|対象コミットの成功ログを保存|
|6 Terraform|init -backend=false、validate|検証結果とVPC構成を説明|
|7 CD|OIDC、ECR、ECSの設定を読む|権限とデプロイ順を説明|
|8 運用|DB停止・復旧演習|原因、復旧、データ保持を記録|

## 実行順
JDK21、Maven、Dockerを準備し、examples/task-apiで mvn test、docker compose up -d --build を実行する。既存DBはバックアップし、Flyway移行手順を確認する。新規の専用Compose環境を推奨。

## 演習と解答
1. 空白タイトルをPOSTすると？ → 400。Bean Validationが拒否する。
2. 存在しないIDをGETすると？ → 404。Serviceが例外を返す。
3. completeでsaveが不要な理由は？ → トランザクション内の管理対象Entityの変更をJPAが検出する。
4. DBコンテナ再作成後もデータが残る理由は？ → 名前付きvolume。down -vは削除するため注意。
5. FlywayとHibernate validateの役割は？ → 前者はスキーマ変更、後者は整合性検査。
6. OIDCの利点は？ → 長期アクセスキーを保存せず一時認証情報を取得する。
7. DBへの通信経路は？ → ECSのSGからRDSのSGへTCP3306。
8. ECSロールバックでDBも戻るか？ → 戻らない。互換性あるmigrationとバックアップが必要。
9. desired_count=0でサービス安定と表示されたら？ → API稼働の証明ではない。
10. CPUアラームがないのに障害が起きる理由は？ → CPU以外の原因やメトリクス欠損があり得る。

## 障害課題
専用ローカル環境でDBを停止し、health、アプリログ、DB状態を観測する。原因を説明してDBを再起動し、health UPと既存タスクの取得を確認する。未知の障害では仮説→観測→切り分け→復旧→再発防止を記録する。

## 関連教材
- [MySQL](mysql-compose.md)
- [運用](operations.md)
- [デプロイ](deployment.md)
- [障害対応](incident-runbook.md)
- [証跡テンプレート](evidence-template.md)

## 完了判定
全章の合格条件と証跡を満たすまで実習完了とはしない。AWS実習は料金承認、TLS、最小権限DBユーザー、状態管理を整備してから行う。

## 追加教材（順に実施）
1. [知識編](knowledge.md)
2. [演習50問](exercises-50.md)
3. [改修10問](refactoring-10.md)
4. [障害10問](troubleshooting-10.md)
5. [卒業試験](graduation-exam.md)
