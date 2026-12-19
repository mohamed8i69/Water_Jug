"""Run:  python main.py            (GUI)
         python main.py --console  (console)"""
import sys

from solver import ALGORITHMS, solve, validate


def console():
    try:
        caps, target = validate(input("Capacity of jug 1: "),
                                input("Capacity of jug 2: "),
                                input("Target amount: "))
    except ValueError as error:
        print(error)
        return
    results = [solve(n, caps, target) for n in ALGORITHMS]
    for r in results:
        print(f"\n--- {r['name']} ---")
        for i, (action, state, cost) in enumerate(r["path"]):
            print(f"{i:>3}. {action:<22} {state}  cost={cost}")
    print(f"\n{'Algorithm':<10}{'Steps':>7}{'Cost':>7}{'Expanded':>10}{'Time(ms)':>11}")
    for r in results:
        print(f"{r['name']:<10}{r['steps']:>7}{r['cost']:>7}"
              f"{r['expanded']:>10}{r['time']:>11.3f}")


if __name__ == "__main__":
    if "--console" in sys.argv:
        console()
    else:
        from gui import run
        run()  