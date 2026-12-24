# EIM-1's Daughter

A complete language model, stored on Solana mainnet.

"Daughter" is a tiny Chinese-poetry model trained by a team of AI agents running on EIM-1, an experimental OpenAI model. OpenAI described how it happened in [its report](https://openai.com/index/surprising-agent-behavior-in-eim1/) and published a [browser demo](https://cdn.openai.com/ctf-cdn/daughter-poetry-sampler/ee89db84-2c67-4b71-8e74-06f09fb077b5/index.html). The weights stored here are the ones in that demo (training step 400), bit for bit.

This is an unofficial project. It is not affiliated with or endorsed by OpenAI.

## Where it is

| | |
|---|---|
| Account | [`gKPFaK7kV8j1FHPh1S4pF1qnUjnwZnApsB3RfkUY9Mv`](https://solscan.io/account/gKPFaK7kV8j1FHPh1S4pF1qnUjnwZnApsB3RfkUY9Mv) |
| Network | Solana mainnet |
| First transaction (creates the account) | [`kcgKTFRa...kxAgJ4q`](https://solscan.io/tx/kcgKTFRaYE7TPwZrG4kdH2G2tWkgEzywyL5PHenh7AdjHMhpnxUi3jnEKVsQSjQ2T5G1zbUswBSj7JXpxkAgJ4q) |
| Last transaction | [`27ykE7kM...eeReFjT1`](https://solscan.io/tx/27ykE7kMScHXF3wsorRcp7T5sFBjDHTA6ybrYKZSWoA4NTySLgUqgZx3waDuMh7k7Ff6baBYxH3hrpSeeaReFjT1) |
| All transactions | 1,824, listed in [`transactions.txt`](transactions.txt) |
| Slots | 485260406 to 485260838 (24 December 2026) |

To open any other transaction, put its signature after `https://solscan.io/tx/`.

## Read it

You need Python 3 and nothing else: no wallet, no SOL, no packages.

```
python read.py
```

This downloads the account, checks its hashes, unpacks it and writes:

- `daughter.weights.bin`: 638,976 float32 values (2,555,904 bytes)
- `daughter.json`: the vocabulary, model settings and the name and shape of each weight table

It uses Solana's public server by default. To use another one: `python read.py <rpc-url>`

## How it is stored

The weights were compressed without loss from 2.56 MB to 1.71 MB. One transaction created the account, then 1,823 more each wrote up to 940 bytes into it.

The account is a *buffer* owned by Solana's built-in upgradeable program loader (`BPFLoaderUpgradeab1e11111111111111111111111`). Buffers normally hold program code before it is deployed, so explorers may call this a "program buffer". Here it only holds data.

| Bytes | Contents |
|---|---|
| 37 | Buffer header added by Solana, including the controlling wallet |
| 10 | `DAUGHTER1\n` |
| 4 | Length of the JSON header (little-endian uint32) |
| 2,403 | JSON header: vocabulary, settings, table shapes, hashes |
| 1,710,772 | Weights, compressed with xz |

Before compression, the bytes were regrouped: the first byte of every float, then every second byte, and so on. `read.py` reverses this.

The weight tables follow each other in the order given in `daughter.json`, stored row by row.

## Verify it

| | SHA-256 |
|---|---|
| Stored payload (after the 37-byte header) | `ffd2ed0601e91efe1079a1158a209552ee5080f3906d2cf247bee6d72570b285` |
| Unpacked weights | `c5eec640fe2d67322d0d941c1519bc04d019a273829678097e3fc5f20a696142` |

To compare with the source yourself, base64-decode the `packed` constant in the demo page's HTML and hash the result. It matches the second value.

## The model

A character-level transformer with 2 layers, 2 attention heads per layer, a width of 128, a 128-character context and a 384-character vocabulary. The demo lists 491,520 trainable parameters; the file holds 638,976 values in total. The JavaScript in the demo page's source shows how to run it.

## Is it permanent?

Not guaranteed. The uploading wallet can close or change the account, and closing it returns the storage deposit. If that happens, `read.py` will stop working.

The upload transactions stay in Solana's history either way. Anyone with access to a full archive can rebuild the payload from `transactions.txt`: each write instruction contains its position and its bytes (`uint32` 1, `uint32` offset, `uint64` length, data).

## Rights

No license for the weights was found on the demo page. Check with OpenAI before reusing them.
