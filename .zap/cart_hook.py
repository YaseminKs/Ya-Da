from urllib.parse import urlsplit


def zap_active_scan(zap, target, policy):
    authenticated = False

    messages = zap.core.messages(
        baseurl="http://ya-da-test:10000/api/cart",
        start=0,
        count=100
    )

    for message in messages:
        request = message.get("requestHeader", "").split()
        response = message.get("responseHeader", "").split()

        if len(request) >= 2 and len(response) >= 2:
            method = request[0]
            path = urlsplit(request[1]).path
            status = response[1]

            print(f"{method} {path}: HTTP {status}", flush=True)

            if method == "GET" and path == "/api/cart" and status == "200":
                authenticated = True

    if not authenticated:
        raise RuntimeError("Authenticated cart access failed")

    zap.ascan.disable_all_scanners(scanpolicyname=policy)
    zap.ascan.enable_scanners("40018", scanpolicyname=policy)

    print("Authenticated cart access confirmed", flush=True)
    return zap, target, policy