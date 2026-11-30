import json
import statistics
import subprocess
import time
from urllib.error import URLError
from urllib.request import Request, urlopen


def benchmark(url, text, runs=100):
    request_body = json.dumps({"text": text}).encode("utf-8")
    timings = []
    for _ in range(runs):
        request = Request(
            url,
            data=request_body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        start = time.perf_counter()
        with urlopen(request, timeout=60) as response:
            result = json.load(response)
            if response.status != 200:
                raise RuntimeError(f"Request failed: {response.status} {result}")
        timings.append((time.perf_counter() - start) * 1000)
    return statistics.mean(timings), result


def image_size(image):
    result = subprocess.run(
        ["docker", "image", "inspect", image, "--format", "{{.Size}}"],
        capture_output=True,
        check=False,
        text=True,
    )
    if result.returncode:
        detail = result.stderr.strip() or "image not found"
        return None, detail
    return int(result.stdout.strip()) / (1024 * 1024), None


services = {
    "PyTorch compiled": ("http://localhost:18001/infer", "lab07-pytorch:local"),
    "ONNX Runtime": ("http://localhost:18002/infer", "lab07-onnx:local"),
}
text = "Compare PyTorch and ONNX Runtime inference."

for name, (url, image) in services.items():
    try:
        average_ms, result = benchmark(url, text)
    except (URLError, TimeoutError) as error:
        raise SystemExit(
            f"{name} service is unavailable at {url}. "
            "Start both services with `docker compose up --build -d` first."
        ) from error
    size_mib, size_error = image_size(image)
    image_description = (
        f"{size_mib:.1f} MiB" if size_mib is not None else f"unavailable ({size_error})"
    )
    print(
        f"{name}: average HTTP response {average_ms:.2f} ms "
        f"over 100 requests; image {image_description}; "
        f"model inference {result['inference_ms']:.2f} ms"
    )
