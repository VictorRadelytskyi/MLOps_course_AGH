import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from transformers import AutoTokenizer

backend = os.environ["BACKEND"]
model_name = os.getenv(
    "MODEL_NAME", "sentence-transformers/multi-qa-mpnet-base-cos-v1"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)

if backend == "pytorch":
    import torch
    from transformers import AutoModel

    model = AutoModel.from_pretrained(model_name).eval()
    if os.getenv("TORCH_COMPILE", "1") == "1":
        model = torch.compile(model)

    sample_inputs = tokenizer("Warm-up request.", return_tensors="pt")
    with torch.inference_mode():
        model(**sample_inputs)

    def run_model(text):
        inputs = tokenizer(text, return_tensors="pt", truncation=True)
        start = time.perf_counter()
        with torch.inference_mode():
            outputs = model(**inputs)
        elapsed = (time.perf_counter() - start) * 1000
        return list(outputs.last_hidden_state.shape), elapsed

elif backend == "onnx":
    import onnxruntime as ort
    import numpy as np

    model_path = os.getenv("ONNX_MODEL", "/models/model_optimized.onnx")
    options = ort.SessionOptions()
    if os.getenv("ONNX_OPTIMIZED", "1") == "1":
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
    else:
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    session = ort.InferenceSession(
        model_path,
        sess_options=options,
        providers=["CPUExecutionProvider"],
    )

    def run_model(text):
        encoded = tokenizer(text, return_tensors="np", truncation=True)
        inputs = {
            "input_ids": np.asarray(encoded["input_ids"], dtype=np.int64),
            "attention_mask": np.asarray(encoded["attention_mask"], dtype=np.int64),
        }
        start = time.perf_counter()
        outputs = session.run(None, inputs)
        elapsed = (time.perf_counter() - start) * 1000
        return list(outputs[0].shape), elapsed

else:
    raise ValueError(f"Unsupported BACKEND: {backend!r}")


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/health":
            self._send_json(404, {"error": "Not found"})
            return
        self._send_json(200, {"status": "ok", "backend": backend})

    def do_POST(self):
        if self.path != "/infer":
            self._send_json(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length))
            text = payload["text"]
            if not isinstance(text, str) or not text.strip():
                raise ValueError("'text' must be a non-empty string")
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            self._send_json(400, {"error": str(error)})
            return

        shape, inference_ms = run_model(text)
        self._send_json(
            200,
            {"backend": backend, "output_shape": shape, "inference_ms": inference_ms},
        )

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}")


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    print(f"Serving {backend} on port {port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
