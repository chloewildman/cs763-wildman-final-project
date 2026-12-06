# Architectural Header
# AI contribution: 100%
# Human verification trails:
#   - Thorough review of ZAP output to confirm correct handling of authentication and seed data, see AI logs


import importlib.util
import io
import json
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock


_MODULE_SPEC = importlib.util.spec_from_file_location(
    "zap_auth", Path(__file__).with_name("zap-auth.py")
)
zap_auth = importlib.util.module_from_spec(_MODULE_SPEC)
_MODULE_SPEC.loader.exec_module(zap_auth)


class _FakeResponse:
    def __init__(self, status, reason, body=b""):
        self.status = status
        self.reason = reason
        self._body = io.BytesIO(body)

    def read(self, size=-1):
        return self._body.read(size)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self._body.close()


class _FakeFuzzTarget:
    def __init__(self):
        self.health_requests = 0
        self.fuzz_requests = 0

    def open(self, request, timeout):
        if request.method == "GET":
            self.health_requests += 1
            if self.health_requests == 2:
                self._raise_http_error(request, 503, "Service Unavailable", b"")
            return _FakeResponse(200, "OK", b'{"authenticated":true}')

        self.fuzz_requests += 1
        if self.fuzz_requests == 1:
            response_body = json.dumps(
                {
                    "trace": (
                        "java.lang.IllegalStateException: failure\n"
                        "\tat example.Controller.create(Controller.java:42)"
                    )
                }
            ).encode("utf-8")
            self._raise_http_error(request, 400, "Bad Request", response_body)
        self._raise_http_error(
            request, 400, "Bad Request", b'{"error":"validation failed"}'
        )

    @staticmethod
    def _raise_http_error(request, status, reason, body):
        raise urllib.error.HTTPError(
            request.full_url,
            status,
            reason,
            None,
            io.BytesIO(body),
        )


class FuzzingStrategyTests(unittest.TestCase):
    def test_records_stack_trace_leak_and_transient_service_failure(self):
        fake_target = _FakeFuzzTarget()
        with tempfile.TemporaryDirectory() as output_directory:
            output_file = os.path.join(output_directory, "fuzz.jsonl")
            with mock.patch.object(zap_auth, "_DIRECT_OPENER", fake_target):
                with self.assertRaisesRegex(RuntimeError, "crash/leak fuzzing"):
                    zap_auth._run_boundary_fuzzer(
                        "functional",
                        "http://scan-target",
                        output_file,
                        {"Authorization": "test-token"},
                        "post-id",
                    )

            with open(
                os.path.splitext(output_file)[0] + "-summary.json",
                encoding="utf-8",
            ) as summary_file:
                summary = json.load(summary_file)
            with open(output_file, encoding="utf-8") as results_file:
                records = [json.loads(line) for line in results_file]

        self.assertTrue(summary["complete"])
        self.assertEqual(summary["executed_cases"], summary["planned_cases"])
        self.assertEqual(summary["crash_suspected_cases"], ["post-title-null"])
        self.assertEqual(summary["stack_trace_leak_cases"], ["post-title-null"])
        self.assertEqual(records[0]["target_probe_statuses"], [503, 200])
        self.assertIn("java-stack-frame", records[0]["stack_trace_signatures"])
        self.assertNotIn("test-token", json.dumps(records))
        self.assertNotIn("IllegalStateException", json.dumps(records))

    def test_classifies_connection_failure_as_no_response(self):
        class UnavailableTarget:
            @staticmethod
            def open(request, timeout):
                raise ConnectionResetError("connection reset")

        with mock.patch.object(zap_auth, "_DIRECT_OPENER", UnavailableTarget()):
            status, reason, body, transport_error, truncated = (
                zap_auth._send_fuzz_request(
                    "http://scan-target",
                    "GET",
                    "/api/v1/auth/me",
                    None,
                    {},
                )
            )

        self.assertIsNone(status)
        self.assertIsNone(reason)
        self.assertEqual(body, "")
        self.assertEqual(transport_error, "ConnectionResetError")
        self.assertFalse(truncated)


if __name__ == "__main__":
    unittest.main()
