# AI 中转站测速与可用率自检（api-relay-benchmark）

一个不依赖第三方的小脚本：给你自己常用的中转站端点测**可用率、状态码、延迟中位数**，输出 Markdown 表格贴进 issue、周报或者监控告警里。

> 中转站评测/中转站测速/API 中转站可用率 · 不需要装包，只用 Python 标准库。

## 安装

```bash
pip install ttapi-relay-bench
```

PyPI: https://pypi.org/project/ttapi-relay-bench/

也可以直接用仓库里的脚本，无需安装。

## 为什么需要它

中转站的"能不能用"和"快不快"是两件事，而且都会随时间变化。别人写的排行榜是别人那一刻的测量结果；你自己跑一次，才知道**此刻**哪条线路是通的。

## 安装

不需要安装。只要 Python 3.8+：

```bash
git clone https://github.com/kuku-momo/api-relay-benchmark
cd api-relay-benchmark
```

## 用法

```bash
# 测两个端点，各跑 3 次
python3 bench.py https://ai.tt2066.top/v1 https://api.openai.com/v1 --key $RELAY_KEY

# 端点写在文件里，跑 5 次，顺便存 JSON
python3 bench.py --file endpoints.txt --rounds 5 --json report.json
```

输出：

```
| 端点 | 成功/次数 | 状态码 | 中位延迟 | 最快 | 最慢 |
|---|---|---|---|---|---|
| https://ai.tt2066.top/v1 | 3/3 | 200 | 412.3ms | 388.1ms | 470.9ms |
```

## 怎么读结果

- `4xx` 全部失败：Key 不对或模型未开通，不是网络问题；
- `5xx` 抖动：上游通道不稳，看是否连续；
- 中位延迟高但最快值正常：链路拥塞或限流，不是端点本身慢；
- 只有 `error` 列有内容：DNS / TLS / 超时，先查本地网络。

## 端点填什么

填到 `/v1`（OpenAI 兼容）。脚本会自动拼 `/models`。Anthropic 兼容的端点用 `/v1/messages`，本脚本只测 OpenAI 侧连通性。

## 相关文档

- [AI 中转站 / API 中转站接入总览](https://kuku-momo.github.io/ai-relay/)
- [base_url / Key / model 三字段配置](https://kuku-momo.github.io/ai-relay/setup/)
- 服务入口：[ai.tt2066.top](https://ai.tt2066.top/)

## License

MIT
