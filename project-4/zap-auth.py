# Architectural Header
# AI contribution: 100%
# Human verification trails:
#   - Thorough review of ZAP output to confirm correct handling of authentication and seed data, see AI logs


import http.cookiejar
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid


_DIRECT_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
_SCAN_AUTH_HEADERS = None
_SCAN_POST_ID = None


def _json_request(url, method="GET", payload=None, headers=None, opener=None):
    request_headers = {"Accept": "application/json"}
    if headers:
        request_headers.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        request_headers["Content-Type"] = "application/json"
    request = urllib.request.Request(
        url,
        data=data,
        headers=request_headers,
        method=method,
    )
    client = opener or _DIRECT_OPENER
    try:
        with client.open(request, timeout=15) as response:
            body = response.read().decode("utf-8")
            return response.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            "{} {} returned HTTP {}: {}".format(method, url, error.code, body)
        ) from error


def _wait_for_status(url, accepted_statuses, label):
    deadline = time.monotonic() + 180
    last_error = "no response"
    while time.monotonic() < deadline:
        try:
            with _DIRECT_OPENER.open(url, timeout=5) as response:
                status = response.status
        except urllib.error.HTTPError as error:
            status = error.code
        except (urllib.error.URLError, TimeoutError) as error:
            last_error = str(error)
            time.sleep(2)
            continue
        if status in accepted_statuses:
            return
        last_error = "HTTP {}".format(status)
        time.sleep(2)
    raise RuntimeError("Timed out waiting for {} at {} ({})".format(label, url, last_error))


def _seed_discussion(base_url, headers=None, opener=None):
    scope_id = "zap-" + uuid.uuid4().hex[:16]
    post_status, post = _json_request(
        base_url + "/api/v1/discussions/posts",
        method="POST",
        payload={
            "title": "ZAP disposable scan post",
            "body": "Temporary record created for the isolated ZAP API scan.",
            "category": "PROJECT_UPDATE_BLOG",
            "tags": ["zap"],
            "projectId": scope_id,
        },
        headers=headers,
        opener=opener,
    )
    if post_status != 201 or not post.get("id"):
        raise RuntimeError("The scan post was not created: {}".format(post))

    comment_status, comment = _json_request(
        base_url + "/api/v1/discussions/posts/{}/comments".format(post["id"]),
        method="POST",
        payload={"message": "Temporary comment created for the isolated ZAP API scan."},
        headers=headers,
        opener=opener,
    )
    if comment_status != 201 or not comment.get("id"):
        raise RuntimeError("The scan comment was not created: {}".format(comment))

    return post["id"], comment["id"], scope_id


def _is_replaced_path_parameter(parameter, names):
    parameter_name = parameter.get("name")
    reference = parameter.get("$ref", "").rsplit("/", 1)[-1]
    referenced_names = {
        "PostId": "postId",
        "CommentId": "commentId",
        "ScopeId": "scopeId",
        "ScopeType": "scopeType",
    }
    return parameter_name in names or referenced_names.get(reference) in names


def _replace_path_values(openapi_file, post_id, comment_id, scope_id, excluded_paths=()):
    if not os.path.isfile(openapi_file):
        raise RuntimeError("ZAP OpenAPI input file does not exist: " + openapi_file)
    with open(openapi_file, encoding="utf-8") as source:
        definition = json.load(source)

    replacements = {
        "{postId}": post_id,
        "{commentId}": comment_id,
        "{scopeType}": "projects",
        "{scopeId}": scope_id,
    }
    removable_parameters = {"postId", "commentId", "scopeType", "scopeId"}
    updated_paths = {}
    for path, path_item in definition["paths"].items():
        if path in excluded_paths:
            continue
        updated_path = path
        for placeholder, value in replacements.items():
            updated_path = updated_path.replace(placeholder, value)
        for operation_name, operation in list(path_item.items()):
            if operation_name == "parameters" and isinstance(operation, list):
                filtered = [
                    parameter
                    for parameter in operation
                    if not _is_replaced_path_parameter(parameter, removable_parameters)
                ]
                if filtered:
                    path_item[operation_name] = filtered
                else:
                    del path_item[operation_name]
            elif isinstance(operation, dict) and isinstance(operation.get("parameters"), list):
                filtered = [
                    parameter
                    for parameter in operation["parameters"]
                    if not _is_replaced_path_parameter(parameter, removable_parameters)
                ]
                if filtered:
                    operation["parameters"] = filtered
                else:
                    del operation["parameters"]
        updated_paths[updated_path] = path_item
    definition["paths"] = updated_paths
    with open(openapi_file, "w", encoding="utf-8") as output:
        json.dump(definition, output, indent=2)
        output.write("\n")


def _add_header_rule(zap, description, name, value, base_url):
    url_pattern = re.escape(base_url.rstrip("/")) + r"/.*"
    zap.replacer.add_rule(
        description,
        True,
        "REQ_HEADER",
        False,
        name,
        value,
        url=url_pattern,
    )


def _prepare_functional_scan(zap, base_url, openapi_file):
    username = os.environ.get("ZAP_FUNCTIONAL_USERNAME", "")
    password = os.environ.get("ZAP_FUNCTIONAL_PASSWORD", "")
    if not username or not password:
        raise RuntimeError(
            "Set FUNCTIONAL_BOOTSTRAP_ADMIN_USERNAME and "
            "FUNCTIONAL_BOOTSTRAP_ADMIN_PASSWORD before running the functional ZAP scan."
        )

    csrf_url = base_url + "/api/v1/auth/csrf"
    _wait_for_status(csrf_url, {200}, "functional CSRF endpoint")
    cookies = http.cookiejar.CookieJar()
    client = urllib.request.build_opener(
        urllib.request.ProxyHandler({}),
        urllib.request.HTTPCookieProcessor(cookies),
    )
    _, csrf_response = _json_request(csrf_url, opener=client)
    csrf_token = csrf_response.get("token")
    if not csrf_token:
        raise RuntimeError("Functional API did not return a CSRF token.")

    _json_request(
        base_url + "/api/v1/auth/login",
        method="POST",
        payload={"username": username, "password": password},
        headers={"X-XSRF-TOKEN": csrf_token},
        opener=client,
    )
    _, csrf_response = _json_request(csrf_url, opener=client)
    csrf_token = csrf_response.get("token")
    if not csrf_token:
        raise RuntimeError("Functional API did not return a post-login CSRF token.")

    me_status, identity = _json_request(
        base_url + "/api/v1/auth/me",
        opener=client,
    )
    if me_status != 200:
        raise RuntimeError("Functional session authentication failed: {}".format(identity))

    cookie_values = {
        cookie.name: cookie.value
        for cookie in cookies
        if cookie.name in {"JSESSIONID", "XSRF-TOKEN"}
    }
    if not {"JSESSIONID", "XSRF-TOKEN"}.issubset(cookie_values):
        raise RuntimeError("Functional login did not establish both session and CSRF cookies.")
    cookie_header = "; ".join(
        "{}={}".format(name, cookie_values[name])
        for name in ("JSESSIONID", "XSRF-TOKEN")
    )
    csrf_headers = {"Cookie": cookie_header, "X-XSRF-TOKEN": csrf_token}
    post_id, comment_id, scope_id = _seed_discussion(
        base_url,
        headers=csrf_headers,
        opener=client,
    )
    _add_header_rule(zap, "Functional session cookie", "Cookie", cookie_header, base_url)
    _add_header_rule(zap, "Functional CSRF token", "X-XSRF-TOKEN", csrf_token, base_url)

    auth_pattern = re.escape(base_url.rstrip("/")) + r"/api/v1/auth/(?:login|logout)(?:\?.*)?$"
    zap.ascan.exclude_from_scan(auth_pattern)
    _replace_path_values(
        openapi_file,
        post_id,
        comment_id,
        scope_id,
        excluded_paths=("/api/v1/auth/login", "/api/v1/auth/logout"),
    )
    print("Omitted login and logout from the temporary OpenAPI input; login is verified by the hook, and logout would invalidate the session.")
    print("Functional ZAP authentication verified for {}.".format(identity.get("username")))
    print("Seeded disposable post {} and comment {}.".format(post_id, comment_id))
    return csrf_headers, post_id


def _prepare_secure_scan(zap, base_url, openapi_file):
    issuer_url = os.environ.get("ZAP_TOKEN_ISSUER_URL", "http://mock-token-issuer:9000")
    _wait_for_status(issuer_url + "/health", {200}, "mock JWT issuer")
    _wait_for_status(base_url + "/api/v1/auth/me", {401}, "secure API")

    token_payload = urllib.parse.urlencode(
        {"sub": "zap-admin", "roles": "admin", "ttl": "3600"}
    ).encode("ascii")
    token_request = urllib.request.Request(
        issuer_url + "/token",
        data=token_payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with _DIRECT_OPENER.open(token_request, timeout=15) as response:
        token_response = json.loads(response.read().decode("utf-8"))
    token = token_response.get("access_token")
    if not token:
        raise RuntimeError("Mock issuer did not return an access token.")

    auth_headers = {"Authorization": "Bearer " + token}
    identity_status, identity = _json_request(
        base_url + "/api/v1/auth/me",
        headers=auth_headers,
    )
    if identity_status != 200:
        raise RuntimeError("Secure API rejected the issued JWT: {}".format(identity))
    post_id, comment_id, scope_id = _seed_discussion(base_url, headers=auth_headers)
    _add_header_rule(zap, "Secure API JWT", "Authorization", "Bearer " + token, base_url)
    _replace_path_values(openapi_file, post_id, comment_id, scope_id)
    print("Secure ZAP JWT authentication verified for {}.".format(identity.get("subject")))
    print("Seeded disposable post {} and comment {}.".format(post_id, comment_id))
    return auth_headers, post_id


def zap_started(zap, target):
    global _SCAN_AUTH_HEADERS, _SCAN_POST_ID

    kind = os.environ.get("ZAP_APP_KIND", "")
    base_url = os.environ.get("ZAP_TARGET_BASE_URL", "").rstrip("/")
    if kind not in {"functional", "secure"} or not base_url:
        raise RuntimeError("ZAP_APP_KIND and ZAP_TARGET_BASE_URL must be configured.")
    if not os.path.isfile(target):
        raise RuntimeError("Expected a writable temporary OpenAPI file at " + target)

    if kind == "functional":
        _SCAN_AUTH_HEADERS, _SCAN_POST_ID = _prepare_functional_scan(
            zap, base_url, target
        )
    else:
        _SCAN_AUTH_HEADERS, _SCAN_POST_ID = _prepare_secure_scan(
            zap, base_url, target
        )
    _run_boundary_fuzzer(
        zap,
        kind,
        base_url,
        os.environ.get("ZAP_FUZZ_LOG_FILE", ""),
        _SCAN_AUTH_HEADERS,
        _SCAN_POST_ID,
    )


def _zap_response_message(response):
    if isinstance(response, list) and len(response) == 1:
        message = response[0]
    elif isinstance(response, dict):
        message = response
    else:
        raise RuntimeError("ZAP Core sendRequest returned an invalid response.")
    if not isinstance(message, dict):
        raise RuntimeError("ZAP Core sendRequest returned an invalid response.")
    return message


def _response_status(response_header):
    response_line = response_header.splitlines()[0] if response_header else ""
    match = re.match(r"^HTTP/\S+\s+(\d{3})(?:\s+(.*))?$", response_line)
    if not match:
        return None, None
    return int(match.group(1)), match.group(2)


def _send_zap_request(zap, base_url, method, path, body, auth_headers):
    target_url = base_url + path
    target_parts = urllib.parse.urlsplit(target_url)
    request_lines = [
        "{} {} HTTP/1.1".format(method, target_url),
        "Host: {}".format(target_parts.netloc),
        "Accept: application/json",
    ]
    body_text = ""
    if body is not None:
        body_text = json.dumps(body, separators=(",", ":"), ensure_ascii=True)
        request_lines.extend(
            [
                "Content-Type: application/json",
                "Content-Length: {}".format(len(body_text.encode("utf-8"))),
            ]
        )
    request_lines.extend(
        "{}: {}".format(name, value) for name, value in auth_headers.items()
    )
    request_lines.extend(["Connection: close", "", body_text])
    raw_request = "\r\n".join(request_lines)
    response = zap.core.send_request(raw_request, followredirects=False)
    return _zap_response_message(response)


def _run_boundary_fuzzer(zap, kind, base_url, output_file, auth_headers, post_id):
    if not output_file:
        raise RuntimeError("ZAP_FUZZ_LOG_FILE must be configured.")
    if not auth_headers or not post_id:
        raise RuntimeError("ZAP fuzzer requires the verified scan authentication and seeded post.")

    auth_response = _send_zap_request(
        zap,
        base_url,
        "GET",
        "/api/v1/auth/me",
        None,
        auth_headers,
    )
    auth_status, _ = _response_status(auth_response.get("responseHeader", ""))
    if auth_status != 200:
        raise RuntimeError(
            "ZAP fuzzer authentication preflight failed with HTTP {}.".format(
                auth_status
            )
        )

    valid_post = {
        "title": "ZAP boundary test",
        "body": "Disposable input for the isolated ZAP boundary fuzzer.",
        "category": "PROJECT_UPDATE_BLOG",
    }
    valid_comment = {"message": "Disposable ZAP boundary test comment."}
    cases = [
        {
            "name": "post-title-null",
            "mutation": "title=null",
            "method": "POST",
            "path": "/api/v1/discussions/posts",
            "body": dict(valid_post, title=None),
        },
        {
            "name": "post-title-wrong-type",
            "mutation": "title=integer",
            "method": "POST",
            "path": "/api/v1/discussions/posts",
            "body": dict(valid_post, title=7),
        },
        {
            "name": "post-title-over-limit",
            "mutation": "title=201 characters",
            "method": "POST",
            "path": "/api/v1/discussions/posts",
            "body": dict(valid_post, title="t" * 201),
        },
        {
            "name": "post-body-over-limit",
            "mutation": "body=100001 characters",
            "method": "POST",
            "path": "/api/v1/discussions/posts",
            "body": dict(valid_post, body="b" * 100001),
        },
        {
            "name": "post-category-invalid",
            "mutation": "category=unknown enum",
            "method": "POST",
            "path": "/api/v1/discussions/posts",
            "body": dict(valid_post, category="ZAP_INVALID_CATEGORY"),
        },
        {
            "name": "comment-message-null",
            "mutation": "message=null",
            "method": "POST",
            "path": "/api/v1/discussions/posts/{}/comments".format(post_id),
            "body": {"message": None},
        },
        {
            "name": "comment-message-wrong-type",
            "mutation": "message=integer",
            "method": "POST",
            "path": "/api/v1/discussions/posts/{}/comments".format(post_id),
            "body": {"message": 7},
        },
        {
            "name": "comment-message-over-limit",
            "mutation": "message=10001 characters",
            "method": "POST",
            "path": "/api/v1/discussions/posts/{}/comments".format(post_id),
            "body": {"message": "c" * 10001},
        },
        {
            "name": "comment-parent-id-invalid",
            "mutation": "parentCommentId=not-a-UUID",
            "method": "POST",
            "path": "/api/v1/discussions/posts/{}/comments".format(post_id),
            "body": dict(valid_comment, parentCommentId="not-a-uuid"),
        },
        {
            "name": "comment-post-id-invalid",
            "mutation": "postId=not-a-UUID",
            "method": "POST",
            "path": "/api/v1/discussions/posts/not-a-uuid/comments",
            "body": valid_comment,
        },
    ]

    output_directory = os.path.dirname(output_file)
    if output_directory:
        os.makedirs(output_directory, exist_ok=True)
    status_counts = {}
    server_error_cases = []
    no_response_count = 0
    records = []
    with open(output_file, "w", encoding="utf-8") as output:
        for case in cases:
            started = time.monotonic()
            response = _send_zap_request(
                zap,
                base_url,
                case["method"],
                case["path"],
                case["body"],
                auth_headers,
            )
            status, reason = _response_status(response.get("responseHeader", ""))
            status_key = str(status) if status is not None else "no_response"
            status_counts[status_key] = status_counts.get(status_key, 0) + 1
            is_server_error = status is not None and 500 <= status < 600
            if is_server_error:
                server_error_cases.append(case["name"])
            if status is None:
                no_response_count += 1
            record = {
                "case": case["name"],
                "mutation": case["mutation"],
                "method": case["method"],
                "path": case["path"],
                "response_code": status,
                "response_status": reason,
                "server_error": is_server_error,
                "duration_ms": round((time.monotonic() - started) * 1000),
            }
            records.append(record)
            output.write(json.dumps(record) + "\n")
            output.flush()

    summary_file = os.path.splitext(output_file)[0] + "-summary.json"
    summary = {
        "application": kind,
        "target": base_url,
        "authentication_preflight_status": auth_status,
        "complete": True,
        "total_cases": len(records),
        "status_counts": status_counts,
        "server_error_count": len(server_error_cases),
        "server_error_cases": server_error_cases,
        "no_response_count": no_response_count,
        "results_file": os.path.basename(output_file),
    }
    with open(summary_file, "w", encoding="utf-8") as output:
        json.dump(summary, output, indent=2)
        output.write("\n")
    print(
        "Completed {} authenticated boundary-fuzz cases; {} HTTP 5xx responses. Results: {}".format(
            len(records), len(server_error_cases), output_file
        )
    )


def _history_record(message, base_url):
    request_header = message.get("requestHeader", "")
    request_line = request_header.splitlines()[0] if request_header else ""
    request_parts = request_line.split(" ", 2)
    method = request_parts[0] if len(request_parts) > 1 else None
    request_target = request_parts[1] if len(request_parts) > 1 else None
    url = message.get("url")
    if not url and request_target:
        target_parts = urllib.parse.urlsplit(request_target)
        url = (
            request_target
            if target_parts.scheme and target_parts.netloc
            else urllib.parse.urljoin(base_url + "/", request_target)
        )

    response_header = message.get("responseHeader", "")
    response_line = response_header.splitlines()[0] if response_header else ""
    status_match = re.match(r"^HTTP/\S+\s+(\d{3})(?:\s+(.*))?$", response_line)
    return {
        "message_id": message.get("id"),
        "history_id": message.get("historyId"),
        "timestamp": (
            message.get("timestamp")
            or message.get("timeStamp")
            or message.get("timeSentMillis")
        ),
        "method": method,
        "url": url,
        "response_code": int(status_match.group(1)) if status_match else None,
        "response_status": status_match.group(2) if status_match else None,
    }


def _export_http_history(zap, base_url, output_file):
    if not output_file:
        raise RuntimeError("ZAP_TRAFFIC_LOG_FILE must be configured.")
    output_directory = os.path.dirname(output_file)
    if output_directory:
        os.makedirs(output_directory, exist_ok=True)

    temporary_file = output_file + ".tmp"
    page_size = 100
    start = 0
    exported = 0
    try:
        with open(temporary_file, "w", encoding="utf-8") as output:
            while True:
                page = zap.core.messages(
                    baseurl=base_url,
                    start=start,
                    count=page_size,
                )
                if isinstance(page, str):
                    page = json.loads(page)
                if isinstance(page, list):
                    messages = page
                elif isinstance(page, dict):
                    messages = page.get("messages")
                else:
                    messages = None
                if not isinstance(messages, list):
                    raise RuntimeError("ZAP returned an invalid HTTP history page.")
                if not messages:
                    break
                for message in messages:
                    output.write(json.dumps(_history_record(message, base_url)) + "\n")
                exported += len(messages)
                start += len(messages)
                if len(messages) < page_size:
                    break
        os.replace(temporary_file, output_file)
    finally:
        if os.path.isfile(temporary_file):
            os.remove(temporary_file)
    print("Exported {} ZAP HTTP history messages to {}.".format(exported, output_file))


def zap_pre_shutdown(zap):
    kind = os.environ.get("ZAP_APP_KIND", "")
    base_url = os.environ.get("ZAP_TARGET_BASE_URL", "").rstrip("/")
    output_file = os.environ.get("ZAP_TRAFFIC_LOG_FILE", "")
    if kind not in {"functional", "secure"} or not base_url:
        raise RuntimeError("ZAP_APP_KIND and ZAP_TARGET_BASE_URL must be configured.")
    _export_http_history(zap, base_url, output_file)
