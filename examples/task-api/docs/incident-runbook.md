# 障害対応実習 v0.6

## 初動
時刻(UTC)、影響範囲、変更履歴、期待するタスク定義を記録。読み取り専用調査から開始。
```bash
aws ecs describe-services --cluster task-api-lab --services task-api-lab --region ap-northeast-1
aws logs tail /task-api/lab --since 30m --region ap-northeast-1
aws rds describe-db-instances --db-instance-identifier task-api-lab --region ap-northeast-1
```
## 障害パターン
- 起動失敗: stoppedReason、ECRタグ、実行ロール、Secret権限。
- DB接続失敗: RDS状態、DNS、SG TCP3306、認証、TLS。
- 高CPU/メモリ: CloudWatch、負荷、OOM終了理由。
- ディスク不足: RDS FreeStorageSpace、容量の見直し。
## 復旧
ECS circuit breakerは過去の成功済みデプロイが存在する場合に自動復旧を試みる。初回は復旧先がない場合がある。手動復旧は確認済みタスク定義ARNを使い、承認後に update-service --task-definition を実行する。DB変更は自動で戻らない。
## 証跡
変更前後のタスク定義、サービスイベント、ログ、health、CRUD、復旧時間を記録。
## ローカル演習（専用Compose環境のみ）
docker compose stop db → healthとログを確認 → docker compose start db → UPと既存データを確認。データ削除は禁止。
## 制限
SNSメールは購読確認が必要。desired_count=0ではECSメトリクス欠損が正常。80%と2GiBは仮の学習閾値。AWS実行未検証。アラーム等は課金対象になり得る。
