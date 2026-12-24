"""Read the Daughter language model from Solana mainnet. Read-only: no wallet, no key, no dependencies.
usage: python read.py [rpc-url]
Writes daughter.weights.bin (float32 little-endian) and daughter.json (vocabulary, config, table layout)."""
import sys, json, time, base64, hashlib, lzma, struct, urllib.request

ACCOUNT = "gKPFaK7kV8j1FHPh1S4pF1qnUjnwZnApsB3RfkUY9Mv"
PAYLOAD_SHA256 = "ffd2ed0601e91efe1079a1158a209552ee5080f3906d2cf247bee6d72570b285"
RPC = sys.argv[1] if len(sys.argv) > 1 else "https://api.mainnet-beta.solana.com"
STEP = 200_000

def fetch(offset):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "getAccountInfo", "params": [ACCOUNT, {
        "encoding": "base64", "commitment": "finalized", "dataSlice": {"offset": offset, "length": STEP}}]}).encode()
    for attempt in range(6):
        try:
            req = urllib.request.Request(RPC, body, {"content-type": "application/json", "user-agent": "daughter-reader"})
            reply = json.load(urllib.request.urlopen(req, timeout=60))
            if "result" in reply:
                break
        except OSError:
            pass
        time.sleep(2 ** attempt)
    else:
        sys.exit("The RPC server kept refusing. Try another: python read.py <rpc-url>")
    if reply["result"]["value"] is None:
        sys.exit("The account no longer exists (it may have been closed).")
    return base64.b64decode(reply["result"]["value"]["data"][0])

data = b""
while True:
    part = fetch(len(data))
    data += part
    print(f"\r{len(data):,} bytes", end="", flush=True)
    if len(part) < STEP:
        break
print()

payload = data[37:]                                  # skip the loader's 37-byte buffer header
assert hashlib.sha256(payload).hexdigest() == PAYLOAD_SHA256, "payload hash mismatch"
assert payload[:10] == b"DAUGHTER1\n"
n = struct.unpack_from("<I", payload, 10)[0]
header = json.loads(payload[14:14 + n])
planes = lzma.decompress(payload[14 + n:14 + n + header["body_bytes"]])
q = len(planes) // 4
weights = bytearray(len(planes))
for i in range(4):                                   # undo the byte-plane shuffle
    weights[i::4] = planes[i * q:(i + 1) * q]
assert hashlib.sha256(weights).hexdigest() == header["raw_sha256"], "weights hash mismatch"

open("daughter.weights.bin", "wb").write(weights)
with open("daughter.json", "w", encoding="utf-8") as f:
    json.dump(header, f, ensure_ascii=False, indent=1)
print(f"Verified. {len(weights) // 4:,} values -> daughter.weights.bin, metadata -> daughter.json")
