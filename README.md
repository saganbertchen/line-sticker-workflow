# LINE 貼圖製作引導 Skill

AI 第一張畫得像，第二張怎麼像牠的親戚？這套流程幫你先定角色，再小量試畫、檢查聊天室看不看得懂，最後一步步走到 LINE 送審和上架。

## 最簡單的用法（不用安裝）

1. 打開 [可複製的繁中提示詞](./copy-paste-prompt.zh-TW.txt)，全文複製到你平常用的 AI（例如 ChatGPT 或 Gemini）。
2. 告訴它：「我要做 LINE 貼圖，先問我想做給誰用。一次問一題，先做 3 張試稿。」
3. 有自己的角色定稿就附上。沒有的話，先從試稿挑一個方向，再決定整套。

這份文字給 AI 的是工作流程，不會替它增加生圖、檔案或網頁操作權限。AI 不能生圖時，可先產出分鏡和畫圖指令；AI 不能操作網頁時，會一次只告訴你下一個頁面與按鈕，等你回報再繼續。

## 這套流程能幫什麼？

- **角色不要走樣**：定稿時記下不能變的花色、臉型和比例，換動作也對照同一份參考。
- **做出真的會傳的貼圖**：先想清楚要回哪句話，再檢查動作和字有沒有搭、縮小還讀不讀得到。
- **走到交件**：檢查透明 PNG 與命名、準備上傳 ZIP。登入由本人完成；上傳、送審與開賣每一步都要先問、同意才做。審核通過不等於已開賣。

## 想當成 Skill 安裝？

把 [skills/line-sticker-workflow](./skills/line-sticker-workflow/) 整個資料夾放進工具支援的 Skills 位置。用 Codex 時，可放進專案的 `.agents/skills/`，再輸入「用 $line-sticker-workflow 帶我做一套 LINE 貼圖」。[Codex 說明](https://learn.chatgpt.com/docs/build-skills)｜[ChatGPT 技能說明](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

本機驗包：`python3 skills/line-sticker-workflow/scripts/validate_line_zip.py my-stickers.zip`。基本檢查只需 Python；有 Pillow 才能做像素透明與邊界檢查。程式只讀取檔案，不登入、不連網。

目前支援一般靜態貼圖；不拿同一套規格驗表情貼、動態貼圖或主題。這是非官方流程；規格與審核以 [LINE Creators Market](https://creator.line.me/zh-hant/howto/) 為準。此專案不含角色設定、原圖或私人資料。
