"""Bounded HTTPS upload samples; synthetic payloads, never user files.

HTTP completion is the same level of evidence used by the public speedtest
engine. It is not a byte-by-byte receipt or a measurement of China's uplink.
"""
import concurrent.futures as futures
import hashlib
import heapq
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import time

import certifi
import app_tls
import select_nodes as s
from mobile_pilot import check_site, SITES

VERSION = 1
BYTES = 5_000_000
PRECHECK_BYTES = 3_000_000
PRECHECK_BUDGET = 6
BUDGET = 10
ROUNDS = 2
GAP_SECONDS = 20
WORKERS = 4
PRECHECK_WORKERS_PER_SHARD = 1


def precheck_settings(stability_first=False):
    return {'url': url(PRECHECK_BYTES), 'bytes': PRECHECK_BYTES,
            'budget_seconds': PRECHECK_BUDGET, 'placement': 'after_domestic_TCP_before_websites',
            'workers_per_shard': PRECHECK_WORKERS_PER_SHARD, 'strict_destination_tls': True,
            'overlaps_downloads_on_same_runner': False,
            'reused_by_final_upload': True, 'failed_skips_websites_and_downloads': not stability_first,
            'stability_starts_before_upload': stability_first}


def url(byte_count):
    return f'https://speed.cloudflare.com/__up?bytes={byte_count}'


def settings(stability_first=False):
    return {'version': VERSION, 'url': url(BYTES), 'bytes_per_round': BYTES,
            'rounds': ROUNDS, 'budget_seconds_per_round': BUDGET,
            'precheck_bytes': PRECHECK_BYTES, 'precheck_budget_seconds': PRECHECK_BUDGET,
            'minimum_idle_seconds_between_rounds': GAP_SECONDS, 'workers': WORKERS,
            'repeat_wait_occupies_transfer_worker': not stability_first,
            'payload': 'random_synthetic_bytes', 'strict_destination_tls': True,
            'redirects_allowed': False, 'includes_handshake': True,
            'requires_loaded_204_each_round': True, 'loaded_204_budget_ms': 5000,
            'speed_aggregation': 'minimum_of_completed_rounds',
            'server_byte_receipt_available': False, 'china_mobile_uplink_measured': False,
            'rate_and_loaded_204_are_grades': stability_first}


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def sample_passed(item, byte_count=BYTES, budget=BUDGET):
    elapsed, speed = item.get('elapsed_ms'), item.get('speed_mbps')
    return (item.get('version') == VERSION and item.get('status') == 'passed'
            and item.get('url') == item.get('effective_url') == url(byte_count)
            and item.get('requested_bytes') == item.get('uploaded_bytes') == byte_count
            and item.get('budget_seconds') == budget and item.get('curl_exit_code') == 0
            and item.get('http_status') == 200 and item.get('redirect_count') == 0
            and item.get('ssl_verify_result') == 0 and item.get('tls_verification_enabled') is True
            and item.get('http_completed') is True
            and finite(elapsed) and 0 < elapsed <= budget * 1000
            and finite(speed) and speed > 0
            and abs(speed - byte_count * 8 / (elapsed / 1000) / 1_000_000) <= .01)


def sample(port, byte_count=BYTES, budget=BUDGET, directory=None):
    """curl's total deadline covers write stalls as well as connection/read."""
    result = {'version': VERSION, 'status': 'failed', 'url': url(byte_count),
              'requested_bytes': byte_count, 'budget_seconds': budget,
              'tls_verification_enabled': True, 'http_completed': False}
    with tempfile.TemporaryDirectory(dir=directory) as folder:
        root = Path(folder)
        payload, body, headers = root / 'payload.bin', root / 'response', root / 'headers'
        payload.write_bytes(os.urandom(byte_count))
        command = ['curl', '--disable', '--silent', '--show-error', '--http1.1', '--tlsv1.2',
                   '--proto', '=https', '--connect-timeout', '2', '--max-time', str(budget),
                   '--cacert', certifi.where(), '--noproxy', '',
                   '--proxy', f'http://127.0.0.1:{port}' if port is not None else '',
                   '--header', 'Content-Type: application/octet-stream', '--header', 'Expect:',
                   '--header', 'Referer: https://speed.cloudflare.com/',
                   '--header', 'Accept-Encoding: identity', '--data-binary', '@' + str(payload),
                   '--max-filesize', '65536', '--output', str(body), '--dump-header', str(headers),
                   '--write-out', '%{json}', result['url']]
        try:
            process = subprocess.run(command, capture_output=True, text=True, timeout=budget + 3)
            info = json.loads(process.stdout)
            elapsed = max(round(info['time_total'] * 1000, 1), .1)
            result.update(curl_exit_code=process.returncode, http_status=info['http_code'],
                effective_url=info['url_effective'], uploaded_bytes=info['size_upload'],
                elapsed_ms=elapsed, ssl_verify_result=info['ssl_verify_result'],
                redirect_count=info['num_redirects'], http_completed=process.returncode == 0,
                speed_mbps=round(byte_count * 8 / (elapsed / 1000) / 1_000_000, 3))
            raw = body.read_bytes() if body.exists() else b''
            result.update(response_bytes=len(raw), response_sha256=hashlib.sha256(raw).hexdigest())
            if headers.exists():
                # Do not retain cookies, request headers or complete server payloads.
                allowed = ('content-type', 'server-timing', 'cf-meta-colo')
                result['response_headers'] = {line.split(':', 1)[0].lower(): line.split(':', 1)[1].strip()
                    for line in headers.read_text(errors='replace').splitlines()
                    if ':' in line and line.split(':', 1)[0].lower() in allowed}
            result['status'] = 'passed'
            if not sample_passed(result, byte_count, budget):
                result['status'] = 'failed'
            result['reason'] = ('完整HTTPS上传请求完成；无逐字节接收回执' if result['status'] == 'passed'
                else '上传未完整完成、响应异常、证书失败或超出预算')
            if process.returncode:
                result['error_type'] = {28: 'timeout', 60: 'certificate_verification_failed',
                    35: 'tls_handshake_failed'}.get(process.returncode, 'curl_connection_or_protocol_failed')
            return result
        except subprocess.TimeoutExpired:
            return {**result, 'error_type': 'process_deadline', 'reason': '上传进程超出总预算'}
        except (OSError, ValueError, KeyError, TypeError):
            return {**result, 'error_type': 'measurement_error', 'reason': '上传测量工具或数据异常'}


def loaded_sample(port, directory=None):
    # One upload plus sparse latency probes; never another bandwidth transfer.
    probes = []
    with futures.ThreadPoolExecutor(max_workers=1) as pool:
        job = pool.submit(sample, port, BYTES, BUDGET, directory)
        while not job.done():
            probe = check_site(port, 'Google204', SITES['Google204'], timeout=(2, 1))
            probes.append(probe)
            try:
                job.result(timeout=.5)
            except futures.TimeoutError:
                pass
        result = job.result()
    return {**result, 'loaded_204': probes}


def summarize(precheck, attempts, idle):
    complete = sample_passed(precheck, PRECHECK_BYTES, PRECHECK_BUDGET) and len(attempts) == ROUNDS
    complete = complete and finite(idle) and idle >= GAP_SECONDS and all(sample_passed(x) for x in attempts)
    complete = complete and all(x.get('loaded_204') and all(
        p.get('status') == 'passed' and finite(p.get('elapsed_ms')) and 0 <= p['elapsed_ms'] <= 5000
        for p in x['loaded_204']) for x in attempts)
    speeds = [x['speed_mbps'] for x in attempts if sample_passed(x)]
    probes = [p for x in attempts for p in x.get('loaded_204', [])]
    return {'version': VERSION, 'status': 'passed' if complete else 'failed',
            'precheck': precheck, 'attempts': attempts, 'idle_seconds': idle,
            'round_count': len(attempts), 'passed_count': sum(sample_passed(x) for x in attempts),
            'speed_mbps': min(speeds) if complete else None,
            'speed_ratio': min(speeds) / max(speeds) if len(speeds) == ROUNDS else None,
            'loaded_204_count': len(probes),
            'loaded_204_failure_count': sum(p.get('status') != 'passed' or not finite(p.get('elapsed_ms'))
                or not 0 <= p['elapsed_ms'] <= 5000 for p in probes),
            'loaded_204_max_ms': max((p['elapsed_ms'] for p in probes if finite(p.get('elapsed_ms'))), default=None),
            'updated_at': s.datetime.now(s.TZ).isoformat(timespec='seconds')}


def passed(item):
    if not isinstance(item, dict) or item.get('version') != VERSION or item.get('status') != 'passed':
        return False
    derived = summarize(item.get('precheck') or {}, item.get('attempts') or [], item.get('idle_seconds'))
    return derived['status'] == 'passed' and all(item.get(k) == derived[k]
        for k in ('round_count', 'passed_count', 'speed_mbps', 'speed_ratio'))


def recheck_summary(records, diagnostic=None, previous=None):
    if diagnostic and diagnostic.get('node_count'):
        info = {k: diagnostic[k] for k in ('updated_at', 'node_count', 'controls_valid')}
        ids = {n['id'] for n in diagnostic['nodes']}
    elif previous:
        info = dict(previous)
        ids = set(previous.get('node_ids') or [])
        if not ids:
            return previous
    else:
        return None
    cohort = [r for r in records if r['id'] in ids]
    if len(cohort) != len(ids):
        raise ValueError('上行复测摘要缺少对应节点记录')
    good = sum(passed(r.get('upload')) for r in cohort)
    info.update(node_ids=sorted(ids), node_count=len(cohort), passed_count=good,
                failed_count=len(cohort) - good)
    return info


# 直连上传对照失败后的重试间隔；3 轮都不过才判定环境异常。
CONTROL_RETRY_DELAYS = (5, 15)


def check_with_retry(directory=None, checker=None, sleeper=None):
    """直连对照：失败就重试几次，取第一次通过的结果，都不过就返回最后一次。"""
    checker = checker or check
    sleeper = sleeper or time.sleep
    result = None
    for attempt, delay in enumerate((0,) + tuple(CONTROL_RETRY_DELAYS)):
        if attempt:
            sleeper(delay)
        try:
            result = checker(None, directory)
        except Exception:  # 对照本身抛异常（连接错误等）也算一次失败，继续重试
            result = {'version': VERSION, 'status': 'failed'}
            continue
        if passed(result):
            break
    return result


def check(port, directory=None, precheck=None, stability_first=False):
    if precheck is None:
        precheck = sample(port, PRECHECK_BYTES, PRECHECK_BUDGET, directory)
    if not stability_first and not sample_passed(precheck, PRECHECK_BYTES, PRECHECK_BUDGET):
        return summarize(precheck, [], None)
    first = loaded_sample(port, directory)
    ended = time.monotonic()
    time.sleep(GAP_SECONDS)
    idle = time.monotonic() - ended
    second = loaded_sample(port, directory)
    result = summarize(precheck, [first, second], idle)
    if stability_first:
        result['selection_policy_version'] = 2
        speeds = [a['speed_mbps'] for a in (first, second) if sample_passed(a)]
        result['observed_speed_mbps'] = min(speeds) if speeds else None
        if not speeds and not sample_passed(precheck, PRECHECK_BYTES, PRECHECK_BUDGET):
            result['basic_write'] = sample(port, 64_000, PRECHECK_BUDGET, directory)
    return result


def observe_scheduled(records, ports, root, reuse_precheck=False, checkpoint=None):
    """Sleeping repeat measurements never occupy the four transfer workers."""
    state = {}
    pending = [(time.monotonic(), i, r['id'], 1) for i, r in enumerate(records)]
    heapq.heapify(pending)
    by_id = {r['id']: r for r in records}
    running = {}
    sequence = len(records)
    completed = 0

    def first(id):
        row = by_id[id]
        precheck = row.get('upload_precheck') if reuse_precheck else None
        if precheck is None:
            precheck = sample(ports[id], PRECHECK_BYTES, PRECHECK_BUDGET, root)
        measured = loaded_sample(ports[id], root)
        return precheck, measured, time.monotonic()

    def second(id):
        precheck, initial, ended = state[id]
        idle = time.monotonic() - ended
        measured = loaded_sample(ports[id], root)
        result = summarize(precheck, [initial, measured], idle)
        result['selection_policy_version'] = 2
        speeds = [a['speed_mbps'] for a in (initial, measured) if sample_passed(a)]
        result['observed_speed_mbps'] = min(speeds) if speeds else None
        if not speeds and not sample_passed(precheck, PRECHECK_BYTES, PRECHECK_BUDGET):
            result['basic_write'] = sample(ports[id], 64_000, PRECHECK_BUDGET, root)
        return result, app_tls.check(ports[id], retry_transient=True)

    with futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        while pending or running:
            while pending and pending[0][0] <= time.monotonic() and len(running) < WORKERS:
                _, _, id, stage = heapq.heappop(pending)
                running[pool.submit(first if stage == 1 else second, id)] = (id, stage)
            done = [job for job in running if job.done()]
            for job in done:
                id, stage = running.pop(job)
                measured = job.result()
                if stage == 1:
                    state[id] = measured
                    heapq.heappush(pending, (measured[2] + GAP_SECONDS, sequence, id, 2))
                    sequence += 1
                else:
                    row = by_id[id]
                    row['upload'], row['post_upload_tls'] = measured
                    state.pop(id)
                    completed += 1
                    print('上传复测完成 ' + id + '：' + row['upload']['status'], flush=True)
                    if checkpoint is not None and (completed % 10 == 0 or completed == len(records)):
                        checkpoint()
            if running:
                futures.wait(running, timeout=.1, return_when=futures.FIRST_COMPLETED)
            elif pending:
                delay = pending[0][0] - time.monotonic()
                if delay > 0:
                    time.sleep(delay)


def recheck(records, mapping, binary, root, reuse_precheck=False):
    root = Path(root); root.mkdir(parents=True, exist_ok=True)
    if not records:
        return {'settings': settings(), 'node_count': 0, 'nodes': []}
    listeners, ports = s.make_listeners(records)
    with s.Core(binary, root, [mapping[r['id']] for r in records], listeners) as core:
        control_before = check(None, root)
        def measure(row):
            import quality_policy as qp
            result = check(ports[row['id']], root,
                precheck=row.get('upload_precheck') if reuse_precheck else None,
                **({'stability_first': True} if qp.modern(row) else {}))
            tls = app_tls.check(ports[row['id']], **({'retry_transient': True} if qp.modern(row) else {}))
            return result, tls
        import quality_policy as qp
        stability_first = all(qp.modern(r) for r in records)
        if stability_first:
            for row in records:
                row.pop('upload', None)
                row.pop('post_upload_tls', None)
            def checkpoint():
                measured = [r for r in records if 'upload' in r and 'post_upload_tls' in r]
                partial = {'updated_at': s.datetime.now(s.TZ).isoformat(timespec='seconds'),
                    'settings': settings(True), 'node_count': len(records), 'measured_node_count': len(measured),
                    'complete': False, 'controls_valid': False,
                    'nodes': [{'id': r['id'], 'upload': r['upload'], 'post_upload_tls': r['post_upload_tls']} for r in measured]}
                temporary = root / 'upload-results.tmp'
                temporary.write_text(json.dumps(partial, ensure_ascii=False))
                temporary.replace(root / 'upload-results.json')
            checkpoint()
            try:
                observe_scheduled(records, ports, root, reuse_precheck, checkpoint)
            finally:
                checkpoint()
        else:
            with futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
                jobs = {pool.submit(measure, r): r for r in records}
                for job in futures.as_completed(jobs):
                    row = jobs[job]; row['upload'], row['post_upload_tls'] = job.result()
                    print('上传复测完成 ' + row['id'] + '：' + row['upload']['status'], flush=True)
        # 直连对照只是环境体检（runner 到 Cloudflare 的上行是否正常），偶发一两秒的拥塞
        # 不该让整轮不发布：失败就隔几秒重试，取第一次通过的结果。
        control_after = check_with_retry(root)
        import stability
        health = stability.core_health(core, root)
    diagnostic = {'updated_at': s.datetime.now(s.TZ).isoformat(timespec='seconds'),
        'complete': True,
        'settings': settings(stability_first), 'node_count': len(records), 'core_health': health,
        'controls': {'before': control_before, 'after': control_after},
        'controls_valid': passed(control_before) and passed(control_after) and stability.core_healthy(health),
        'nodes': [{'id': r['id'], 'upload': r['upload'], 'post_upload_tls': r['post_upload_tls']} for r in records]}
    (root / 'upload-results.json').write_text(json.dumps(diagnostic, ensure_ascii=False, indent=2) + '\n')
    if not diagnostic['controls_valid']:
        raise RuntimeError('上传直连或内核对照异常，记录已保存；不据此淘汰或发布')
    return diagnostic
