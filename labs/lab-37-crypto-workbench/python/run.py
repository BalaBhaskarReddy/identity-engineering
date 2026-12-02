"""Run every Lab 37 Python experiment and print a report. Exit status 1 if any experiment
did not behave as described. With --sizes FILE, also write measured key and output sizes
as JSON (the data behind Figure 4A.5)."""
import json
import sys

import cryptography

import workbench


def main(argv):
    print(f"Lab 37 Python workbench -- cryptography {cryptography.__version__}")
    failed = 0
    for fn in workbench.EXPERIMENTS:
        r = fn()
        failed += not r["ok"]
        print(f"{r['id']} {'PASS' if r['ok'] else 'FAIL'}  [{r['kind']}] {r['title']}")
        for k, v in r["facts"].items():
            print(f"      {k}: {v}")
    sizes = workbench.measure_sizes()
    print("\nMeasured sizes (bytes): algorithm | public key | signature or ciphertext/peer value")
    for s in sizes:
        print(f"  {s['alg']:<16} {s['public_key']:>6} {s['output']:>6}   {s['source']}")
    if "--sizes" in argv:
        path = argv[argv.index("--sizes") + 1]
        with open(path, "w") as f:
            json.dump({"cryptography": cryptography.__version__, "sizes": sizes}, f, indent=1)
        print(f"\nwrote {path}")
    print(f"\n{len(workbench.EXPERIMENTS) - failed}/{len(workbench.EXPERIMENTS)} experiments behaved as described")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
