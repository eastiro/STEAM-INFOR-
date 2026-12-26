# Steam 赛博判词生成器

输入你的 Steam 资料链接，生成专属游戏人格分析。

## 部署到 Streamlit Cloud

1. 把这个仓库推到 GitHub
2. 去 https://streamlit.io/cloud 登录 GitHub 账号
3. 选这个仓库，点 Deploy
4. 在 Settings > Secrets 里添加 `STEAM_API_KEY` = 你的 Steam API Key

## 本地运行

安装依赖 `python -m pip install -r requirements.txt`，在环境变量中设置 `STEAM_API_KEY`。
网页也可以用本地文件 `.streamlit/secrets.toml`，内容为 `STEAM_API_KEY = "你的密钥"`。请勿提交该文件。

- 网页运行 `python -m streamlit run app.py`。
- 批量导出前先检查 `fetch_data.py` 中的 `STEAM_ID`，再运行 `python fetch_data.py`。脚本只读取环境变量。
