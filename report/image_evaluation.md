# Image reuse evaluation (11 originals, threshold 12)

| threshold | copies found | different images wrongly matched |
|---|---|---|
| 2 | 32/55 | 1/55 |
| 4 | 36/55 | 1/55 |
| 6 | 39/55 | 2/55 |
| 8 | 42/55 | 2/55 |
| 10 | 42/55 | 2/55 |
| 12 | 44/55 | 2/55 |
| 16 | 44/55 | 2/55 |
| 20 | 49/55 | 8/55 |

| change | found at 12 | distances |
|---|---|---|
| jpeg quality 30 | 11/11 | [0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 2] |
| resize 50% | 11/11 | [0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2] |
| brighter 20% | 11/11 | [0, 0, 2, 2, 2, 2, 2, 2, 4, 4, 12] |
| crop 3% per side | 11/11 | [2, 2, 4, 4, 6, 6, 6, 8, 8, 8, 12] |
| crop 10% per side | 0/11 | [18, 18, 18, 20, 20, 22, 22, 22, 22, 24, 26] |

Closest different images: img02.png / img10.png = 2, img01.png / img09.png = 6, img01.png / img10.png = 18, img09.png / img10.png = 18, img01.png / img02.png = 20
