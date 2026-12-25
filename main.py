import random
import time
from datetime import datetime

import matplotlib.pyplot as plt
import pandas as pd

DATASET_PATH = "flights.csv"
PLOT_PATH = "grafik_running_time.png"


def make_composite_key(year: int, month: int, day: int, flight_number: int) -> int:
    """Bentuk composite key integer: YYYYMMDD00000 + FLIGHT_NUMBER."""
    return (year * 10000 + month * 100 + day) * 100000 + flight_number


def load_and_preprocess(csv_path: str, max_rows: int | None = None) -> tuple[pd.DataFrame, list[int]]:
    """Preprocessing: baca CSV, buat composite key, lalu urutkan."""
    use_cols = [
        "YEAR",
        "MONTH",
        "DAY",
        "AIRLINE",
        "FLIGHT_NUMBER",
        "ORIGIN_AIRPORT",
        "DESTINATION_AIRPORT",
        "DEPARTURE_DELAY",
        "ARRIVAL_DELAY",
        "CANCELLED",
    ]
    print(f"Memuat dataset '{csv_path}' ...")
    t0 = time.perf_counter()

    df = pd.read_csv(
        csv_path,
        usecols=use_cols,
        nrows=max_rows,
        dtype={"ORIGIN_AIRPORT": str, "DESTINATION_AIRPORT": str},
        low_memory=False,
    )
    for col in ("YEAR", "MONTH", "DAY", "FLIGHT_NUMBER"):
        df[col] = df[col].astype("int64")

    df["COMPOSITE_KEY"] = (
        df["YEAR"] * 10000 + df["MONTH"] * 100 + df["DAY"]
    ) * 100000 + df["FLIGHT_NUMBER"]

    df = df.sort_values("COMPOSITE_KEY", kind="mergesort").reset_index(drop=True)
    # Ekstrak ke list Python murni agar benchmark tidak tercampur overhead pandas
    keys = df["COMPOSITE_KEY"].tolist()

    elapsed = time.perf_counter() - t0
    print(f"Selesai preprocessing {len(keys):,} baris dalam {elapsed:.2f} detik.\n")
    return df, keys


def binary_search_iterative(keys: list[int], target: int) -> tuple[int, int]:
    """Binary Search iteratif -> mengembalikan (indeks, jumlah_langkah)."""
    left, right = 0, len(keys) - 1
    steps = 0
    while left <= right:
        steps += 1
        mid = (left + right) // 2
        val = keys[mid]
        if val == target:
            return mid, steps
        elif val < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1, steps


def binary_search_recursive(
    keys: list[int], target: int, left: int, right: int, steps: int = 0
) -> tuple[int, int]:
    """Binary Search rekursif -> mengembalikan (indeks, jumlah_langkah)."""
    if left > right:
        return -1, steps
    steps += 1
    mid = (left + right) // 2
    val = keys[mid]
    if val == target:
        return mid, steps
    elif val < target:
        return binary_search_recursive(keys, target, mid + 1, right, steps)
    else:
        return binary_search_recursive(keys, target, left, mid - 1, steps)


def find_all_matches_from(keys: list[int], idx: int, target: int) -> list[int]:
    """Kumpulkan seluruh indeks jika terdapat duplikasi key (beda maskapai/segmen)."""
    if idx == -1:
        return []
    lo = idx
    while lo > 0 and keys[lo - 1] == target:
        lo -= 1
    hi = idx
    while hi < len(keys) - 1 and keys[hi + 1] == target:
        hi += 1
    return list(range(lo, hi + 1))


def measure_avg_ns(keys_sub: list[int], targets: list[int], recursive: bool) -> tuple[float, float]:
    """Ukur rata-rata waktu eksekusi (nanodetik) dan langkah."""
    n = len(keys_sub)
    # Warm-up
    if recursive:
        binary_search_recursive(keys_sub, targets[0], 0, n - 1)
    else:
        binary_search_iterative(keys_sub, targets[0])

    total_steps = 0
    start = time.perf_counter_ns()
    if recursive:
        for t in targets:
            _, s = binary_search_recursive(keys_sub, t, 0, n - 1)
            total_steps += s
    else:
        for t in targets:
            _, s = binary_search_iterative(keys_sub, t)
            total_steps += s
    elapsed_ns = time.perf_counter_ns() - start

    repeats = len(targets)
    return elapsed_ns / repeats, total_steps / repeats


def ask_algorithm() -> str:
    print("Pilih algoritma:")
    print("  1. Iteratif")
    print("  2. Rekursif")
    print("  3. Keduanya (Iteratif vs Rekursif)")
    choice = input("Masukkan pilihan [1/2/3]: ").strip()
    return {"1": "iteratif", "2": "rekursif", "3": "keduanya"}.get(choice, "keduanya")


def handle_specific_search(df: pd.DataFrame, keys: list[int]) -> None:
    date_str = input("Tanggal penerbangan (YYYY-MM-DD, mis. 2015-01-01): ").strip()
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        flight_no = int(input("Nomor penerbangan (mis. 98): ").strip())
    except ValueError:
        print("Format tanggal atau nomor penerbangan tidak valid.\n")
        return

    target = make_composite_key(dt.year, dt.month, dt.day, flight_no)
    algo = ask_algorithm()
    repeats = 1000  # pengulangan agar pembacaan waktu lebih stabil

    print(f"\nComposite Key dicari: {target}")
    idx_found = -1

    if algo in ("iteratif", "keduanya"):
        avg_ns, steps = measure_avg_ns(keys, [target] * repeats, recursive=False)
        idx_found, _ = binary_search_iterative(keys, target)
        print(f"[Iteratif] Indeks={idx_found}, Langkah={steps:.0f}, Rata-rata={avg_ns:.1f} ns")

    if algo in ("rekursif", "keduanya"):
        avg_ns, steps = measure_avg_ns(keys, [target] * repeats, recursive=True)
        idx_found, _ = binary_search_recursive(keys, target, 0, len(keys) - 1)
        print(f"[Rekursif] Indeks={idx_found}, Langkah={steps:.0f}, Rata-rata={avg_ns:.1f} ns")

    if idx_found == -1:
        print("Penerbangan tidak ditemukan pada dataset.\n")
        return

    matched_indices = find_all_matches_from(keys, idx_found, target)
    cols = [
        "YEAR", "MONTH", "DAY", "AIRLINE", "FLIGHT_NUMBER",
        "ORIGIN_AIRPORT", "DESTINATION_AIRPORT",
        "DEPARTURE_DELAY", "ARRIVAL_DELAY", "CANCELLED",
    ]
    print(f"\nDitemukan {len(matched_indices)} baris dengan key yang sama:")
    print(df.iloc[matched_indices][cols].to_string(index=False))
    print()


def handle_benchmark(keys: list[int]) -> tuple[list[dict], str]:
    algo = ask_algorithm()

    print("\nPilih skenario pengujian:")
    print("  1. Best Case (target tepat di tengah)")
    print("  2. Average Case (target acak yang ada di data)")
    print("  3. Worst Case (target tidak ditemukan)")
    sc_choice = input("Pilihan [1/2/3]: ").strip()
    scenario = {"1": "best", "2": "average", "3": "worst"}.get(sc_choice, "worst")

    default_sizes = "1,10,50,100,500,1000,10000,100000,1000000"
    raw_sizes = input(f"\nMasukkan variasi ukuran input (default: {default_sizes}): ").strip()
    if not raw_sizes:
        raw_sizes = default_sizes

    sizes = []
    for part in raw_sizes.split(","):
        try:
            val = int(part.strip())
            if 1 <= val <= len(keys):
                sizes.append(val)
            else:
                print(f"Ukuran {val:,} dilewati (di luar rentang 1..{len(keys):,}).")
        except ValueError:
            pass
    sizes = sorted(set(sizes))
    if not sizes:
        print("Tidak ada ukuran input valid.\n")
        return [], scenario

    raw_rep = input("Jumlah pengulangan per ukuran input (default: 5000): ").strip()
    repeats = int(raw_rep) if raw_rep.isdigit() and int(raw_rep) > 0 else 5000

    rng = random.Random(42)
    results = []

    print(f"\n=== TABEL PERBANDINGAN RUNNING TIME (Skenario: {scenario.upper()}, Repeats: {repeats}) ===")
    header = (
        f"{'Input Size (n)':>14} | {'Iter (ns)':>12} | {'Rek (ns)':>12} | "
        f"{'Selisih (Rek-Iter)':>18} | {'Langkah Iter':>12} | {'Langkah Rek':>11}"
    )
    print(header)
    print("-" * len(header))

    for n in sizes:
        keys_sub = keys[:n]
        if scenario == "best":
            targets = [keys_sub[(n - 1) // 2]] * repeats
        elif scenario == "average":
            targets = [keys_sub[rng.randrange(n)] for _ in range(repeats)]
        else:  # worst
            targets = [keys_sub[-1] + 1] * repeats

        iter_ns = iter_steps = None
        rec_ns = rec_steps = None

        if algo in ("iteratif", "keduanya"):
            iter_ns, iter_steps = measure_avg_ns(keys_sub, targets, recursive=False)
        if algo in ("rekursif", "keduanya"):
            rec_ns, rec_steps = measure_avg_ns(keys_sub, targets, recursive=True)

        diff_str = (
            f"{rec_ns - iter_ns:+.1f} ns"
            if (iter_ns is not None and rec_ns is not None)
            else "-"
        )
        print(
            f"{n:>14,} | "
            f"{f'{iter_ns:.1f}' if iter_ns is not None else '-':>12} | "
            f"{f'{rec_ns:.1f}' if rec_ns is not None else '-':>12} | "
            f"{diff_str:>18} | "
            f"{f'{iter_steps:.2f}' if iter_steps is not None else '-':>12} | "
            f"{f'{rec_steps:.2f}' if rec_steps is not None else '-':>11}"
        )

        results.append({
            "n": n,
            "iter_ns": iter_ns,
            "rec_ns": rec_ns,
            "iter_steps": iter_steps,
            "rec_steps": rec_steps,
        })

    print()
    return results, scenario


def plot_results(results: list[dict], scenario: str) -> None:
    if not results:
        print("Belum ada data benchmark. Jalankan Menu 2 terlebih dahulu.\n")
        return

    sizes = [r["n"] for r in results]
    iter_vals = [r["iter_ns"] for r in results]
    rec_vals = [r["rec_ns"] for r in results]

    plt.figure(figsize=(10, 5.5))
    if any(v is not None for v in iter_vals):
        plt.plot(sizes, iter_vals, marker="o", linewidth=2, label="Binary Search Iteratif")
    if any(v is not None for v in rec_vals):
        plt.plot(sizes, rec_vals, marker="s", linewidth=2, label="Binary Search Rekursif")

    plt.xscale("log")
    plt.xlabel("Ukuran Input (n) - Skala Logaritmik")
    plt.ylabel("Rata-rata Running Time (nanodetik)")
    plt.title(
        "Perbandingan Running Time Binary Search Iteratif vs Rekursif\n"
        f"(Dataset 2015 Flight Delays — Skenario {scenario.capitalize()} Case)"
    )
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(PLOT_PATH, dpi=300)
    print(f"Grafik disimpan ke '{PLOT_PATH}'.")
    plt.show()


def main() -> None:
    raw_limit = input(
        "Batas jumlah baris CSV yang dimuat (kosongkan = seluruh dataset ~5,8 juta baris): "
    ).strip()
    max_rows = int(raw_limit) if raw_limit.isdigit() and int(raw_rep := raw_limit) > 0 else None

    df, keys = load_and_preprocess(DATASET_PATH, max_rows=max_rows)
    last_results: list[dict] = []
    last_scenario = "worst"

    while True:
        print("=" * 60)
        print("ANALISIS KOMPLEKSITAS ALGORITMA — BINARY SEARCH PENERBANGAN")
        print("=" * 60)
        print("1. Cari Penerbangan Spesifik (Composite Key)")
        print("2. Benchmark & Tabel Perbandingan Running Time")
        print("3. Visualisasi Grafik Running Time")
        print("4. Keluar")
        choice = input("Pilih menu [1-4]: ").strip()
        print()

        if choice == "1":
            handle_specific_search(df, keys)
        elif choice == "2":
            last_results, last_scenario = handle_benchmark(keys)
        elif choice == "3":
            plot_results(last_results, last_scenario)
        elif choice == "4":
            print("Selesai.")
            break
        else:
            print("Pilihan tidak valid.\n")


if __name__ == "__main__":
    main()