def zap_active_scan(zap, target, policy):
    result = zap.ascan.disable_all_scanners(scanpolicyname=policy)
    if result != "OK":
        raise RuntimeError("Could not reset the scan policy")

    result = zap.ascan.enable_scanners(
        "40018", scanpolicyname=policy
    )
    if result != "OK":
        raise RuntimeError("Could not enable the SQL injection rule")

    target = "http://ya-da-test:10000/api/products?q=coat"
    print("Active scan: SQL injection (40018)", flush=True)
    print(f"Active scan target: {target}", flush=True)
    return zap, target, policy