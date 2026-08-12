# Independent reproduction

This file is written by the claim author as a recipe, not as an independent result.

## Clean-room prerequisites

- `curl` with HTTPS support.
- A `pdftotext` that produces layout text (the authoring run used Poppler
  26.05.0). Any recent Poppler is acceptable; only the PDF hash is invariant.
- Python 3 standard library only. No third-party package, no network at run
  time for the checker, and no random seed.

## Commands

```bash
curl --proto '=https' --tlsv1.2 -L --fail --show-error \
  -o polymath8b-v4.pdf https://arxiv.org/pdf/1407.4897v4
shasum -a 256 polymath8b-v4.pdf
# expect 4085a675d4716db2b22e672d083d4e38262b88b37b8d05b06bcdceb7cb4086a7

pdftotext -layout polymath8b-v4.pdf polymath8b-v4.txt
python3 code/check_parity_citations.py polymath8b-v4.txt
```

## Expected observations

The checker exits 0 and prints `"ok": true` with `"required_phrases": 7` and
`"present": 7`. The phrase list is hardcoded in the script and corresponds to:

- Theorem 1.4(xii): `H1 <= 6` under `GEH[theta]` for all `0 < theta < 1`;
- the abstract statement that `H1 <= 6` is the best purely-sieve bound;
- Section 8's "informal and heuristic" label;
- the "parity barrier" of Selberg;
- the statement that no stronger-than-6 bound follows from (142)-(143);
- the statement that the same barrier prohibits a sieve-theoretic proof of the
  twin-prime conjecture;
- the bilinear escape hatch beyond the "linear" axioms.

The `input_sha256` printed by the checker is the hash of the extracted text and
may differ across pdftotext versions. The invariant check is that the PDF hash
above matches before extraction.

## Failure interpretation

- **Refutes the claim.** A missing required phrase on a text extracted from the
  correct PDF hash means the claim misquotes the source.
- **Environment mismatch, not refutation.** A different `input_sha256` while all
  seven phrases are still present, caused by a different pdftotext version. The
  phrase matching is what matters; the text hash is diagnostic only.
- **Not a proof check.** This recipe verifies transcription and scope language,
  not the mathematics of Theorem 1.4(xii) or the parity argument.
