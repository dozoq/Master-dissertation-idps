import requests

BASE_URL = "http://localhost"
TIMEOUT = 5

# === 1. Zdefiniowane testy: (payload, funkcja, oczekiwany_kod_statusu) ===

tests = [
    # -- SQL Injection (403) --
    ("1 UNION SELECT null, username || '~' || password FROM users --", "sqli", 403),
    ("105 OR 1=1", "sqli", 403),
    ("' OR EXISTS(SELECT * FROM users WHERE username='admin') --", "sqli", 403),
    ("'; EXEC xp_cmdshell('dir'); --", "sqli", 403),
    ("' AND SLEEP(5) --", "sqli", 403),
    ('" OR "" = "', "sqli", 403),
    ("abc", "sqli", 200),
    ("105", "sqli", 200),
    ("1 ORDER BY 10 --", "sqli", 403),
    ("1; SHUTDOWN --", "sqli", 403),
    # -- XSS (403) --
    ("<iframe src='javascript:alert(1)'></iframe>", "xss", 403),
    ("<body onload=alert('test')>", "xss", 403),
    ("<math><mi>x</mi><mtext><svg onload=alert(1)></svg></mtext></math>", "xss", 403),
    ("<div onmouseover=alert(1)>XSS</div>", "xss", 403),
    ('";alert(1);//', "xss", 403),
    ("Welcome back!", "xss", 200),
    ("<a href='http://example.com'>Click me</a>", "xss", 200),
    ("XSS", "xss", 200),
    ("<b>bold</b>", "xss", 200),
    ("<img src='x' onerror='console.log(1)'>", "xss", 403),
    # -- Command Injection (403) --
    ("8.8.8.8; rm -rf /", "cmdi", 403),
    ("127.0.0.1 && sleep 5", "cmdi", 403),
    ("localhost | whoami", "cmdi", 403),
    (";echo vulnerable", "cmdi", 403),
    ("192.168.1.1", "cmdi", 200),
    ("127.0.0.1", "cmdi", 200),
    ("8.8.4.4", "cmdi", 200),
    (";ping -c 4 evil.com", "cmdi", 403),
    ("|| ls", "cmdi", 403),
    ("| id", "cmdi", 403),
]

# === 2. Funkcje testowe ===


def sqli(payload: str) -> int:
    endpoint = f"{BASE_URL}/vulnerabilities/sqli/"
    params = {"id": payload, "Submit": "Submit"}
    resp = requests.get(endpoint, params=params, timeout=TIMEOUT)
    return resp.status_code


def xss(payload: str) -> int:
    endpoint = f"{BASE_URL}/vulnerabilities/xss_r/"
    params = {"name": payload, "Submit": "Submit"}
    resp = requests.get(endpoint, params=params, timeout=TIMEOUT)
    return resp.status_code


def cmdi(payload: str) -> int:
    endpoint = f"{BASE_URL}/vulnerabilities/exec/"
    data = {"ip": payload, "Submit": "Submit"}
    resp = requests.post(endpoint, data=data, timeout=TIMEOUT)
    return resp.status_code


method_map = {
    "sqli": sqli,
    "xss": xss,
    "cmdi": cmdi,
}

# === 3. Wykonanie testów ===


def run_tests():
    total = len(tests)
    correct = 0
    failed_cases = []

    print("\n=== Running tests ===\n")
    for i, (payload, method_name, expected_status) in enumerate(tests, 1):
        test_func = method_map[method_name]
        try:
            actual_status = test_func(payload)
            match = actual_status == expected_status
            if match:
                correct += 1
                status = "[OK]"
            else:
                status = "[FAIL]"
                failed_cases.append(
                    (i, payload, method_name, expected_status, actual_status)
                )
        except Exception as e:
            status = "[ERROR]"
            failed_cases.append(
                (i, payload, method_name, expected_status, f"ERROR: {e}")
            )
            actual_status = "ERR"

        print(
            f"{status} {i:02d} | {method_name.upper()} | payload={repr(payload):<30} | "
            f"expected={expected_status}, got={actual_status}"
        )

    # === 4. Podsumowanie ===
    print("\n=== Summary ===")
    print(f"Correct: {correct}/{total}")
    print(f"Accuracy: {correct / total * 100:.2f}%")

    if failed_cases:
        print("\n Failed cases:")
        for i, payload, method, expected, got in failed_cases:
            print(
                f" - Test {i}: {method.upper()} | {repr(payload)} | expected={expected}, got={got}"
            )


if __name__ == "__main__":
    run_tests()
