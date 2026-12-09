import os, unittest
from unittest import mock
import continuous_stability as cs
import upload_speed as us


class PeerRetryTest(unittest.TestCase):
    def job(self):
        with mock.patch.dict(os.environ, {'GITHUB_REPOSITORY': 'o/r', 'GITHUB_RUN_ID': '123',
                                          'GITHUB_RUN_ATTEMPT': '1', 'GH_TOKEN': 't'}):
            return cs.PeerJob()

    def test_transient_timeout_is_retried_not_fatal(self):
        """第一次读超时、第二次成功：应当返回正常结果，而不是抛异常。"""
        import requests
        ok = mock.Mock(); ok.raise_for_status = lambda: None
        ok.json = lambda: {'jobs': [{'name': '两轮上行及负载后SSL（分片 0）', 'status': 'completed', 'conclusion': 'success'}]}
        calls = {'n': 0}
        def fake_get(*a, **k):
            calls['n'] += 1
            if calls['n'] == 1:
                raise requests.exceptions.ReadTimeout('timed out')
            return ok
        with mock.patch('select_nodes.requests.get', side_effect=fake_get), \
                mock.patch.object(cs.time, 'sleep'):
            job = self.job()
            self.assertTrue(job())          # 上游已完成
        self.assertEqual(calls['n'], 2)     # 重试了一次

    def test_persistent_failure_is_reported_as_not_finished(self):
        """一直失败时不退出，而是当作未完成（schedule 会继续采样）。"""
        import requests
        with mock.patch('select_nodes.requests.get', side_effect=requests.exceptions.ReadTimeout('t')), \
                mock.patch.object(cs.time, 'sleep'):
            job = self.job()
            self.assertFalse(job())
            self.assertFalse(job())

    def test_gives_up_after_max_consecutive_failures(self):
        import requests
        with mock.patch('select_nodes.requests.get', side_effect=requests.exceptions.ReadTimeout('t')), \
                mock.patch.object(cs.time, 'sleep'):
            job = self.job()
            for _ in range(cs.PEER_MAX_FAILURES - 1):
                self.assertFalse(job())
            with self.assertRaises(RuntimeError):
                job()

    def test_upstream_failure_still_stops_observation(self):
        ok = mock.Mock(); ok.raise_for_status = lambda: None
        ok.json = lambda: {'jobs': [{'name': '网站、TLS与下载（分片 0）', 'status': 'completed', 'conclusion': 'failure'}]}
        with mock.patch('select_nodes.requests.get', return_value=ok), mock.patch.object(cs.time, 'sleep'):
            with self.assertRaises(RuntimeError):
                self.job()()


def _speed(byte_count, elapsed_ms):
    """速度必须与字节数/耗时完全一致，passed() 会核对。"""
    return round(byte_count * 8 / (elapsed_ms / 1000) / 1_000_000, 6)


def _sample(byte_count, budget, elapsed, status='passed'):
    speed = _speed(byte_count, elapsed)
    return {'version': us.VERSION, 'status': status, 'url': us.url(byte_count),
            'effective_url': us.url(byte_count), 'requested_bytes': byte_count,
            'uploaded_bytes': byte_count, 'budget_seconds': budget, 'curl_exit_code': 0,
            'http_status': 200, 'redirect_count': 0, 'ssl_verify_result': 0,
            'tls_verification_enabled': True, 'http_completed': True,
            'elapsed_ms': elapsed, 'speed_mbps': speed}


def _round(elapsed=100.0):
    ok = {'status': 'passed', 'elapsed_ms': 120}
    return {'version': us.VERSION, 'status': 'passed', 'url': us.url(us.BYTES),
            'effective_url': us.url(us.BYTES), 'requested_bytes': us.BYTES,
            'uploaded_bytes': us.BYTES, 'budget_seconds': us.BUDGET, 'curl_exit_code': 0,
            'http_status': 200, 'redirect_count': 0, 'ssl_verify_result': 0,
            'tls_verification_enabled': True, 'http_completed': True,
            'elapsed_ms': elapsed, 'speed_mbps': _speed(us.BYTES, elapsed),
            'loaded_204': [ok, ok, ok]}


GOOD = us.summarize(_sample(us.PRECHECK_BYTES, us.PRECHECK_BUDGET, 100.0),
                    [_round(100.0), _round(110.0)], us.GAP_SECONDS + 0.5)


def control(status):
    import copy
    item = copy.deepcopy(GOOD)
    if status == 'passed':
        return item
    pre = _sample(us.PRECHECK_BYTES, us.PRECHECK_BUDGET, 6002.0, status='failed')
    pre.update(http_completed=False, curl_exit_code=28, http_status=0)
    item.update(status='failed', precheck=pre, attempts=[], idle_seconds=None,
                round_count=0, passed_count=0, speed_mbps=None, speed_ratio=None)
    return item


class UploadControlRetryTest(unittest.TestCase):
    def run_retry(self, results):
        seq = list(results); calls = {'n': 0}
        def checker(port, directory=None):
            calls['n'] += 1
            return seq.pop(0) if seq else control('failed')
        out = us.check_with_retry(None, checker=checker, sleeper=lambda d: None)
        return out, calls['n']

    def test_baseline_fixtures_are_what_passed_expects(self):
        self.assertTrue(us.passed(control('passed')))
        self.assertFalse(us.passed(control('failed')))

    def test_failed_after_then_recovered_counts_as_valid(self):
        # 结束后对照第一次失败、第二次通过：整轮应当继续发布，且只重试一次。
        out, n = self.run_retry([control('failed'), control('passed')])
        self.assertTrue(us.passed(out)); self.assertEqual(n, 2)

    def test_all_attempts_fail_still_reports_invalid(self):
        out, n = self.run_retry([control('failed')] * 3)
        self.assertFalse(us.passed(out)); self.assertEqual(n, 3)

    def test_first_attempt_passes_without_retry(self):
        out, n = self.run_retry([control('passed')])
        self.assertTrue(us.passed(out)); self.assertEqual(n, 1)

    def test_retry_budget_is_two_retries(self):
        self.assertEqual(len(us.CONTROL_RETRY_DELAYS), 2)


if __name__ == '__main__':
    unittest.main()
