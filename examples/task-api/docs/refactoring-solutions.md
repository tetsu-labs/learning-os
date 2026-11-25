# 改修課題の模範設計（未実行）
1. Entityにrename(String)、Serviceの@Transactional内でfindById→rename、Controllerに@NotBlank @Size(max=200)のDTOを追加。404は既存方式を再利用。
2. RepositoryにfindByCompleted(boolean)。Controllerの任意BooleanがnullならfindAll、それ以外は検索。
3. page>=0、1<=size<=100を検証しPageRequest.of(page,size)。不正値400。
4. sortをid/titleのみに制限しSort.by(direction,sort)。同値時idで安定化。
5. H2/MySQL両方にV2: ALTER TABLE tasks ADD COLUMN due_date DATE; EntityにLocalDate、DTOに期限を追加。旧行はnull。
6. 重複の定義をタイトル完全一致と仮定。DB照合順序の差を検討しunique制約を追加。既存重複を先に検査し、制約違反のみ409へ変換。
7. @RestControllerAdviceで入力エラーと不存在をProblemDetailに統一。内部例外の詳細は公開しない。
8. Spring Securityを追加し認証必須。学習用HTTP Basicはローカル限定、公開時TLS必須。CSRFは認証方式に応じて設計。
9. ownerを認証主体から決定し、findByIdAndOwnerで取得・更新・削除を制限。リクエストのownerを信用しない。既存行の移行を設計。
10. 空白タイトルなどの回帰テストをMockMvcで追加し、変更前に失敗、修正後に成功するログを保存。
各案は実装の指針であり、完全なコンパイル済み解答ではない。
