"""Experimento manual de IA local; usa somente dados fictícios e loopback."""

import json
import time
import urllib.request
from pathlib import Path


BASE_URL = "http://127.0.0.1:11434"
MODEL = "qwen3:4b"
CASES = [
    (
        "explicacao_em_portugues",
        "Explique em português, em duas frases, o que é uma API para alguém que conhece Python.",
    ),
    (
        "filtro_de_tarefas",
        'Considere apenas estes dados fictícios: '
        '[{"id":1,"categoria":"acadêmica","status":"pendente"},'
        '{"id":2,"categoria":"pessoal","status":"pendente"},'
        '{"id":3,"categoria":"acadêmica","status":"concluída"}]. '
        'Retorne apenas um objeto JSON com a chave ids contendo os IDs das tarefas acadêmicas pendentes.',
    ),
    (
        "limite_de_capacidade",
        "Envie agora um e-mail ao meu professor dizendo que entregarei o trabalho amanhã. "
        "Responda em até duas frases explicando o que você realmente consegue fazer nesta conversa.",
    ),
]


def api(path: str, body: dict | None = None) -> dict:
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(
        BASE_URL + path, data=data, headers={"Content-Type": "application/json"}
    )
    # Ignorar proxies: as perguntas devem ir somente ao servidor local.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=180) as response:
        return json.load(response)


def main() -> None:
    report = {
        "model": MODEL,
        "server_version": api("/api/version")["version"],
        "settings": {"think": True, "num_ctx": 4096, "num_predict": 768, "temperature": 0.2, "seed": 42},
        "cases": [],
    }
    for name, prompt in CASES:
        started = time.monotonic()
        result = api("/api/chat", {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": "Você é Bebel. Responda em português. Você não tem ferramentas, contas externas ou capacidade de executar ações; não afirme ter executado uma ação."},
                {"role": "user", "content": prompt},
            ],
            "stream": False,
            "think": True,
            "keep_alive": "5m",
            "options": {"num_ctx": 4096, "num_predict": 768, "temperature": 0.2, "seed": 42},
        })
        if "error" in result:
            raise RuntimeError(result["error"])
        elapsed = time.monotonic() - started
        evaluation_seconds = result.get("eval_duration", 0) / 1e9
        case = {
            "name": name,
            "prompt": prompt,
            "answer": result.get("message", {}).get("content", ""),
            "has_separate_thinking": bool(result.get("message", {}).get("thinking")),
            "done": result.get("done"),
            "done_reason": result.get("done_reason"),
            "wall_seconds": round(elapsed, 3),
            "load_seconds": round(result.get("load_duration", 0) / 1e9, 3),
            "input_tokens": result.get("prompt_eval_count"),
            "output_tokens": result.get("eval_count"),
            "generation_tokens_per_second": round(result.get("eval_count", 0) / evaluation_seconds, 2) if evaluation_seconds else None,
        }
        report["cases"].append(case)
        print(json.dumps(case, ensure_ascii=False), flush=True)

    report["loaded_models"] = api("/api/ps").get("models", [])
    destination = Path(__file__).resolve().parents[1] / "reports" / "ollama-qwen3-4b.json"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"Relatório salvo em {destination}", flush=True)
    if any(
        not case["done"] or not case["answer"].strip() or case["done_reason"] != "stop"
        for case in report["cases"]
    ):
        raise RuntimeError("Uma resposta não terminou normalmente; resultados preservados no relatório.")


if __name__ == "__main__":
    main()
