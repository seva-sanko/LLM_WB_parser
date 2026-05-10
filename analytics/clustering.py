from collections import Counter


def cluster_texts(texts: list[str], max_clusters: int = 8) -> dict[int, list[str]]:
    if len(texts) < 4:
        return {0: texts}

    from sentence_transformers import SentenceTransformer
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score

    model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    embeddings = model.encode(texts, show_progress_bar=False)

    n_max = min(max_clusters, len(texts) // 3, 10)
    n_max = max(2, n_max)

    best_k, best_score = 2, -1.0
    for k in range(2, n_max + 1):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(embeddings)
        if len(set(labels)) < 2:
            continue
        score = float(silhouette_score(embeddings, labels))
        if score > best_score:
            best_score = score
            best_k = k

    km = KMeans(n_clusters=best_k, random_state=42, n_init=10)
    labels = km.fit_predict(embeddings)

    clusters: dict[int, list[str]] = {}
    for text, label in zip(texts, labels.tolist()):
        clusters.setdefault(label, []).append(text)

    return clusters


_STOPWORDS = {
    "не", "и", "в", "на", "с", "по", "за", "от", "до", "из", "к", "для",
    "что", "это", "как", "но", "а", "то", "все", "очень", "после", "при",
    "без", "или", "бы", "же", "уже", "если", "так", "вот", "ещё",
}


def cluster_label(texts: list[str]) -> str:
    words = []
    for t in texts:
        words.extend(t.lower().split())
    filtered = [w.strip(".,!?") for w in words if w not in _STOPWORDS and len(w) > 2]
    top = Counter(filtered).most_common(3)
    return ", ".join(w for w, _ in top)
