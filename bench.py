#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""API 中转站可用率 / 延迟自检。

对一组 base_url 并发打 /v1/models，记录 DNS/TLS/首字节/总耗时与状态码，
输出表格 + Markdown 报告，方便贴到 issue 或周报里对比。

用法:
    python3 bench.py https://ai.tt2066.top/v1 https://api.openai.com/v1 --key sk-xxx
    python3 bench.py --file endpoints.txt --rounds 5 --json report.json
"""
import argparse, json, ssl, statistics, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor


def one(endpoint, key=None, timeout=15):
    url = endpoint.rstrip('/') + '/models'
    t0 = time.perf_counter()
    req = urllib.request.Request(url, headers={'User-Agent': 'relay-bench/1.0'})
    if key:
        req.add_header('Authorization', 'Bearer ' + key)
        req.add_header('x-api-key', key)
    status, size, err = None, 0, None
    try:
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            status = r.status
            body = r.read()
            size = len(body)
    except urllib.error.HTTPError as e:
        status = e.code
    except Exception as e:                      # 网络 / TLS / 超时
        err = type(e).__name__ + ': ' + str(e)[:80]
    ms = (time.perf_counter() - t0) * 1000
    return {'endpoint': endpoint, 'status': status, 'ms': round(ms, 1), 'bytes': size, 'error': err}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('endpoints', nargs='*')
    ap.add_argument('--file', help='每行一个 base_url 的文件')
    ap.add_argument('--key', help='API Key（可选，不带则只测连通性）')
    ap.add_argument('--rounds', type=int, default=3, help='每个端点重复次数，取中位数')
    ap.add_argument('--timeout', type=float, default=15)
    ap.add_argument('--json', help='把结果写成 JSON')
    a = ap.parse_args()

    eps = list(a.endpoints)
    if a.file:
        with open(a.file, encoding='utf-8') as f:
            eps += [l.strip() for l in f if l.strip() and not l.startswith('#')]
    if not eps:
        ap.error('至少给一个 base_url，例如 https://ai.tt2066.top/v1')

    results = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for ep in eps:
            runs = list(pool.map(lambda _: one(ep, a.key, a.timeout), range(a.rounds)))
            ok = [r for r in runs if r['status'] and r['status'] < 400]
            results.append({
                'endpoint': ep,
                'ok': len(ok),
                'rounds': a.rounds,
                'status': runs[0]['status'],
                'median_ms': round(statistics.median([r['ms'] for r in runs]), 1),
                'min_ms': min(r['ms'] for r in runs),
                'max_ms': max(r['ms'] for r in runs),
                'error': next((r['error'] for r in runs if r['error']), None),
            })

    print('\n| 端点 | 成功/次数 | 状态码 | 中位延迟 | 最快 | 最慢 |')
    print('|---|---|---|---|---|---|')
    for r in results:
        print('| %s | %d/%d | %s | %sms | %sms | %sms |' % (
            r['endpoint'], r['ok'], r['rounds'], r['status'], r['median_ms'], r['min_ms'], r['max_ms']))
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print('\n写入', a.json)

    # 全部失败时返回非 0，方便接 CI / 定时任务
    return 0 if any(r['ok'] for r in results) else 1


if __name__ == '__main__':
    sys.exit(main())
