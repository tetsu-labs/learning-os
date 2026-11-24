# 演習50問
Java断片は java.util.* をimportしたJShell等で確認。1–30は式の結果または例外名、31–35は実装、36–40はSQL、41–45はMockMvc期待値、46–50はコマンドを書く。解答は別節。

## 整数・条件
1. 2+3
2. 7/2
3. 7%2
4. 3>2
5. true && false
## 文字列
6. "abc".length()
7. "abc".substring(1)
8. "a".equals("a")
9. "  x ".strip()
10. "abc".contains("d")
## List
11. List.of(1,2,3).size()
12. List.of(1,2,3).get(1)
13. List.of(1,2).contains(3)
14. List.of(1,2).isEmpty()
15. List.of(1,2,3).indexOf(3)
## Set・Map
16. new HashSet<>(List.of(1,1,2)).size()
17. Map.of("a",1).get("a")
18. Map.of("a",1).getOrDefault("b",0)
19. Map.of("a",1).containsKey("b")
20. Set.of(1,2).contains(2)
## Stream
21. List.of(1,2,3).stream().count()
22. List.of(1,2,3).stream().filter(x->x>1).count()
23. List.of(1,2).stream().map(x->x*2).toList()
24. List.of(1,2,3).stream().reduce(0,Integer::sum)
25. List.of(3,1,2).stream().sorted().toList()
## Optional・例外
26. Optional.empty().orElse("x")
27. Optional.of("a").isPresent()
28. Integer.parseInt("12")
29. Integer.parseInt("x")
30. List.of(1).get(2)
## 実装
31. 整数nの偶数判定式
32. List<Integer> xsの合計式
33. String sがnullまたは空白の判定
34. Map<String,Integer> mでキーkの回数を加算
35. List<String> xsから空白を除外
## SQL
36. 全タスク取得
37. 未完了のみ取得
38. id=1のタイトル取得
39. 件数集計
40. 完了済み件数集計
## HTTPテスト
41. POST成功のMockMvc期待値
42. GET不存在の期待値
43. 空白POSTの期待値
44. DELETE成功の期待値
45. health JSONのstatus期待値
## 運用コマンド
46. Mavenテスト
47. Compose状態
48. アプリログ末尾100行
49. Terraform構文検証
50. Git未コミット差分

# 解答
## 整数・条件
1. `5`
2. `3`
3. `1`
4. `true`
5. `false`
## 文字列
6. `3`
7. `"bc"`
8. `true`
9. `"x"`
10. `false`
## List
11. `3`
12. `2`
13. `false`
14. `false`
15. `2`
## Set・Map
16. `2`
17. `1`
18. `0`
19. `false`
20. `true`
## Stream
21. `3`
22. `2`
23. `[2, 4]`
24. `6`
25. `[1, 2, 3]`
## Optional・例外
26. `"x"`
27. `true`
28. `12`
29. `NumberFormatException`
30. `IndexOutOfBoundsException`
## 実装
31. `n % 2 == 0`
32. `xs.stream().mapToInt(Integer::intValue).sum()`
33. `s == null || s.isBlank()`
34. `m.merge(k, 1, Integer::sum);`
35. `xs.stream().filter(s -> !s.isBlank()).toList()`
## SQL
36. `SELECT * FROM tasks;`
37. `SELECT * FROM tasks WHERE completed = FALSE;`
38. `SELECT title FROM tasks WHERE id=1;`
39. `SELECT COUNT(*) FROM tasks;`
40. `SELECT COUNT(*) FROM tasks WHERE completed=TRUE;`
## HTTPテスト
41. `andExpect(status().isCreated())`
42. `andExpect(status().isNotFound())`
43. `andExpect(status().isBadRequest())`
44. `andExpect(status().isNoContent())`
45. `andExpect(jsonPath("$.status").value("UP"))`
## 運用コマンド
46. `mvn test`
47. `docker compose ps`
48. `docker compose logs --tail=100 app`
49. `terraform validate`
50. `git diff`
