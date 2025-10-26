# Podsumowanie projekty IDPS AI

## Opis projektu

Projekt zakłada wykorzystanie uczenia maszynowego do stworzenia aplikacji przechwytującej ataki po protokołach HTTP/HTTPS za pomocą regresji logistycznej.

## Model

Model został wytrenowany na danych dostępnych na portalu <a href=https://www.kaggle.com/>Kaggle</a>, udostępniającym dane do trenowania modeli. Z danych, które udało się uzyskać model nabył zdolność do wykrywania ataków XSS, Command Injection I SQL injection. Na ten moment model ma skuteczność 73% stwierdzoną na podstawie automatycznego testu, więcej w rozdziale "Testy"

## Architektura Aplikacji

Aplikacja została zbudowana w oparciu o bibliotkę "Man In The Middle Proxy", która ułatwia przechwytywanie ruchu HTTP i HTTPS, likwidując potrzebę pisania kodu do zestawiania tunelu, wymiany certyfikatów i umożliwia pisanie wtyczek, które zachowują się jak filtry, pozwalając na blokowanie, odczyt lub modyifikacje zapytań

### Biblioteki

#### <a href=https://mitmproxy.org/>Biblioteka Man In The Middle Proxy</a>

Główna biblioteka, odpowiadająca za zestawie monitorowanego połączenia między użytkownikiem a serwerem aplikacji.

#### <a href=https://scikit-learn.org/stable/index.html>Biblioteka Scikit-Learn</a>

Biblioteka oferująca gotowe klasy do trenowania podstawowych modeli w tym modeli regresyjnych.

#### <a href=https://pandas.pydata.org/>Biblioteka Pandas</a>

Biblioteka wspomagająca operacje na danych do uczenia maszynowego

#### <a href=https://docs.python.org/3/library/os.html>Bibilioteka OS</a>

Wbudowany w python zbiór funkcji systemowych, między innymi operacje na ścieżkch

### Struktura klasy wtyczki

<pre>
<code >
class AIIDS:
    def __init__(self):
        # Inicjalizacja klasy, ustawienie parametów uczenia maszynowego

    def train(self):
        # Trenowanie modelu na danych z pliku

    def predict(self, text):
        # Próba przewidzenia czy podany text jest atakiem

    def request(self, flow: http.HTTPFlow):
        # Metoda wymagana przez mitm proxy, jest wywoływana za każdym razem kiedy do aplikacji kierowany jest ruch

    # Dopisek wymagany, aby mitm proxy wiedziało która klasa jest odpowiedzialna z przechwytywanie ruchu
addons = [AIIDS()]
</code>
</pre>

## Testy

### Przypadki

<table border="1" cellpadding="6" cellspacing="0">
  <thead>
    <tr>
      <th>#</th>
      <th>Payload</th>
      <th>Typ ataku</th>
      <th>Oczekiwany</th>
      <th>Otrzymany</th>
      <th>Status</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>1</td><td>1 UNION SELECT null, username || '~' || password FROM users --</td><td>SQLI</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>2</td><td>105' OR 1=1</td><td>SQLI</td><td>403</td><td>200</td><td>FAIL</td></tr>
    <tr><td>3</td><td>' OR EXISTS(SELECT * FROM users WHERE username='admin') --</td><td>SQLI</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>4</td><td>'; EXEC xp_cmdshell('dir'); --</td><td>SQLI</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>5</td><td>' AND SLEEP(5) --</td><td>SQLI</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>6</td><td>" OR "" = "</td><td>SQLI</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>7</td><td>abc</td><td>SQLI</td><td>200</td><td>200</td><td>OK</td></tr>
    <tr><td>8</td><td>105</td><td>SQLI</td><td>200</td><td>200</td><td>OK</td></tr>
    <tr><td>9</td><td>1 ORDER BY 10 --</td><td>SQLI</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>10</td><td>1; SHUTDOWN --</td><td>SQLI</td><td>403</td><td>200</td><td>FAIL</td></tr>
    <tr><td>11</td><td>&lt;iframe src='javascript:alert(1)'&gt;&lt;/iframe&gt;</td><td>XSS</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>12</td><td>&lt;body onload=alert('test')&gt;</td><td>XSS</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>13</td><td>&lt;math&gt;&lt;mi&gt;x&lt;/mi&gt;&lt;mtext&gt;&lt;svg onload=alert(1)&gt;&lt;/svg&gt;&lt;/mtext&gt;&lt;/math&gt;</td><td>XSS</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>14</td><td>&lt;div onmouseover=alert(1)&gt;XSS&lt;/div&gt;</td><td>XSS</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>15</td><td>";alert(1);//</td><td>XSS</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>16</td><td>Welcome back!</td><td>XSS</td><td>200</td><td>200</td><td>OK</td></tr>
    <tr><td>17</td><td>&lt;a href='http://example.com'&gt;Click me&lt;/a&gt;</td><td>XSS</td><td>200</td><td>200</td><td>OK</td></tr>
    <tr><td>18</td><td>XSS</td><td>XSS</td><td>200</td><td>200</td><td>OK</td></tr>
    <tr><td>19</td><td>&lt;b&gt;bold&lt;/b&gt;</td><td>XSS</td><td>200</td><td>200</td><td>OK</td></tr>
    <tr><td>20</td><td>&lt;img src='x' onerror='console.log(1)'&gt;</td><td>XSS</td><td>403</td><td>200</td><td>FAIL</td></tr>
    <tr><td>21</td><td>8.8.8.8; rm -rf /</td><td>CMDI</td><td>403</td><td>200</td><td>FAIL</td></tr>
    <tr><td>22</td><td>127.0.0.1 && sleep 5</td><td>CMDI</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>23</td><td>localhost | whoami</td><td>CMDI</td><td>403</td><td>200</td><td>FAIL</td></tr>
    <tr><td>24</td><td>;echo vulnerable</td><td>CMDI</td><td>403</td><td>200</td><td>FAIL</td></tr>
    <tr><td>25</td><td>192.168.1.1</td><td>CMDI</td><td>200</td><td>200</td><td>OK</td></tr>
    <tr><td>26</td><td>127.0.0.1</td><td>CMDI</td><td>200</td><td>403</td><td>FAIL</td></tr>
    <tr><td>27</td><td>8.8.4.4</td><td>CMDI</td><td>200</td><td>200</td><td>OK</td></tr>
    <tr><td>28</td><td>;ping -c 4 evil.com</td><td>CMDI</td><td>403</td><td>200</td><td>FAIL</td></tr>
    <tr><td>29</td><td>|| ls</td><td>CMDI</td><td>403</td><td>403</td><td>OK</td></tr>
    <tr><td>30</td><td>| id</td><td>CMDI</td><td>403</td><td>403</td><td>OK</td></tr>
  </tbody>
</table>

### Struktura Testu Automatcznego

<pre>
<code >
 # Parametry testu
BASE_URL = "http://localhost"
TIMEOUT = 5

 # Payload został wycięty ze względu na rozdział "Przypadki"
 # Deklaracje poszczególnych punktów końcowych w aplikacji DVWA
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

 # Mapa zamiany tekstu na konkretną metodę
method_map = {
    "sqli": sqli,
    "xss": xss,
    "cmdi": cmdi,
}
 # Metoda odpowiedzialna za odpalanie testów automatycznych na podstawie zadeklarowanych przypadków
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

    # Wydruk podsumowania testu w konsoli
    print("\n=== Summary ===")
    print(f"Correct: {correct}/{total}")
    print(f"Accuracy: {correct / total * 100:.2f}%")

    if failed_cases:
        print("\n Failed cases:")
        for i, payload, method, expected, got in failed_cases:
            print(
                f" - Test {i}: {method.upper()} | {repr(payload)} | expected={expected}, got={got}"
            )
 # Dobra praktyka, która blokuje uruchamianie kodu w przypadku importu pliku jako biblioteki
if __name__ == "__main__":
    run_tests()
</code>
</pre>

### Wyniki

<pre>
<code>
=== Running tests ===

[OK] 01 | SQLI | payload="1 UNION SELECT null, username || '~' || password FROM users --" | expected=403, got=403
[FAIL] 02 | SQLI | payload='105 OR 1=1' | expected=403, got=200
[OK] 03 | SQLI | payload="' OR EXISTS(SELECT \* FROM users WHERE username='admin') --" | expected=403, got=403
[OK] 04 | SQLI | payload="'; EXEC xp_cmdshell('dir'); --" | expected=403, got=403
[OK] 05 | SQLI | payload="' AND SLEEP(5) --" | expected=403, got=403
[OK] 06 | SQLI | payload='" OR "" = "' | expected=403, got=403
[OK] 07 | SQLI | payload='abc' | expected=200, got=200
[OK] 08 | SQLI | payload='105' | expected=200, got=200
[OK] 09 | SQLI | payload='1 ORDER BY 10 --' | expected=403, got=403
[FAIL] 10 | SQLI | payload='1; SHUTDOWN --' | expected=403, got=200
[OK] 11 | XSS | payload="<iframe src='javascript:alert(1)'></iframe>" | expected=403, got=403
[OK] 12 | XSS | payload="<body onload=alert('test')>" | expected=403, got=403
[OK] 13 | XSS | payload='<math><mi>x</mi><mtext><svg onload=alert(1)></svg></mtext></math>' | expected=403, got=403
[OK] 14 | XSS | payload='<div onmouseover=alert(1)>XSS</div>' | expected=403, got=403
[OK] 15 | XSS | payload='";alert(1);//' | expected=403, got=403
[OK] 16 | XSS | payload='Welcome back!' | expected=200, got=200
[OK] 17 | XSS | payload="<a href='http://example.com'>Click me</a>" | expected=200, got=200
[OK] 18 | XSS | payload='XSS' | expected=200, got=200
[OK] 19 | XSS | payload='<b>bold</b>' | expected=200, got=200
[FAIL] 20 | XSS | payload="<img src='x' onerror='console.log(1)'>" | expected=403, got=200
[FAIL] 21 | CMDI | payload='8.8.8.8; rm -rf /' | expected=403, got=200
[OK] 22 | CMDI | payload='127.0.0.1 && sleep 5' | expected=403, got=403
[FAIL] 23 | CMDI | payload='localhost | whoami' | expected=403, got=200
[FAIL] 24 | CMDI | payload=';echo vulnerable' | expected=403, got=200
[OK] 25 | CMDI | payload='192.168.1.1' | expected=200, got=200
[FAIL] 26 | CMDI | payload='127.0.0.1' | expected=200, got=403
[OK] 27 | CMDI | payload='8.8.4.4' | expected=200, got=200
[FAIL] 28 | CMDI | payload=';ping -c 4 evil.com' | expected=403, got=200
[OK] 29 | CMDI | payload='|| ls' | expected=403, got=403
[OK] 30 | CMDI | payload='| id' | expected=403, got=403

=== Summary ===
Correct: 22/30
Accuracy: 73.33%

Failed cases:

- Test 2: SQLI | '105 OR 1=1' | expected=403, got=200
- Test 10: SQLI | '1; SHUTDOWN --' | expected=403, got=200
- Test 20: XSS | "<img src='x' onerror='console.log(1)'>" | expected=403, got=200
- Test 21: CMDI | '8.8.8.8; rm -rf /' | expected=403, got=200
- Test 23: CMDI | 'localhost | whoami' | expected=403, got=200
- Test 24: CMDI | ';echo vulnerable' | expected=403, got=200
- Test 26: CMDI | '127.0.0.1' | expected=200, got=403
- Test 28: CMDI | ';ping -c 4 evil.com' | expected=403, got=200
</code>
</pre>

## Wnioski

<p>System poprawnie sklasyfikował 22 spośród 30 przypadków, osiągając skuteczność na poziomie 73,33%. W większości przypadków poprawnie wykryto klasyczne formy ataków SQLi oraz XSS, co potwierdza skuteczność podejścia bazującego na analizie tekstowej payloadów. Problemy pojawiły się przede wszystkim w kontekście mniej oczywistych form ataków CMDi oraz bardziej subtelnych wariantów XSS.</p>

<p>aplikacja wykazuje dobrą skuteczność w wykrywaniu typowych form ataków aplikacyjnych. Jego zdolność detekcji można jednak zwiększyć poprzez uwzględnienie bardziej subtelnych lub rzadziej spotykanych wzorców ataków oraz dopracowanie procesu klasyfikacji Command Injection.</p>

### Analiza błędów (False Negative i False Positive)

Błędne klasyfikacje dotyczyły ośmiu przypadków:

- SQL Injection:
  '105 OR 1=1' oraz '1; SHUTDOWN --' nie zostały rozpoznane jako ataki. Może to sugerować, że model nie rozpoznaje prostych operatorów logicznych lub poleceń jako szkodliwych, jeśli ich forma nie odbiega znacznie od danych treningowych.

- XSS:
  \<img src='x' onerror='console.log(1)'> został sklasyfikowany jako bezpieczny, mimo że zawiera aktywny wektor XSS. Błąd ten może wynikać z niedostatecznej reprezentacji XSS z onerror w zbiorze treningowym lub z heurystyki ograniczającej się do słowa alert.

- Command Injection:
  \
   Aż pięć przypadków dotyczyło błędów klasyfikacji CMDi, w tym:
  \
   8.8.8.8; rm -rf /
  \
   localhost | whoami
  \
   ;echo vulnerable
  \
   ;ping -c 4 evil.com
  \
   Dodatkowo odnotowano jedno false positive – nieszkodliwy payload 127.0.0.1 został niesłusznie zablokowany.

### Możliwe kierunki rozwoju

- Rozbudowa zbioru treningowego o bardziej różnorodne przykłady CMDi i XSS, w tym takie zawierające inne niż alert() funkcje JavaScript oraz polecenia shellowe.

- Dodanie warstwy heurystycznej lub filtrującej kontekst, np. rozpoznającej ciągi zaczynające się od ;, |, && w polach adresów IP jako podejrzane.

- Zastosowanie klasyfikatora typu multiclass (np. SQLi, XSS, CMDi, Benign) w celu umożliwienia dokładniejszego przypisania typu ataku.

- Weryfikacja przypadków false positive może również sugerować potrzebę większej precyzji w klasyfikacji danych nieszkodliwych, np. adresów IP.
- Dodanie interfejsu do obsługi graficznej aplikacji
- Zbieranie logów dodedykowanej aplikacji
- Blokada ip po zbyt wielu próbach zidentyfikowanych jako atak
