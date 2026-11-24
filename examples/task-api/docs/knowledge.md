# 知識編
Java 21。以下は新規補足教材。コード断片は適切なクラス・import・変数定義の中で使用する。

## 1. 型と変数
intは整数、longはより広い整数、Stringは参照型。

```
int n = 3;
```

## 2. 条件分岐
boolean条件で処理を選択する。

```
if (n > 0) { System.out.println(n); }
```

## 3. 反復
forで範囲、拡張forで要素を走査する。

```
for (int i=0;i<3;i++) System.out.println(i);
```

## 4. メソッド
引数、戻り値、責務を明確にする。

```
static int twice(int n) { return n*2; }
```

## 5. クラス
状態と振る舞いをまとめる。

```
class Counter { private int n; void inc(){n++;} }
```

## 6. record
値を運ぶ型。参照先まで不変になるわけではない。

```
record TaskDto(long id, String title) {}
```

## 7. List
順序付き、重複可能。

```
List<String> xs = new ArrayList<>();
```

## 8. Set
重複排除。順序は実装依存。

```
Set<String> xs = new HashSet<>();
```

## 9. Map
キーから値を取得。

```
Map<String,Integer> m = new HashMap<>();
```

## 10. 例外
回復可能な場所で捕捉し、握りつぶさない。

```
throw new IllegalArgumentException("invalid");
```

## 11. Stream
filter/map/reduceで変換。

```
List.of(1,2,3).stream().filter(x -> x>1).toList();
```

## 12. Optional
値の不在を表現。

```
Optional.ofNullable(null).orElse("none");
```

## 13. HTTP
GETは取得、POSTは生成、PATCHは部分変更、DELETEは削除。

```
curl -i http://localhost:8080/tasks
```

## 14. DI
依存をコンストラクタで受け取る。

```
Controller → Service → Repository
```

## 15. JPA
Entityとテーブルを対応付ける。トランザクション内の変更を追跡する。

```
@Transactional
```

## 16. SQL
WHEREで絞り込み、JOINで関連付ける。

```
SELECT * FROM tasks WHERE completed = TRUE;
```

## 17. 索引
読み取りを高速化し得るが書き込みコストが増える。

```
CREATE INDEX idx_tasks_completed ON tasks(completed);
```

## 18. テスト
期待値と実測値を比較する。

```
assertEquals(4, 2+2);
```

## 19. Git
差分を小さく管理する。

```
git diff
```

## 20. Docker
イメージと実行中のコンテナを区別する。

```
docker compose ps
```

## 21. Terraform
宣言的構成とstateを管理する。

```
terraform validate
```

## 22. 監視
症状、ログ、メトリクス、変更履歴を照合する。

```
docker compose logs app
```
