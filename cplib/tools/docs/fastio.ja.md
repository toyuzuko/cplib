<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools.fastio

[English](fastio.md)

[パッケージガイド](../README.ja.md) · [ソース](../fastio.py)

[`FastIO`](#fastio)

## `FastIO`

[メソッド](#fastio-メソッド) · [ソース](../fastio.py#L8)

PyPy で動く競技プログラミング用のバッファ付き入出力。

クラスメソッド間で、ファイル記述子 0 からの入力とファイル記述子 1 への UTF-8 出力を共有します。標準入力を独自にバッファリングするほかの読み取り処理と併用しないでください。値が 32 以下のバイトを区切り文字として扱います。文字列は ASCII に限ります。トークン直後の区切り文字は未読のまま残るため、続けて `read_line()` を呼ぶと同じ行の残りが返ります。入出力のファイル記述子はブロッキングモードで使ってください。このクラスはスレッドセーフではありません。

```python
class FastIO
```

<details><summary>問題の解答例 (461)</summary>

- [AOJ · ALDS1_10_A](../../../test/aoj/ALDS1_10_A.test.py)
- [AOJ · ALDS1_10_B](../../../test/aoj/ALDS1_10_B.test.py)
- [AOJ · ALDS1_10_C.bitset](../../../test/aoj/ALDS1_10_C.bitset.test.py)
- [AOJ · ALDS1_10_C.restore](../../../test/aoj/ALDS1_10_C.restore.test.py)
- [AOJ · ALDS1_10_C](../../../test/aoj/ALDS1_10_C.test.py)
- [AOJ · ALDS1_10_D](../../../test/aoj/ALDS1_10_D.test.py)
- [AOJ · ALDS1_11_A](../../../test/aoj/ALDS1_11_A.test.py)
- [AOJ · ALDS1_11_B](../../../test/aoj/ALDS1_11_B.test.py)
- [AOJ · ALDS1_11_C](../../../test/aoj/ALDS1_11_C.test.py)
- [AOJ · ALDS1_11_D](../../../test/aoj/ALDS1_11_D.test.py)
- [AOJ · ALDS1_12_A](../../../test/aoj/ALDS1_12_A.test.py)
- [AOJ · ALDS1_12_B](../../../test/aoj/ALDS1_12_B.test.py)
- [AOJ · ALDS1_12_C](../../../test/aoj/ALDS1_12_C.test.py)
- [AOJ · ALDS1_13_A](../../../test/aoj/ALDS1_13_A.test.py)
- [AOJ · ALDS1_13_B](../../../test/aoj/ALDS1_13_B.test.py)
- [AOJ · ALDS1_13_C](../../../test/aoj/ALDS1_13_C.test.py)
- [AOJ · ALDS1_14_A.bitap](../../../test/aoj/ALDS1_14_A.bitap.test.py)
- [AOJ · ALDS1_14_A](../../../test/aoj/ALDS1_14_A.test.py)
- [AOJ · ALDS1_14_B.automaton](../../../test/aoj/ALDS1_14_B.automaton.test.py)
- [AOJ · ALDS1_14_B.kmp](../../../test/aoj/ALDS1_14_B.kmp.test.py)
- [AOJ · ALDS1_14_B](../../../test/aoj/ALDS1_14_B.test.py)
- [AOJ · ALDS1_14_C](../../../test/aoj/ALDS1_14_C.test.py)
- [AOJ · ALDS1_14_D](../../../test/aoj/ALDS1_14_D.test.py)
- [AOJ · ALDS1_15_A](../../../test/aoj/ALDS1_15_A.test.py)
- [AOJ · ALDS1_15_B](../../../test/aoj/ALDS1_15_B.test.py)
- [AOJ · ALDS1_15_C](../../../test/aoj/ALDS1_15_C.test.py)
- [AOJ · ALDS1_15_D](../../../test/aoj/ALDS1_15_D.test.py)
- [AOJ · ALDS1_1_A](../../../test/aoj/ALDS1_1_A.test.py)
- [AOJ · ALDS1_1_B](../../../test/aoj/ALDS1_1_B.test.py)
- [AOJ · ALDS1_1_C](../../../test/aoj/ALDS1_1_C.test.py)
- [AOJ · ALDS1_1_D](../../../test/aoj/ALDS1_1_D.test.py)
- [AOJ · ALDS1_2_A](../../../test/aoj/ALDS1_2_A.test.py)
- [AOJ · ALDS1_2_B](../../../test/aoj/ALDS1_2_B.test.py)
- [AOJ · ALDS1_2_C](../../../test/aoj/ALDS1_2_C.test.py)
- [AOJ · ALDS1_2_D](../../../test/aoj/ALDS1_2_D.test.py)
- [AOJ · ALDS1_3_A](../../../test/aoj/ALDS1_3_A.test.py)
- [AOJ · ALDS1_3_B](../../../test/aoj/ALDS1_3_B.test.py)
- [AOJ · ALDS1_3_C](../../../test/aoj/ALDS1_3_C.test.py)
- [AOJ · ALDS1_3_D](../../../test/aoj/ALDS1_3_D.test.py)
- [AOJ · ALDS1_4_A](../../../test/aoj/ALDS1_4_A.test.py)
- [AOJ · ALDS1_4_B](../../../test/aoj/ALDS1_4_B.test.py)
- [AOJ · ALDS1_4_C](../../../test/aoj/ALDS1_4_C.test.py)
- [AOJ · ALDS1_4_D](../../../test/aoj/ALDS1_4_D.test.py)
- [AOJ · ALDS1_5_A](../../../test/aoj/ALDS1_5_A.test.py)
- [AOJ · ALDS1_5_B](../../../test/aoj/ALDS1_5_B.test.py)
- [AOJ · ALDS1_5_C](../../../test/aoj/ALDS1_5_C.test.py)
- [AOJ · ALDS1_5_D](../../../test/aoj/ALDS1_5_D.test.py)
- [AOJ · ALDS1_6_A](../../../test/aoj/ALDS1_6_A.test.py)
- [AOJ · ALDS1_6_B](../../../test/aoj/ALDS1_6_B.test.py)
- [AOJ · ALDS1_6_C](../../../test/aoj/ALDS1_6_C.test.py)
- [AOJ · ALDS1_6_D](../../../test/aoj/ALDS1_6_D.test.py)
- [AOJ · ALDS1_7_A](../../../test/aoj/ALDS1_7_A.test.py)
- [AOJ · ALDS1_7_B](../../../test/aoj/ALDS1_7_B.test.py)
- [AOJ · ALDS1_7_C](../../../test/aoj/ALDS1_7_C.test.py)
- [AOJ · ALDS1_7_D](../../../test/aoj/ALDS1_7_D.test.py)
- [AOJ · ALDS1_8_A](../../../test/aoj/ALDS1_8_A.test.py)
- [AOJ · ALDS1_8_B](../../../test/aoj/ALDS1_8_B.test.py)
- [AOJ · ALDS1_8_C](../../../test/aoj/ALDS1_8_C.test.py)
- [AOJ · ALDS1_8_D](../../../test/aoj/ALDS1_8_D.test.py)
- [AOJ · ALDS1_9_A](../../../test/aoj/ALDS1_9_A.test.py)
- [AOJ · ALDS1_9_B](../../../test/aoj/ALDS1_9_B.test.py)
- [AOJ · ALDS1_9_C](../../../test/aoj/ALDS1_9_C.test.py)
- [AOJ · ALDS1_9_D](../../../test/aoj/ALDS1_9_D.test.py)
- [AOJ · CGL_1_A](../../../test/aoj/CGL_1_A.test.py)
- [AOJ · CGL_1_B](../../../test/aoj/CGL_1_B.test.py)
- [AOJ · CGL_1_C](../../../test/aoj/CGL_1_C.test.py)
- [AOJ · CGL_2_A](../../../test/aoj/CGL_2_A.test.py)
- [AOJ · CGL_2_B](../../../test/aoj/CGL_2_B.test.py)
- [AOJ · CGL_2_C](../../../test/aoj/CGL_2_C.test.py)
- [AOJ · CGL_2_D](../../../test/aoj/CGL_2_D.test.py)
- [AOJ · CGL_3_A](../../../test/aoj/CGL_3_A.test.py)
- [AOJ · CGL_3_B](../../../test/aoj/CGL_3_B.test.py)
- [AOJ · CGL_3_C](../../../test/aoj/CGL_3_C.test.py)
- [AOJ · CGL_4_A](../../../test/aoj/CGL_4_A.test.py)
- [AOJ · CGL_4_B](../../../test/aoj/CGL_4_B.test.py)
- [AOJ · CGL_4_C.half_plane](../../../test/aoj/CGL_4_C.half_plane.test.py)
- [AOJ · CGL_4_C](../../../test/aoj/CGL_4_C.test.py)
- [AOJ · CGL_5_A](../../../test/aoj/CGL_5_A.test.py)
- [AOJ · CGL_5_B](../../../test/aoj/CGL_5_B.test.py)
- [AOJ · CGL_6_A](../../../test/aoj/CGL_6_A.test.py)
- [AOJ · CGL_7_A](../../../test/aoj/CGL_7_A.test.py)
- [AOJ · CGL_7_B](../../../test/aoj/CGL_7_B.test.py)
- [AOJ · CGL_7_C](../../../test/aoj/CGL_7_C.test.py)
- [AOJ · CGL_7_D](../../../test/aoj/CGL_7_D.test.py)
- [AOJ · CGL_7_E](../../../test/aoj/CGL_7_E.test.py)
- [AOJ · CGL_7_F](../../../test/aoj/CGL_7_F.test.py)
- [AOJ · CGL_7_G](../../../test/aoj/CGL_7_G.test.py)
- [AOJ · CGL_7_H](../../../test/aoj/CGL_7_H.test.py)
- [AOJ · CGL_7_I.union](../../../test/aoj/CGL_7_I.union.test.py)
- [AOJ · CGL_7_I](../../../test/aoj/CGL_7_I.test.py)
- [AOJ · DPL_1_A](../../../test/aoj/DPL_1_A.test.py)
- [AOJ · DPL_1_B](../../../test/aoj/DPL_1_B.test.py)
- [AOJ · DPL_1_C](../../../test/aoj/DPL_1_C.test.py)
- [AOJ · DPL_1_D](../../../test/aoj/DPL_1_D.test.py)
- [AOJ · DPL_1_E](../../../test/aoj/DPL_1_E.test.py)
- [AOJ · DPL_1_F](../../../test/aoj/DPL_1_F.test.py)
- [AOJ · DPL_1_G](../../../test/aoj/DPL_1_G.test.py)
- [AOJ · DPL_1_H](../../../test/aoj/DPL_1_H.test.py)
- [AOJ · DPL_1_I](../../../test/aoj/DPL_1_I.test.py)
- [AOJ · DPL_2_A](../../../test/aoj/DPL_2_A.test.py)
- [AOJ · DPL_2_B](../../../test/aoj/DPL_2_B.test.py)
- [AOJ · DPL_2_C](../../../test/aoj/DPL_2_C.test.py)
- [AOJ · DPL_3_A](../../../test/aoj/DPL_3_A.test.py)
- [AOJ · DPL_3_B](../../../test/aoj/DPL_3_B.test.py)
- [AOJ · DPL_3_C](../../../test/aoj/DPL_3_C.test.py)
- [AOJ · DPL_4_A](../../../test/aoj/DPL_4_A.test.py)
- [AOJ · DPL_4_B](../../../test/aoj/DPL_4_B.test.py)
- [AOJ · DPL_5_A](../../../test/aoj/DPL_5_A.test.py)
- [AOJ · DPL_5_B](../../../test/aoj/DPL_5_B.test.py)
- [AOJ · DPL_5_C](../../../test/aoj/DPL_5_C.test.py)
- [AOJ · DPL_5_D](../../../test/aoj/DPL_5_D.test.py)
- [AOJ · DPL_5_E](../../../test/aoj/DPL_5_E.test.py)
- [AOJ · DPL_5_F](../../../test/aoj/DPL_5_F.test.py)
- [AOJ · DPL_5_G](../../../test/aoj/DPL_5_G.test.py)
- [AOJ · DPL_5_H](../../../test/aoj/DPL_5_H.test.py)
- [AOJ · DPL_5_I](../../../test/aoj/DPL_5_I.test.py)
- [AOJ · DPL_5_J](../../../test/aoj/DPL_5_J.test.py)
- [AOJ · DPL_5_K](../../../test/aoj/DPL_5_K.test.py)
- [AOJ · DPL_5_L](../../../test/aoj/DPL_5_L.test.py)
- [AOJ · DSL_1_B](../../../test/aoj/DSL_1_B.test.py)
- [AOJ · DSL_2_A](../../../test/aoj/DSL_2_A.test.py)
- [AOJ · DSL_2_B](../../../test/aoj/DSL_2_B.test.py)
- [AOJ · DSL_2_C](../../../test/aoj/DSL_2_C.test.py)
- [AOJ · DSL_2_D](../../../test/aoj/DSL_2_D.test.py)
- [AOJ · DSL_2_E](../../../test/aoj/DSL_2_E.test.py)
- [AOJ · DSL_2_F](../../../test/aoj/DSL_2_F.test.py)
- [AOJ · DSL_2_G](../../../test/aoj/DSL_2_G.test.py)
- [AOJ · DSL_2_H](../../../test/aoj/DSL_2_H.test.py)
- [AOJ · DSL_2_I](../../../test/aoj/DSL_2_I.test.py)
- [AOJ · DSL_3_A](../../../test/aoj/DSL_3_A.test.py)
- [AOJ · DSL_3_B](../../../test/aoj/DSL_3_B.test.py)
- [AOJ · DSL_3_C](../../../test/aoj/DSL_3_C.test.py)
- [AOJ · DSL_3_D.sliding_minimum](../../../test/aoj/DSL_3_D.sliding_minimum.test.py)
- [AOJ · DSL_3_D](../../../test/aoj/DSL_3_D.test.py)
- [AOJ · DSL_4_A](../../../test/aoj/DSL_4_A.test.py)
- [AOJ · DSL_5_A](../../../test/aoj/DSL_5_A.test.py)
- [AOJ · DSL_5_B](../../../test/aoj/DSL_5_B.test.py)
- [AOJ · GRL_1_A](../../../test/aoj/GRL_1_A.test.py)
- [AOJ · GRL_1_B](../../../test/aoj/GRL_1_B.test.py)
- [AOJ · GRL_1_C.report_and_run](../../../test/aoj/GRL_1_C.report_and_run.test.py)
- [AOJ · GRL_1_C](../../../test/aoj/GRL_1_C.test.py)
- [AOJ · GRL_2_A](../../../test/aoj/GRL_2_A.test.py)
- [AOJ · GRL_2_B](../../../test/aoj/GRL_2_B.test.py)
- [AOJ · GRL_3_A](../../../test/aoj/GRL_3_A.test.py)
- [AOJ · GRL_3_B](../../../test/aoj/GRL_3_B.test.py)
- [AOJ · GRL_3_C.csr](../../../test/aoj/GRL_3_C.csr.test.py)
- [AOJ · GRL_3_C](../../../test/aoj/GRL_3_C.test.py)
- [AOJ · GRL_4_A](../../../test/aoj/GRL_4_A.test.py)
- [AOJ · GRL_4_B](../../../test/aoj/GRL_4_B.test.py)
- [AOJ · GRL_5_A](../../../test/aoj/GRL_5_A.test.py)
- [AOJ · GRL_5_B](../../../test/aoj/GRL_5_B.test.py)
- [AOJ · GRL_5_C](../../../test/aoj/GRL_5_C.test.py)
- [AOJ · GRL_5_D](../../../test/aoj/GRL_5_D.test.py)
- [AOJ · GRL_5_E](../../../test/aoj/GRL_5_E.test.py)
- [AOJ · GRL_6_A](../../../test/aoj/GRL_6_A.test.py)
- [AOJ · GRL_6_B](../../../test/aoj/GRL_6_B.test.py)
- [AOJ · GRL_7_A](../../../test/aoj/GRL_7_A.test.py)
- [AOJ · ITP1_10_A](../../../test/aoj/ITP1_10_A.test.py)
- [AOJ · ITP1_10_B](../../../test/aoj/ITP1_10_B.test.py)
- [AOJ · ITP1_10_C](../../../test/aoj/ITP1_10_C.test.py)
- [AOJ · ITP1_10_D](../../../test/aoj/ITP1_10_D.test.py)
- [AOJ · ITP1_11_A](../../../test/aoj/ITP1_11_A.test.py)
- [AOJ · ITP1_11_B](../../../test/aoj/ITP1_11_B.test.py)
- [AOJ · ITP1_11_C](../../../test/aoj/ITP1_11_C.test.py)
- [AOJ · ITP1_11_D](../../../test/aoj/ITP1_11_D.test.py)
- [AOJ · ITP1_1_A](../../../test/aoj/ITP1_1_A.test.py)
- [AOJ · ITP1_1_B](../../../test/aoj/ITP1_1_B.test.py)
- [AOJ · ITP1_1_C](../../../test/aoj/ITP1_1_C.test.py)
- [AOJ · ITP1_1_D](../../../test/aoj/ITP1_1_D.test.py)
- [AOJ · ITP1_2_A](../../../test/aoj/ITP1_2_A.test.py)
- [AOJ · ITP1_2_B](../../../test/aoj/ITP1_2_B.test.py)
- [AOJ · ITP1_2_C](../../../test/aoj/ITP1_2_C.test.py)
- [AOJ · ITP1_2_D](../../../test/aoj/ITP1_2_D.test.py)
- [AOJ · ITP1_3_A](../../../test/aoj/ITP1_3_A.test.py)
- [AOJ · ITP1_3_B](../../../test/aoj/ITP1_3_B.test.py)
- [AOJ · ITP1_3_C](../../../test/aoj/ITP1_3_C.test.py)
- [AOJ · ITP1_3_D](../../../test/aoj/ITP1_3_D.test.py)
- [AOJ · ITP1_4_A](../../../test/aoj/ITP1_4_A.test.py)
- [AOJ · ITP1_4_B](../../../test/aoj/ITP1_4_B.test.py)
- [AOJ · ITP1_4_C](../../../test/aoj/ITP1_4_C.test.py)
- [AOJ · ITP1_4_D](../../../test/aoj/ITP1_4_D.test.py)
- [AOJ · ITP1_5_A](../../../test/aoj/ITP1_5_A.test.py)
- [AOJ · ITP1_5_B](../../../test/aoj/ITP1_5_B.test.py)
- [AOJ · ITP1_5_C](../../../test/aoj/ITP1_5_C.test.py)
- [AOJ · ITP1_5_D](../../../test/aoj/ITP1_5_D.test.py)
- [AOJ · ITP1_6_A](../../../test/aoj/ITP1_6_A.test.py)
- [AOJ · ITP1_6_B](../../../test/aoj/ITP1_6_B.test.py)
- [AOJ · ITP1_6_C](../../../test/aoj/ITP1_6_C.test.py)
- [AOJ · ITP1_6_D](../../../test/aoj/ITP1_6_D.test.py)
- [AOJ · ITP1_7_A](../../../test/aoj/ITP1_7_A.test.py)
- [AOJ · ITP1_7_B](../../../test/aoj/ITP1_7_B.test.py)
- [AOJ · ITP1_7_C](../../../test/aoj/ITP1_7_C.test.py)
- [AOJ · ITP1_7_D](../../../test/aoj/ITP1_7_D.test.py)
- [AOJ · ITP1_8_B](../../../test/aoj/ITP1_8_B.test.py)
- [AOJ · ITP1_8_D](../../../test/aoj/ITP1_8_D.test.py)
- [AOJ · ITP1_9_A](../../../test/aoj/ITP1_9_A.test.py)
- [AOJ · ITP1_9_B](../../../test/aoj/ITP1_9_B.test.py)
- [AOJ · ITP1_9_C](../../../test/aoj/ITP1_9_C.test.py)
- [AOJ · ITP1_9_D](../../../test/aoj/ITP1_9_D.test.py)
- [AOJ · ITP2_10_A](../../../test/aoj/ITP2_10_A.test.py)
- [AOJ · ITP2_10_B](../../../test/aoj/ITP2_10_B.test.py)
- [AOJ · ITP2_10_C](../../../test/aoj/ITP2_10_C.test.py)
- [AOJ · ITP2_10_D](../../../test/aoj/ITP2_10_D.test.py)
- [AOJ · ITP2_11_A](../../../test/aoj/ITP2_11_A.test.py)
- [AOJ · ITP2_11_B](../../../test/aoj/ITP2_11_B.test.py)
- [AOJ · ITP2_11_C](../../../test/aoj/ITP2_11_C.test.py)
- [AOJ · ITP2_11_D](../../../test/aoj/ITP2_11_D.test.py)
- [AOJ · ITP2_1_A](../../../test/aoj/ITP2_1_A.test.py)
- [AOJ · ITP2_1_B](../../../test/aoj/ITP2_1_B.test.py)
- [AOJ · ITP2_1_C](../../../test/aoj/ITP2_1_C.test.py)
- [AOJ · ITP2_1_D](../../../test/aoj/ITP2_1_D.test.py)
- [AOJ · ITP2_2_A](../../../test/aoj/ITP2_2_A.test.py)
- [AOJ · ITP2_2_B](../../../test/aoj/ITP2_2_B.test.py)
- [AOJ · ITP2_2_C](../../../test/aoj/ITP2_2_C.test.py)
- [AOJ · ITP2_2_D](../../../test/aoj/ITP2_2_D.test.py)
- [AOJ · ITP2_3_A](../../../test/aoj/ITP2_3_A.test.py)
- [AOJ · ITP2_3_B](../../../test/aoj/ITP2_3_B.test.py)
- [AOJ · ITP2_3_C](../../../test/aoj/ITP2_3_C.test.py)
- [AOJ · ITP2_3_D](../../../test/aoj/ITP2_3_D.test.py)
- [AOJ · ITP2_4_A](../../../test/aoj/ITP2_4_A.test.py)
- [AOJ · ITP2_4_B](../../../test/aoj/ITP2_4_B.test.py)
- [AOJ · ITP2_4_C](../../../test/aoj/ITP2_4_C.test.py)
- [AOJ · ITP2_4_D](../../../test/aoj/ITP2_4_D.test.py)
- [AOJ · ITP2_5_A](../../../test/aoj/ITP2_5_A.test.py)
- [AOJ · ITP2_5_B](../../../test/aoj/ITP2_5_B.test.py)
- [AOJ · ITP2_5_C](../../../test/aoj/ITP2_5_C.test.py)
- [AOJ · ITP2_5_D](../../../test/aoj/ITP2_5_D.test.py)
- [AOJ · ITP2_6_A](../../../test/aoj/ITP2_6_A.test.py)
- [AOJ · ITP2_6_B](../../../test/aoj/ITP2_6_B.test.py)
- [AOJ · ITP2_6_C](../../../test/aoj/ITP2_6_C.test.py)
- [AOJ · ITP2_6_D](../../../test/aoj/ITP2_6_D.test.py)
- [AOJ · ITP2_7_A](../../../test/aoj/ITP2_7_A.test.py)
- [AOJ · ITP2_7_B](../../../test/aoj/ITP2_7_B.test.py)
- [AOJ · ITP2_7_C](../../../test/aoj/ITP2_7_C.test.py)
- [AOJ · ITP2_7_D](../../../test/aoj/ITP2_7_D.test.py)
- [AOJ · ITP2_8_A](../../../test/aoj/ITP2_8_A.test.py)
- [AOJ · ITP2_8_B](../../../test/aoj/ITP2_8_B.test.py)
- [AOJ · ITP2_8_C](../../../test/aoj/ITP2_8_C.test.py)
- [AOJ · ITP2_8_D](../../../test/aoj/ITP2_8_D.test.py)
- [AOJ · ITP2_9_A](../../../test/aoj/ITP2_9_A.test.py)
- [AOJ · ITP2_9_B](../../../test/aoj/ITP2_9_B.test.py)
- [AOJ · ITP2_9_C](../../../test/aoj/ITP2_9_C.test.py)
- [AOJ · ITP2_9_D](../../../test/aoj/ITP2_9_D.test.py)
- [AOJ · NTL_1_A](../../../test/aoj/NTL_1_A.test.py)
- [AOJ · NTL_1_B](../../../test/aoj/NTL_1_B.test.py)
- [AOJ · NTL_1_C](../../../test/aoj/NTL_1_C.test.py)
- [AOJ · NTL_1_D](../../../test/aoj/NTL_1_D.test.py)
- [AOJ · NTL_1_E](../../../test/aoj/NTL_1_E.test.py)
- [AOJ · NTL_2_A](../../../test/aoj/NTL_2_A.test.py)
- [AOJ · NTL_2_B](../../../test/aoj/NTL_2_B.test.py)
- [AOJ · NTL_2_C](../../../test/aoj/NTL_2_C.test.py)
- [AOJ · NTL_2_D](../../../test/aoj/NTL_2_D.test.py)
- [AOJ · NTL_2_E](../../../test/aoj/NTL_2_E.test.py)
- [AOJ · NTL_2_F](../../../test/aoj/NTL_2_F.test.py)
- [AOJ · disjoint_set](../../../test/aoj/disjoint_set.test.py)
- [AOJ · magical_switches](../../../test/aoj/magical_switches.test.py)
- [Library Checker · addition_of_big_integers](../../../test/library_checker/addition_of_big_integers.test.py)
- [Library Checker · addition_of_hex_big_integers](../../../test/library_checker/addition_of_hex_big_integers.test.py)
- [Library Checker · adjugate_matrix](../../../test/library_checker/adjugate_matrix.test.py)
- [Library Checker · aho_corasick](../../../test/library_checker/aho_corasick.test.py)
- [Library Checker · assignment](../../../test/library_checker/assignment.test.py)
- [Library Checker · associative_array.dict](../../../test/library_checker/associative_array.dict.test.py)
- [Library Checker · biconnected_components.block_cut](../../../test/library_checker/biconnected_components.block_cut.test.py)
- [Library Checker · biconnected_components](../../../test/library_checker/biconnected_components.test.py)
- [Library Checker · binomial_coefficient](../../../test/library_checker/binomial_coefficient.test.py)
- [Library Checker · bipartitematching.dilworth](../../../test/library_checker/bipartitematching.dilworth.test.py)
- [Library Checker · bipartitematching.dinic](../../../test/library_checker/bipartitematching.dinic.test.py)
- [Library Checker · bipartitematching.hopcroft](../../../test/library_checker/bipartitematching.hopcroft.test.py)
- [Library Checker · bitwise_xor_convolution](../../../test/library_checker/bitwise_xor_convolution.test.py)
- [Library Checker · characteristic_polynomial](../../../test/library_checker/characteristic_polynomial.test.py)
- [Library Checker · chromatic_number](../../../test/library_checker/chromatic_number.test.py)
- [Library Checker · chromatic_polynomial](../../../test/library_checker/chromatic_polynomial.test.py)
- [Library Checker · closest_pair](../../../test/library_checker/closest_pair.test.py)
- [Library Checker · composition_of_formal_power_series](../../../test/library_checker/composition_of_formal_power_series.test.py)
- [Library Checker · composition_of_formal_power_series_large](../../../test/library_checker/composition_of_formal_power_series_large.test.py)
- [Library Checker · compositional_inverse_of_formal_power_series](../../../test/library_checker/compositional_inverse_of_formal_power_series.test.py)
- [Library Checker · compositional_inverse_of_formal_power_series_large](../../../test/library_checker/compositional_inverse_of_formal_power_series_large.test.py)
- [Library Checker · connected_components_of_complement_graph](../../../test/library_checker/connected_components_of_complement_graph.test.py)
- [Library Checker · consecutive_terms_of_linear_recurrent_sequence](../../../test/library_checker/consecutive_terms_of_linear_recurrent_sequence.test.py)
- [Library Checker · convex_layers](../../../test/library_checker/convex_layers.test.py)
- [Library Checker · convolution_F_2_64](../../../test/library_checker/convolution_F_2_64.test.py)
- [Library Checker · convolution_mod.middle_product](../../../test/library_checker/convolution_mod.middle_product.test.py)
- [Library Checker · convolution_mod.relaxed](../../../test/library_checker/convolution_mod.relaxed.test.py)
- [Library Checker · convolution_mod.two_dimensional](../../../test/library_checker/convolution_mod.two_dimensional.test.py)
- [Library Checker · convolution_mod](../../../test/library_checker/convolution_mod.test.py)
- [Library Checker · counting_eulerian_circuits](../../../test/library_checker/counting_eulerian_circuits.test.py)
- [Library Checker · counting_primes](../../../test/library_checker/counting_primes.test.py)
- [Library Checker · counting_squarefrees](../../../test/library_checker/counting_squarefrees.test.py)
- [Library Checker · cycle_detection](../../../test/library_checker/cycle_detection.test.py)
- [Library Checker · cycle_detection_undirected](../../../test/library_checker/cycle_detection_undirected.test.py)
- [Library Checker · deque](../../../test/library_checker/deque.test.py)
- [Library Checker · directedmst](../../../test/library_checker/directedmst.test.py)
- [Library Checker · discrete_logarithm_mod](../../../test/library_checker/discrete_logarithm_mod.test.py)
- [Library Checker · division_of_big_integers](../../../test/library_checker/division_of_big_integers.test.py)
- [Library Checker · division_of_hex_big_integers](../../../test/library_checker/division_of_hex_big_integers.test.py)
- [Library Checker · dominatortree](../../../test/library_checker/dominatortree.test.py)
- [Library Checker · double_ended_priority_queue.fenwick](../../../test/library_checker/double_ended_priority_queue.fenwick.test.py)
- [Library Checker · double_ended_priority_queue.treap](../../../test/library_checker/double_ended_priority_queue.treap.test.py)
- [Library Checker · double_ended_priority_queue](../../../test/library_checker/double_ended_priority_queue.test.py)
- [Library Checker · dynamic_graph_vertex_add_component_sum.hdlt_online_dc](../../../test/library_checker/dynamic_graph_vertex_add_component_sum.hdlt_online_dc.test.py)
- [Library Checker · dynamic_graph_vertex_add_component_sum.online_dc](../../../test/library_checker/dynamic_graph_vertex_add_component_sum.online_dc.test.py)
- [Library Checker · dynamic_graph_vertex_add_component_sum](../../../test/library_checker/dynamic_graph_vertex_add_component_sum.test.py)
- [Library Checker · dynamic_point_set_rectangle_affine_rectangle_sum](../../../test/library_checker/dynamic_point_set_rectangle_affine_rectangle_sum.test.py)
- [Library Checker · dynamic_sequence_range_affine_range_sum.avl](../../../test/library_checker/dynamic_sequence_range_affine_range_sum.avl.test.py)
- [Library Checker · dynamic_sequence_range_affine_range_sum.wbt](../../../test/library_checker/dynamic_sequence_range_affine_range_sum.wbt.test.py)
- [Library Checker · dynamic_sequence_range_affine_range_sum](../../../test/library_checker/dynamic_sequence_range_affine_range_sum.test.py)
- [Library Checker · dynamic_tree_subtree_add_subtree_sum.offline_dc](../../../test/library_checker/dynamic_tree_subtree_add_subtree_sum.offline_dc.test.py)
- [Library Checker · dynamic_tree_subtree_add_subtree_sum](../../../test/library_checker/dynamic_tree_subtree_add_subtree_sum.test.py)
- [Library Checker · dynamic_tree_vertex_add_path_sum](../../../test/library_checker/dynamic_tree_vertex_add_path_sum.test.py)
- [Library Checker · dynamic_tree_vertex_add_subtree_sum.edge_toptree](../../../test/library_checker/dynamic_tree_vertex_add_subtree_sum.edge_toptree.test.py)
- [Library Checker · dynamic_tree_vertex_add_subtree_sum.rerooting_lct](../../../test/library_checker/dynamic_tree_vertex_add_subtree_sum.rerooting_lct.test.py)
- [Library Checker · dynamic_tree_vertex_add_subtree_sum.toptree](../../../test/library_checker/dynamic_tree_vertex_add_subtree_sum.toptree.test.py)
- [Library Checker · dynamic_tree_vertex_add_subtree_sum](../../../test/library_checker/dynamic_tree_vertex_add_subtree_sum.test.py)
- [Library Checker · dynamic_tree_vertex_set_path_composite.toptree](../../../test/library_checker/dynamic_tree_vertex_set_path_composite.toptree.test.py)
- [Library Checker · dynamic_tree_vertex_set_path_composite](../../../test/library_checker/dynamic_tree_vertex_set_path_composite.test.py)
- [Library Checker · enumerate_primes](../../../test/library_checker/enumerate_primes.test.py)
- [Library Checker · euclidean_mst](../../../test/library_checker/euclidean_mst.test.py)
- [Library Checker · eulerian_trail_directed](../../../test/library_checker/eulerian_trail_directed.test.py)
- [Library Checker · eulerian_trail_undirected](../../../test/library_checker/eulerian_trail_undirected.test.py)
- [Library Checker · exp_of_formal_power_series.semi_relaxed](../../../test/library_checker/exp_of_formal_power_series.semi_relaxed.test.py)
- [Library Checker · exp_of_set_power_series](../../../test/library_checker/exp_of_set_power_series.test.py)
- [Library Checker · factorial](../../../test/library_checker/factorial.test.py)
- [Library Checker · factorize](../../../test/library_checker/factorize.test.py)
- [Library Checker · frequency_table_of_tree_distance](../../../test/library_checker/frequency_table_of_tree_distance.test.py)
- [Library Checker · furthest_pair](../../../test/library_checker/furthest_pair.test.py)
- [Library Checker · gcd_of_gaussian_integers](../../../test/library_checker/gcd_of_gaussian_integers.test.py)
- [Library Checker · general_matching](../../../test/library_checker/general_matching.test.py)
- [Library Checker · general_weighted_matching](../../../test/library_checker/general_weighted_matching.test.py)
- [Library Checker · hafnian_of_matrix](../../../test/library_checker/hafnian_of_matrix.test.py)
- [Library Checker · inv_of_formal_power_series.relaxed](../../../test/library_checker/inv_of_formal_power_series.relaxed.test.py)
- [Library Checker · inv_of_formal_power_series](../../../test/library_checker/inv_of_formal_power_series.test.py)
- [Library Checker · inv_of_polynomials](../../../test/library_checker/inv_of_polynomials.test.py)
- [Library Checker · inverse_matrix](../../../test/library_checker/inverse_matrix.test.py)
- [Library Checker · inverse_matrix_mod_2](../../../test/library_checker/inverse_matrix_mod_2.test.py)
- [Library Checker · k_shortest_walk](../../../test/library_checker/k_shortest_walk.test.py)
- [Library Checker · kth_root_mod](../../../test/library_checker/kth_root_mod.test.py)
- [Library Checker · lca.linear](../../../test/library_checker/lca.linear.test.py)
- [Library Checker · lca.sparse](../../../test/library_checker/lca.sparse.test.py)
- [Library Checker · lca](../../../test/library_checker/lca.test.py)
- [Library Checker · line_add_get_min](../../../test/library_checker/line_add_get_min.test.py)
- [Library Checker · log_of_formal_power_series_sparse](../../../test/library_checker/log_of_formal_power_series_sparse.test.py)
- [Library Checker · log_of_set_power_series](../../../test/library_checker/log_of_set_power_series.test.py)
- [Library Checker · longest_increasing_subsequence.fenwick_max_2d](../../../test/library_checker/longest_increasing_subsequence.fenwick_max_2d.test.py)
- [Library Checker · longest_increasing_subsequence](../../../test/library_checker/longest_increasing_subsequence.test.py)
- [Library Checker · majority_voting](../../../test/library_checker/majority_voting.test.py)
- [Library Checker · manhattanmst](../../../test/library_checker/manhattanmst.test.py)
- [Library Checker · many_aplusb](../../../test/library_checker/many_aplusb.test.py)
- [Library Checker · many_factorials](../../../test/library_checker/many_factorials.test.py)
- [Library Checker · matrix_det](../../../test/library_checker/matrix_det.test.py)
- [Library Checker · matrix_det_arbitrary_mod](../../../test/library_checker/matrix_det_arbitrary_mod.test.py)
- [Library Checker · matrix_det_mod_2](../../../test/library_checker/matrix_det_mod_2.test.py)
- [Library Checker · matrix_product](../../../test/library_checker/matrix_product.test.py)
- [Library Checker · matrix_product_mod_2](../../../test/library_checker/matrix_product_mod_2.test.py)
- [Library Checker · matrix_rank](../../../test/library_checker/matrix_rank.test.py)
- [Library Checker · matrix_rank_mod_2](../../../test/library_checker/matrix_rank_mod_2.test.py)
- [Library Checker · min_cost_b_flow](../../../test/library_checker/min_cost_b_flow.test.py)
- [Library Checker · min_plus_convolution_convex_arbitrary.monotone](../../../test/library_checker/min_plus_convolution_convex_arbitrary.monotone.test.py)
- [Library Checker · minimum_diameter_spanning_tree](../../../test/library_checker/minimum_diameter_spanning_tree.test.py)
- [Library Checker · minimum_enclosing_circle.int](../../../test/library_checker/minimum_enclosing_circle.int.test.py)
- [Library Checker · minimum_enclosing_circle](../../../test/library_checker/minimum_enclosing_circle.test.py)
- [Library Checker · minimum_spanning_tree.kruskal_reconstruction_tree](../../../test/library_checker/minimum_spanning_tree.kruskal_reconstruction_tree.test.py)
- [Library Checker · minimum_spanning_tree](../../../test/library_checker/minimum_spanning_tree.test.py)
- [Library Checker · minimum_steiner_tree](../../../test/library_checker/minimum_steiner_tree.test.py)
- [Library Checker · multiplication_of_big_integers](../../../test/library_checker/multiplication_of_big_integers.test.py)
- [Library Checker · multiplication_of_hex_big_integers](../../../test/library_checker/multiplication_of_hex_big_integers.test.py)
- [Library Checker · nim_product_64](../../../test/library_checker/nim_product_64.test.py)
- [Library Checker · ordered_set.avl](../../../test/library_checker/ordered_set.avl.test.py)
- [Library Checker · ordered_set.mergeable_trie](../../../test/library_checker/ordered_set.mergeable_trie.test.py)
- [Library Checker · ordered_set.treap](../../../test/library_checker/ordered_set.treap.test.py)
- [Library Checker · ordered_set.trie](../../../test/library_checker/ordered_set.trie.test.py)
- [Library Checker · ordered_set](../../../test/library_checker/ordered_set.test.py)
- [Library Checker · persistent_range_affine_range_sum](../../../test/library_checker/persistent_range_affine_range_sum.test.py)
- [Library Checker · persistent_unionfind](../../../test/library_checker/persistent_unionfind.test.py)
- [Library Checker · pfaffian_of_matrix](../../../test/library_checker/pfaffian_of_matrix.test.py)
- [Library Checker · point_add_rectangle_sum](../../../test/library_checker/point_add_rectangle_sum.test.py)
- [Library Checker · point_set_range_composite](../../../test/library_checker/point_set_range_composite.test.py)
- [Library Checker · point_set_range_composite_large_array.trie](../../../test/library_checker/point_set_range_composite_large_array.trie.test.py)
- [Library Checker · point_set_range_frequency](../../../test/library_checker/point_set_range_frequency.test.py)
- [Library Checker · point_set_range_sort_range_composite](../../../test/library_checker/point_set_range_sort_range_composite.test.py)
- [Library Checker · point_set_tree_path_composite_sum.toptree](../../../test/library_checker/point_set_tree_path_composite_sum.toptree.test.py)
- [Library Checker · point_set_tree_path_composite_sum](../../../test/library_checker/point_set_tree_path_composite_sum.test.py)
- [Library Checker · point_set_tree_path_composite_sum_fixed_root.generic](../../../test/library_checker/point_set_tree_path_composite_sum_fixed_root.generic.test.py)
- [Library Checker · point_set_tree_path_composite_sum_fixed_root.static_top_tree](../../../test/library_checker/point_set_tree_path_composite_sum_fixed_root.static_top_tree.test.py)
- [Library Checker · polynomial_root_finding](../../../test/library_checker/polynomial_root_finding.test.py)
- [Library Checker · pow_of_matrix.diagonalize](../../../test/library_checker/pow_of_matrix.diagonalize.test.py)
- [Library Checker · pow_of_matrix.frobenius](../../../test/library_checker/pow_of_matrix.frobenius.test.py)
- [Library Checker · pow_of_matrix](../../../test/library_checker/pow_of_matrix.test.py)
- [Library Checker · predecessor_problem.bit](../../../test/library_checker/predecessor_problem.bit.test.py)
- [Library Checker · primality_test](../../../test/library_checker/primality_test.test.py)
- [Library Checker · primitive_root](../../../test/library_checker/primitive_root.test.py)
- [Library Checker · product_of_polynomial_sequence](../../../test/library_checker/product_of_polynomial_sequence.test.py)
- [Library Checker · range_add_range_min](../../../test/library_checker/range_add_range_min.test.py)
- [Library Checker · range_affine_range_sum](../../../test/library_checker/range_affine_range_sum.test.py)
- [Library Checker · range_affine_range_sum_large_array](../../../test/library_checker/range_affine_range_sum_large_array.test.py)
- [Library Checker · range_chmin_chmax_add_range_sum](../../../test/library_checker/range_chmin_chmax_add_range_sum.test.py)
- [Library Checker · range_kth_smallest.static_range_query](../../../test/library_checker/range_kth_smallest.static_range_query.test.py)
- [Library Checker · range_kth_smallest](../../../test/library_checker/range_kth_smallest.test.py)
- [Library Checker · range_linear_add_range_min](../../../test/library_checker/range_linear_add_range_min.test.py)
- [Library Checker · range_parallel_unionfind](../../../test/library_checker/range_parallel_unionfind.test.py)
- [Library Checker · range_reverse_range_sum](../../../test/library_checker/range_reverse_range_sum.test.py)
- [Library Checker · range_set_range_composite](../../../test/library_checker/range_set_range_composite.test.py)
- [Library Checker · rational_approximation](../../../test/library_checker/rational_approximation.test.py)
- [Library Checker · rectangle_add_point_get](../../../test/library_checker/rectangle_add_point_get.test.py)
- [Library Checker · rooted_tree_isomorphism_classification](../../../test/library_checker/rooted_tree_isomorphism_classification.test.py)
- [Library Checker · rooted_tree_topological_order_with_minimum_inversions](../../../test/library_checker/rooted_tree_topological_order_with_minimum_inversions.test.py)
- [Library Checker · scc](../../../test/library_checker/scc.test.py)
- [Library Checker · segment_add_get_min](../../../test/library_checker/segment_add_get_min.test.py)
- [Library Checker · set_xor_min](../../../test/library_checker/set_xor_min.test.py)
- [Library Checker · shortest_path.csr](../../../test/library_checker/shortest_path.csr.test.py)
- [Library Checker · shortest_path.radix_heap](../../../test/library_checker/shortest_path.radix_heap.test.py)
- [Library Checker · shortest_path](../../../test/library_checker/shortest_path.test.py)
- [Library Checker · sort_points_by_argument.rational](../../../test/library_checker/sort_points_by_argument.rational.test.py)
- [Library Checker · sort_points_by_argument](../../../test/library_checker/sort_points_by_argument.test.py)
- [Library Checker · sparse_matrix_det](../../../test/library_checker/sparse_matrix_det.test.py)
- [Library Checker · sqrt_mod](../../../test/library_checker/sqrt_mod.test.py)
- [Library Checker · static_convex_hull.dynamic](../../../test/library_checker/static_convex_hull.dynamic.test.py)
- [Library Checker · static_convex_hull.rational](../../../test/library_checker/static_convex_hull.rational.test.py)
- [Library Checker · static_convex_hull](../../../test/library_checker/static_convex_hull.test.py)
- [Library Checker · static_range_count_distinct.rollback_mo](../../../test/library_checker/static_range_count_distinct.rollback_mo.test.py)
- [Library Checker · static_range_count_distinct.static_range_query](../../../test/library_checker/static_range_count_distinct.static_range_query.test.py)
- [Library Checker · static_range_count_distinct](../../../test/library_checker/static_range_count_distinct.test.py)
- [Library Checker · static_range_frequency.static_range_query](../../../test/library_checker/static_range_frequency.static_range_query.test.py)
- [Library Checker · static_range_frequency](../../../test/library_checker/static_range_frequency.test.py)
- [Library Checker · static_range_inversions_query.hilbert_mo](../../../test/library_checker/static_range_inversions_query.hilbert_mo.test.py)
- [Library Checker · static_range_inversions_query.mo](../../../test/library_checker/static_range_inversions_query.mo.test.py)
- [Library Checker · static_range_inversions_query.static_range_query](../../../test/library_checker/static_range_inversions_query.static_range_query.test.py)
- [Library Checker · static_range_inversions_query](../../../test/library_checker/static_range_inversions_query.test.py)
- [Library Checker · static_range_lis_query](../../../test/library_checker/static_range_lis_query.test.py)
- [Library Checker · static_range_mode_query](../../../test/library_checker/static_range_mode_query.test.py)
- [Library Checker · static_range_sum.cum](../../../test/library_checker/static_range_sum.cum.test.py)
- [Library Checker · static_range_sum_with_upper_bound.static_range_query](../../../test/library_checker/static_range_sum_with_upper_bound.static_range_query.test.py)
- [Library Checker · static_range_sum_with_upper_bound.wm](../../../test/library_checker/static_range_sum_with_upper_bound.wm.test.py)
- [Library Checker · static_range_sum_with_upper_bound](../../../test/library_checker/static_range_sum_with_upper_bound.test.py)
- [Library Checker · static_rectangle_add_rectangle_sum](../../../test/library_checker/static_rectangle_add_rectangle_sum.test.py)
- [Library Checker · staticrmq.disjoint](../../../test/library_checker/staticrmq.disjoint.test.py)
- [Library Checker · staticrmq.sparse](../../../test/library_checker/staticrmq.sparse.test.py)
- [Library Checker · staticrmq](../../../test/library_checker/staticrmq.test.py)
- [Library Checker · stern_brocot_tree](../../../test/library_checker/stern_brocot_tree.test.py)
- [Library Checker · subset_convolution](../../../test/library_checker/subset_convolution.test.py)
- [Library Checker · sum_of_exponential_times_polynomial](../../../test/library_checker/sum_of_exponential_times_polynomial.test.py)
- [Library Checker · sum_of_exponential_times_polynomial_limit](../../../test/library_checker/sum_of_exponential_times_polynomial_limit.test.py)
- [Library Checker · sum_of_floor_of_linear](../../../test/library_checker/sum_of_floor_of_linear.test.py)
- [Library Checker · system_of_linear_equations](../../../test/library_checker/system_of_linear_equations.test.py)
- [Library Checker · system_of_linear_equations_mod_2](../../../test/library_checker/system_of_linear_equations_mod_2.test.py)
- [Library Checker · tetration_mod](../../../test/library_checker/tetration_mod.test.py)
- [Library Checker · tree_diameter](../../../test/library_checker/tree_diameter.test.py)
- [Library Checker · tree_path_composite_sum](../../../test/library_checker/tree_path_composite_sum.test.py)
- [Library Checker · two_edge_connected_components.bridge_tree](../../../test/library_checker/two_edge_connected_components.bridge_tree.test.py)
- [Library Checker · two_edge_connected_components](../../../test/library_checker/two_edge_connected_components.test.py)
- [Library Checker · two_sat](../../../test/library_checker/two_sat.test.py)
- [Library Checker · two_square_sum](../../../test/library_checker/two_square_sum.test.py)
- [Library Checker · unionfind.kruskal_reconstruction_tree](../../../test/library_checker/unionfind.kruskal_reconstruction_tree.test.py)
- [Library Checker · unionfind.linkcut](../../../test/library_checker/unionfind.linkcut.test.py)
- [Library Checker · unionfind.pathhalving](../../../test/library_checker/unionfind.pathhalving.test.py)
- [Library Checker · unionfind](../../../test/library_checker/unionfind.test.py)
- [Library Checker · unionfind_with_potential](../../../test/library_checker/unionfind_with_potential.test.py)
- [Library Checker · unionfind_with_potential_non_commutative_group](../../../test/library_checker/unionfind_with_potential_non_commutative_group.test.py)
- [Library Checker · vertex_add_path_sum](../../../test/library_checker/vertex_add_path_sum.test.py)
- [Library Checker · vertex_add_range_contour_sum_on_tree](../../../test/library_checker/vertex_add_range_contour_sum_on_tree.test.py)
- [Library Checker · vertex_get_range_contour_add_on_tree](../../../test/library_checker/vertex_get_range_contour_add_on_tree.test.py)
- [Library Checker · vertex_set_path_composite](../../../test/library_checker/vertex_set_path_composite.test.py)

</details>

**空間計算量**

通常の読み取りでは O(BUFFER_SIZE + 最長のトークンまたは行の長さ + 出力バッファ内のデータ量)。load() を明示的に呼ぶと、さらに未読の入力をすべて保持します。

**使用例**

標準入力が ``3 10 20 30`` の場合、次のコードは ``60`` を出力します。

```python
from cplib.tools.fastio import FastIO

n = FastIO.read_int()
values = FastIO.read_ints(n)
FastIO.writeln(str(sum(values)))
FastIO.flush()
```

### `FastIO` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`load`](#fastioload) | 未読の入力を保持したまま、次のブロックを読み込みます。 | O(unread bytes + BUFFER_SIZE)。unread bytes は未読バイト数です。入力待ちの時間は含みません。 |
| [`read_int`](#fastioread_int) | 10 進整数のトークンを 1 つ読み取ります。 | O(読み飛ばした区切り文字の数 + トークン長) に整数への変換時間が加わります。非常に大きな整数では変換にかかる時間が線形を超えることがあります。 |
| [`read_ints`](#fastioread_ints) | 整数トークンを n 個読み込みます。 | `O(n + bytes scanned)` に、大きな整数の変換時間が加わります。`bytes scanned` は走査したバイト数です。 |
| [`read_float`](#fastioread_float) | Python の float を使って浮動小数点数を 1 つ読み取ります。 | O(読み飛ばした区切り文字の数 + トークン長) に浮動小数点数への変換時間が加わります。 |
| [`read`](#fastioread) | 先頭の区切り文字を読み飛ばして ASCII トークンを 1 つ読み取ります。 | O(読み飛ばした区切り文字の数 + トークン長)。 |
| [`read_line`](#fastioread_line) | 現在の ASCII 行の残り部分を読み取ります。 | O(行の長さ)。入力待ちの時間は含みません。 |
| [`write`](#fastiowrite) | 出力バッファにテキストを追加します。 | O(len(x)). |
| [`writeln`](#fastiowriteln) | 出力バッファにテキストと LF を追加します。 | O(len(x)). |
| [`flush`](#fastioflush) | バッファリングされたテキストをファイル記述子 1 に UTF-8 形式で書き込みます。 | O(出力バッファ内のデータ量)。出力待ちの時間は含みません。 |
| [`atexit_register`](#fastioatexit_register) | プロセスの終了時に呼び出す関数として、このクラスの flush メソッドを一度だけ登録します。 | O(1). |

### `FastIO.load`

[FastIO のメソッド](#fastio-メソッド) · [ソース](../fastio.py#L40)

```python
FastIO.load() -> None
```

未読の入力を保持したまま、次のブロックを読み込みます。

**戻り値**

None。入力の末尾でも、まだ消費していない入力は保持します。読み込み結果が要求した長さに満たないことがあり、0 バイトの場合に限り末尾と判定します。

**時間計算量** — O(unread bytes + BUFFER_SIZE)。unread bytes は未読バイト数です。入力待ちの時間は含みません。

**空間計算量** — O(unread bytes + BUFFER_SIZE)。unread bytes は未読バイト数です。

### `FastIO.read_int`

[FastIO のメソッド](#fastio-メソッド) · [ソース](../fastio.py#L90)

```python
FastIO.read_int() -> int
```

10 進整数のトークンを 1 つ読み取ります。

**戻り値**

int(token, 10) と同じ方法で解釈した次の整数。符号は省略できます。インタプリタの整数と文字列の変換に関する制限内で、大きな整数も扱えます。

| 例外 | 説明 |
| --- | --- |
| `EOFError` | トークンが残っていない場合。 |
| `ValueError` | 消費されたトークンが有効な整数でない場合。 |

**時間計算量**

O(読み飛ばした区切り文字の数 + トークン長) に整数への変換時間が加わります。非常に大きな整数では変換にかかる時間が線形を超えることがあります。

**空間計算量** — O(トークン長) に加え、入力バッファが必要です。

### `FastIO.read_ints`

[FastIO のメソッド](#fastio-メソッド) · [ソース](../fastio.py#L130)

```python
FastIO.read_ints(n: int) -> list[int]
```

整数トークンを n 個読み込みます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 読み込む整数の個数（非負）。 |

**戻り値** — n 個の整数のリスト。n が 0 なら入力を消費せずに空のリストを返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の値であるか、またはトークンが有効な整数でない場合。 |
| `EOFError` | 残りのトークンが n 個未満の場合。それまでに読み取ったトークンは消費されます。 |

**時間計算量** — `O(n + bytes scanned)` に、大きな整数の変換時間が加わります。`bytes scanned` は走査したバイト数です。

**空間計算量** — O(n) 個の参照に加え、整数データと入力バッファの領域が必要です。

### `FastIO.read_float`

[FastIO のメソッド](#fastio-メソッド) · [ソース](../fastio.py#L178)

```python
FastIO.read_float() -> float
```

Python の float を使って浮動小数点数を 1 つ読み取ります。

**戻り値**

次の浮動小数点数。float(token) と同様に、小数表記、指数表記、符号、inf、nan を受け付けます。

| 例外 | 説明 |
| --- | --- |
| `EOFError` | トークンが残っていない場合。 |
| `ValueError` | 消費されたトークンが有効な浮動小数点数でない場合。 |

**時間計算量** — O(読み飛ばした区切り文字の数 + トークン長) に浮動小数点数への変換時間が加わります。

**空間計算量** — O(トークン長) に加え、入力バッファが必要です。

### `FastIO.read`

[FastIO のメソッド](#fastio-メソッド) · [ソース](../fastio.py#L198)

```python
FastIO.read() -> str
```

先頭の区切り文字を読み飛ばして ASCII トークンを 1 つ読み取ります。

**戻り値** — 空でない ASCII トークン。値が 32 以下の各バイトを区切り文字として扱います。

| 例外 | 説明 |
| --- | --- |
| `EOFError` | トークンが残っていない場合。 |
| `UnicodeDecodeError` | 消費されたトークンが ASCII でない場合。 |

**時間計算量** — O(読み飛ばした区切り文字の数 + トークン長)。

**空間計算量** — O(トークン長) に加え、入力バッファが必要です。

### `FastIO.read_line`

[FastIO のメソッド](#fastio-メソッド) · [ソース](../fastio.py#L217)

```python
FastIO.read_line() -> str
```

現在の ASCII 行の残り部分を読み取ります。

**戻り値**

次の LF の直前までの文字列。LF は消費しますが戻り値には含めず、CR などほかの空白文字は残します。ファイル末尾では改行で終わっていない最後の行を返し、残りがなければ '' を返します。空行でも '' を返します。

| 例外 | 説明 |
| --- | --- |
| `UnicodeDecodeError` | 消費された行が ASCII でない場合。 |

**時間計算量** — O(行の長さ)。入力待ちの時間は含みません。

**空間計算量** — O(行の長さ) に加え、入力バッファが必要です。

### `FastIO.write`

[FastIO のメソッド](#fastio-メソッド) · [ソース](../fastio.py#L257)

```python
FastIO.write(x: str) -> None
```

出力バッファにテキストを追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `str` | フラッシュ時に UTF-8 としてエンコードするテキスト。 |

**戻り値** — None。初回の書き込み時に、プロセス終了時の自動フラッシュを登録します。

**時間計算量** — O(len(x)).

**空間計算量** — 出力バッファに追加で O(len(x))。

### `FastIO.writeln`

[FastIO のメソッド](#fastio-メソッド) · [ソース](../fastio.py#L277)

```python
FastIO.writeln(x: str) -> None
```

出力バッファにテキストと LF を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `str` | フラッシュ時に UTF-8 としてエンコードするテキスト。 |

**戻り値** — None。初回の書き込み時に、プロセス終了時の自動フラッシュを登録します。

**時間計算量** — O(len(x)).

**空間計算量** — 出力バッファに追加で O(len(x))。

### `FastIO.flush`

[FastIO のメソッド](#fastio-メソッド) · [ソース](../fastio.py#L298)

```python
FastIO.flush() -> None
```

バッファリングされたテキストをファイル記述子 1 に UTF-8 形式で書き込みます。

**戻り値**

None。バッファを空にするため、繰り返し呼び出しても出力は重複しません。ブロッキングモードのファイル記述子に一部しか書き込めなかった場合は、残りを続けて書き込みます。

| 例外 | 説明 |
| --- | --- |
| `OSError` | 書き込みに失敗した場合。先頭部分はすでに書き込まれていることがあります。バッファの内容は失われ、自動では再試行しません。 |
| `UnicodeEncodeError` | バッファ内のテキストが UTF-8 としてエンコードできない場合。この場合、バッファはそのまま保持されます。 |

**時間計算量** — O(出力バッファ内のデータ量)。出力待ちの時間は含みません。

**空間計算量** — O(エンコードされた出力サイズ)。

### `FastIO.atexit_register`

[FastIO のメソッド](#fastio-メソッド) · [ソース](../fastio.py#L330)

```python
FastIO.atexit_register() -> None
```

プロセスの終了時に呼び出す関数として、このクラスの flush メソッドを一度だけ登録します。

**戻り値** — None。繰り返し呼び出しても効果はありません。

**時間計算量** — O(1).

**空間計算量** — O(1).
