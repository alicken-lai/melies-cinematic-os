# MÉLIÈS Cinematic OS

v0.1.0：可稽核的電影知識與提示詞基礎。

本倉庫與 melies.co 沒有從屬關係。SRC-001 公開紀錄中的網址只是擁有者提供的來源定位，不是背書。

這一版建立來源、穩定 ID、風格骨架，以及確定性的提示詞計畫檢查。它不呼叫模型，也不公開權利狀態仍是 `unknown` 的第三方原文。

`llms.txt` 是自願性的導覽檔，不代表所有 agent 執行環境都會讀取它。

## 公開內容

- 原有 13 個技法分類，以及標題宣告數與實際條列數
- 14 個來自來源的風格身份骨架，不含提示詞正文；另有 6 個依擁有者決定 D10 登記的專案風格身份（STY-15 至 STY-20），其正文保持私有
- V16 與 V17 分開保存，都尚未標成正式主提示詞
- Google Flow 能力狀態：`capability_unverified`
- 合成的 15 秒計畫樣本與測試

已核准、可公開的技法紀錄：0。

## 本機原始來源

把兩份擁有者檔案放在 `sources/private/`，或留在倉庫根目錄。稽核會依位元組複製到：

- `sources/private/SRC-001.md`
- `sources/private/SRC-002.txt`

這兩個路徑與 `build/private/` 都在 `.gitignore`。審閱用摘錄只留在本機。

## 指令

```bash
python -m pip install pytest jsonschema
python -m engine audit --source-dir sources/private
python -m engine validate
python -m engine search --query "dolly" --private
python -m engine plan-check --plan tests/fixtures/shot-plan.json
python -m engine render --plan tests/fixtures/shot-plan.json --target google-flow
python -m engine build-public
python -m pytest -q -m "not private"
```

沒有加 `--private` 的搜尋只看已核准目錄。目前核准數是 0，所以沒有命中。`--private` 會在你的機器上讀取審閱索引，請不要把該輸出寫進被追蹤的檔案。

## 授權

MÉLIÈS Cinematic OS 是獨立專案，與 melies.co 沒有官方從屬關係。

已核實、由本專案擁有的軟體使用 Apache License 2.0（`LICENSE`、`LICENSES/Apache-2.0.txt`）。已核實、由本專案擁有的知識與提示詞使用 CC BY 4.0（`LICENSES/CC-BY-4.0.txt`）。政策見 `docs/licensing-policy.md`。

第三方來源內容不套用上述授權。權利狀態維持未知，直到另有處分決定。見 `docs/third-party-content-policy.md`。
