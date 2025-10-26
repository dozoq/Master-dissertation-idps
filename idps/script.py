import os
import pandas as pd
from mitmproxy import http
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


class AIIDS:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        self.model = LogisticRegression()
        self.train()

    def train(self):
        data_path = os.path.join("Data", "Attacks.csv")

        if not os.path.exists(data_path):
            print(f"[AIIDS] Plik treningowy nie znaleziony: {data_path}")
            return

        try:
            df = pd.read_csv(data_path)
            if "Query" not in df.columns or "Label" not in df.columns:
                raise ValueError("CSV musi zawierać kolumny 'Query' i 'Label'")
            queries = df["Query"].astype(str).tolist()
            labels = df["Label"].astype(int).tolist()

            X = self.vectorizer.fit_transform(queries)
            self.model.fit(X, labels)

            print(f"[AIIDS] Model przetrenowany na {len(labels)} próbkach.")
        except Exception as e:
            print(f"[AIIDS] Błąd podczas trenowania: {e}")

    def predict(self, text):
        try:
            vec = self.vectorizer.transform([text])
            prediction = self.model.predict(vec)[0]
            return prediction == 1
        except Exception as e:
            print(f"[AIIDS] Błąd predykcji: {e}")
            return False

    def request(self, flow: http.HTTPFlow):
        params = {}

        # GET params
        for key, value in flow.request.query.items(multi=True):
            params.setdefault(key, []).append(value)

        # POST params (jeśli są)
        if flow.request.method == "POST":
            try:
                for key, value in flow.request.urlencoded_form.items(multi=True):
                    params.setdefault(key, []).append(value)
            except Exception:
                pass  # np. brak form-urlencoded

        print(f"[AIIDS] Otrzymano zapytanie: {params}")

        for key, values in params.items():
            for value in values:
                if self.predict(value):
                    print(f"[AIIDS] Wykryto SQLi w polu '{key}': {value}")
                    flow.response = http.Response.make(
                        403,
                        b"Zablokowane przez AI IDPS: wykryto podejrzane zapytanie SQL",
                        {"Content-Type": "text/plain"},
                    )
                    return


addons = [AIIDS()]
