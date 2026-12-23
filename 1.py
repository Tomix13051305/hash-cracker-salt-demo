import hashlib
import time
import os
import secrets
import string
import sys

DICTIONARY_FILE = "dictionary.txt"
TARGET_PASSWORD = "Vasara2024!"
SALT_CHARS = string.ascii_letters + string.digits + "!@#$%^&*"
SALT_LENGTH = 8
SALT_GUESSES_PER_WORD = 800
TIMEOUT_SECONDS = 15
CHART_FILE = "results_chart.png"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def gen_salt(length: int = SALT_LENGTH) -> str:
    return ''.join(secrets.choice(SALT_CHARS) for _ in range(length))


def sep(char="-", w=70):
    print("  " + char * w)


def header(title: str):
    print()
    print("  " + "=" * 70)
    print(f"  |  {title}")
    print("  " + "=" * 70)


def fmt_time(seconds: float) -> str:
    if seconds < 0.001:
        return f"{seconds*1_000_000:.1f} mikrosekundes"
    if seconds < 1:
        return f"{seconds*1000:.3f} milisekundes"
    if seconds < 60:
        return f"{seconds:.4f} sekundes"
    if seconds < 3600:
        return f"{seconds/60:.1f} minutes"
    if seconds < 86400:
        return f"{seconds/3600:.1f} stundas"
    if seconds < 365*86400:
        return f"{seconds/86400:.0f} dienas"
    years = seconds / (365*24*3600)
    if years < 1e6:
        return f"{years:,.0f} gadus"
    if years < 1e9:
        return f"{years/1e6:.2f} miljonus gadu"
    return f"{years/1e9:.2f} miljardus gadu"


def progress_bar(current, total, width=40):
    pct = current / total if total else 0
    done = int(pct * width)
    bar = "#" * done + "." * (width - done)
    sys.stdout.write(f"\r  [{bar}] {pct*100:5.1f}%  {current:>7}/{total} ")
    sys.stdout.flush()


def load_dictionary(path: str) -> list:
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def attack_rainbow_table(target_hash: str, wordlist: list) -> dict:
    header("UZBRUKUMS 0 - VARAVIKSNES TABULA (Rainbow Table) BEZ SALT")
    print(f"  Scenarijs  : Uzbrucejs ieprieks sagatavojis visu vardnicu hash tabulu")
    print(f"  Merka hash : {target_hash}")
    sep()

    print("  [Faze 1] Varaviksnes tabulas veidosana...")
    t_build_start = time.time()
    rainbow_table = {}
    for i, word in enumerate(wordlist):
        rainbow_table[sha256(word)] = word
        if (i + 1) % 500 == 0:
            progress_bar(i + 1, len(wordlist))
    progress_bar(len(wordlist), len(wordlist))
    t_build = time.time() - t_build_start
    print(f"\n  Tabula izveidota: {len(rainbow_table):,} ieraksti  [{fmt_time(t_build)}]")

    sep()

    print("  [Faze 2] Uzbrukums - hash lookup tabula...")
    t_attack_start = time.time()
    found = rainbow_table.get(target_hash)
    t_attack = time.time() - t_attack_start

    sep()
    if found:
        print(f"  PAROLE ATRASTA : '{found}'")
    print(f"  Tabulas veidosana  : {fmt_time(t_build)}")
    print(f"  Uzbrukuma laiks    : {fmt_time(t_attack)}  <- TULITEJS!")
    print(f"  Secinajums: Bez salt - varaviksnes tabula uzbruk ACUMIRKLIGI!")
    sep("=")

    return {
        "name": "Varaviksnes tabula\n(bez salt)",
        "found": found is not None,
        "attempts": 1,
        "time_s": t_attack,
        "build_time_s": t_build,
        "color": "#e74c3c"
    }


def attack_no_salt(target_hash: str, wordlist: list) -> dict:
    header("UZBRUKUMS 1 - VARDNICU UZBRUKUMS BEZ SALT")
    print(f"  Metode     : SHA-256 vardnicu meklesana")
    print(f"  Vardnica   : {len(wordlist):,} paroles")
    print(f"  Merka hash : {target_hash}")
    sep()
    print("  Uzbrukums sakts...")
    sep()

    found_pwd = None
    attempts = 0
    t_start = time.time()

    for word in wordlist:
        attempts += 1
        candidate = sha256(word)

        if attempts <= 15 or attempts > len(wordlist) - 5:
            mark = "[v]" if candidate == target_hash else "   "
            print(f"  {mark} [{attempts:>4}] '{word:<22}' -> {candidate[:32]}...")

        elif attempts == 16:
            print(f"      [....] ........  ({len(wordlist)-20:,} vardi izlaisti)")

        if candidate == target_hash:
            found_pwd = word
            break

    t_total = time.time() - t_start
    rate = attempts / t_total if t_total > 0 else 0

    sep()
    if found_pwd:
        print(f"  (*) PAROLE ATRASTA     : '{found_pwd}'")
    else:
        print(f"  Parole nav atrasta.")
    print(f"  Meginajumu skaits : {attempts:,}  (no {len(wordlist):,})")
    print(f"  Kopejais laiks    : {fmt_time(t_total)}")
    print(f"  Atrums            : {rate:,.0f} hash/sekunde")
    print(f"  Secinajums: Bez salt - parole uzlauzta ATRI!")
    sep("=")

    return {
        "name": "Vardnicu uzbrukums\n(bez salt)",
        "found": found_pwd is not None,
        "attempts": attempts,
        "time_s": t_total,
        "color": "#e67e22"
    }


def attack_with_unknown_salt(target_hash: str, wordlist: list) -> dict:
    header("UZBRUKUMS 2 - VARDNICU UZBRUKUMS AR SALT (SALT NEZINAMS)")
    print(f"  Metode     : SHA-256 + nejausa salt meklesana")
    print(f"  Vardnica   : {len(wordlist):,} paroles")
    print(f"  Salt garums : {SALT_LENGTH} simboli")
    print(f"  Meginajumi uz vardu : {SALT_GUESSES_PER_WORD:,}")
    print(f"  Teoretiska meklesanas telpa : {len(wordlist):,} x {len(SALT_CHARS)}^{SALT_LENGTH}")

    total_space = len(wordlist) * (len(SALT_CHARS) ** SALT_LENGTH)
    print(f"  = {total_space:,.0f} kombinaciju")
    sep()
    print(f"  Pilnu meklesanu apturesim pec {TIMEOUT_SECONDS}s - paradit merogu!")
    print(f"  Uzbrukums sakts...")
    sep()

    attempts = 0
    word_count = 0
    found_pwd = None
    t_start = time.time()
    last_print = t_start

    for word in wordlist:
        word_count += 1

        for _ in range(SALT_GUESSES_PER_WORD):
            attempts += 1
            salt_guess = gen_salt()
            candidate = sha256(salt_guess + word)

            if candidate == target_hash:
                found_pwd = word
                break

        if found_pwd:
            break

        now = time.time()
        elapsed = now - t_start

        if now - last_print >= 0.5:
            rate = attempts / elapsed if elapsed > 0 else 0
            remaining_attempts = (len(wordlist) - word_count) * SALT_GUESSES_PER_WORD
            eta = remaining_attempts / rate if rate > 0 else float('inf')
            sys.stdout.write(
                f"\r  [{word_count:>4}/{len(wordlist):>4} vardi] "
                f"{attempts:>8,} meginajumi | "
                f"{rate:>10,.0f} h/s | "
                f"ETA: {fmt_time(eta):>25}  "
            )
            sys.stdout.flush()
            last_print = now

        if elapsed >= TIMEOUT_SECONDS:
            break

    t_total = time.time() - t_start
    rate = attempts / t_total if t_total > 0 else 0

    full_ops = len(wordlist) * SALT_GUESSES_PER_WORD
    estimated_full = full_ops / rate if rate > 0 else float('inf')

    real_total_ops = len(wordlist) * (len(SALT_CHARS) ** SALT_LENGTH)
    estimated_real = real_total_ops / rate if rate > 0 else float('inf')

    print(f"\n")
    sep()
    if found_pwd:
        print(f"  PAROLE ATRASTA: '{found_pwd}'  (loti maz ticams scenarijs!)")
    else:
        print(f"  PAROLE NAV ATRASTA - uzbrukums apturets pec {fmt_time(t_total)}")

    print(f"")
    print(f"  Faktiskie meginajumi  : {attempts:>12,}")
    print(f"  Faktiski pateretais laiks : {fmt_time(t_total)}")
    print(f"  Faktiskais atrums     : {rate:>12,.0f} hash/sekunde")
    print(f"")
    sep()
    print(f"  EKSTRAPOLACIJA (ja uzbrukumu turpinatu):")
    print(f"")
    print(f"  Ar {SALT_GUESSES_PER_WORD:,} salt meginajumiem uz vardu:")
    print(f"    Kopa meginajumi : {full_ops:>15,}")
    print(f"    Aptuveni laiks  : {fmt_time(estimated_full):>25}")
    print(f"")
    print(f"  Ar REALU salt telpu ({len(SALT_CHARS)}^{SALT_LENGTH} = {len(SALT_CHARS)**SALT_LENGTH:,} salt varianti):")
    print(f"    Kopa meginajumi : {real_total_ops:>15,.0f}")
    print(f"    Aptuveni laiks  : {fmt_time(estimated_real):>25}  <- PRAKTISKI NEIESPEJAMI!")
    print(f"")
    print(f"  Secinajums: AR SALT - vardnicu uzbrukums ir BEZJEDZIGS!")
    sep("=")

    return {
        "name": f"Vardnicu uzbrukums\n(salt nezinams,\n{SALT_GUESSES_PER_WORD} min.)",
        "found": found_pwd is not None,
        "attempts": attempts,
        "time_s": t_total,
        "rate": rate,
        "estimated_full_time": estimated_full,
        "estimated_real_time": estimated_real,
        "color": "#27ae60"
    }


def bcrypt_demo(password: str, rate_no_salt: float):
    header("BCRYPT DEMONSTRACIJA - Salidzinajums ar SHA-256")
    try:
        import bcrypt

        print(f"  Parole: '{password}'")
        sep()

        n = 100_000
        t0 = time.time()
        for _ in range(n):
            sha256(password)
        sha_time_per = (time.time() - t0) / n

        print(f"  SHA-256  (bez salt):")
        print(f"    {n:,} aprekini    : {fmt_time(time.time()-t0)}")
        print(f"    1 aprekins      : {sha_time_per*1e6:.4f} mikrosekundes")
        print(f"    Atrums          : {1/sha_time_per:,.0f} hash/sekunde")

        sep()

        print(f"  bcrypt (rounds=12, automatisks salt):")
        t0 = time.time()
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))
        bcrypt_time = time.time() - t0

        print(f"    1 aprekins      : {fmt_time(bcrypt_time)}")
        print(f"    Atrums          : {1/bcrypt_time:.1f} hash/sekunde")

        slowdown = bcrypt_time / sha_time_per
        print(f"    bcrypt ir {slowdown:,.0f}x LENAKS par SHA-256")

        sep()

        wordlist_size = 4500
        sha_crack_time = wordlist_size * sha_time_per
        bcrypt_crack_time = wordlist_size * bcrypt_time

        print(f"  Ko tas nozime uzbrukuma ({wordlist_size:,} parolu vardnica)?")
        print(f"    SHA-256 vardnicu uzbrukums  : {fmt_time(sha_crack_time)}")
        print(f"    bcrypt  vardnicu uzbrukums  : {fmt_time(bcrypt_crack_time)}")

        full_ops = wordlist_size * (len(SALT_CHARS) ** SALT_LENGTH)
        bcrypt_full = full_ops * bcrypt_time
        print(f"")
        print(f"  Pilna salt meklesana ar bcrypt ({full_ops:.2e} op.):")
        print(f"    Aptuveni laiks : {fmt_time(bcrypt_full)}")
        print(f"    <- PILNIGI NEIESPEJAMI!")

        sep("=")

        return bcrypt_time

    except ImportError:
        print("  (!) pip install bcrypt - bcrypt nav instalets, izlaizam.")
        sep("=")
        return None


def save_chart(r0, r1, r2, bcrypt_time=None):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches
        import numpy as np

        fig = plt.figure(figsize=(16, 10))
        fig.patch.set_facecolor("#0d1117")

        title_color = "#e6edf3"
        grid_color = "#30363d"
        text_color = "#8b949e"
        accent = "#58a6ff"

        fig.suptitle(
            "Vardnicu uzbrukuma simulacija: SHA-256 bez salt vs ar salt\n"
            f"Vardnica: 4 500 paroles  |  Merka parole: pozicija #4500",
            fontsize=14, color=title_color, fontweight="bold", y=0.98
        )

        ax1 = fig.add_subplot(2, 2, 1)
        ax1.set_facecolor("#161b22")

        labels = ["Varaviksnes\ntabula\n(bez salt)", "Vardnicu\nuzbrukums\n(bez salt)", f"Vardnicu\nuzbrukums\n(salt nezinams\n{SALT_GUESSES_PER_WORD} min.)"]
        times = [r0["time_s"], r1["time_s"], r2["time_s"]]
        colors = ["#e74c3c", "#e67e22", "#27ae60"]
        bars1 = ax1.bar(labels, times, color=colors, edgecolor="#30363d", linewidth=0.5, width=0.55)

        ax1.set_yscale("log")
        ax1.set_title("Uzbrukuma ilgums (log skala, sekundes)", color=title_color, fontsize=10, pad=10)
        ax1.set_ylabel("Laiks (sekundes)", color=text_color, fontsize=9)
        ax1.tick_params(colors=text_color)
        ax1.set_facecolor("#161b22")
        for spine in ax1.spines.values():
            spine.set_edgecolor(grid_color)
        ax1.yaxis.grid(True, color=grid_color, linestyle="--", alpha=0.5)
        ax1.set_axisbelow(True)

        for bar, t in zip(bars1, times):
            ax1.text(bar.get_x() + bar.get_width()/2,
                     bar.get_height() * 1.3,
                     fmt_time(t), ha="center", va="bottom",
                     color=title_color, fontsize=8, fontweight="bold")

        ax2 = fig.add_subplot(2, 2, 2)
        ax2.set_facecolor("#161b22")

        attempts = [r0["attempts"], r1["attempts"], r2["attempts"]]
        bars2 = ax2.bar(labels, attempts, color=colors, edgecolor="#30363d", linewidth=0.5, width=0.55)
        ax2.set_yscale("log")
        ax2.set_title("Meginajumu skaits (log skala)", color=title_color, fontsize=10, pad=10)
        ax2.set_ylabel("Meginajumi", color=text_color, fontsize=9)
        ax2.tick_params(colors=text_color)
        ax2.set_facecolor("#161b22")
        for spine in ax2.spines.values():
            spine.set_edgecolor(grid_color)
        ax2.yaxis.grid(True, color=grid_color, linestyle="--", alpha=0.5)
        ax2.set_axisbelow(True)

        for bar, a in zip(bars2, attempts):
            ax2.text(bar.get_x() + bar.get_width()/2,
                     bar.get_height() * 1.3,
                     f"{a:,}", ha="center", va="bottom",
                     color=title_color, fontsize=8, fontweight="bold")

        ax3 = fig.add_subplot(2, 2, 3)
        ax3.set_facecolor("#161b22")

        ext_times = [
            r1["time_s"],
            r2.get("estimated_full_time", 60),
            r2.get("estimated_real_time", 1e12),
        ]
        ext_labels = [
            "Bez salt\n(faktiskais)",
            f"Ar salt\n({SALT_GUESSES_PER_WORD} min.)\n(ekstrapolets)",
            f"Ar REALU\nsalt telpu\n({len(SALT_CHARS)}^{SALT_LENGTH})\n(ekstrapolets)"
        ]
        ext_colors = ["#e67e22", "#f39c12", "#27ae60"]
        bars3 = ax3.bar(ext_labels, ext_times, color=ext_colors, edgecolor="#30363d", linewidth=0.5, width=0.55)
        ax3.set_yscale("log")
        ax3.set_title("Pilnas uzbrukuma laika ekstrapolacija", color=title_color, fontsize=10, pad=10)
        ax3.set_ylabel("Laiks (sekundes)", color=text_color, fontsize=9)
        ax3.tick_params(colors=text_color, labelsize=8)
        ax3.set_facecolor("#161b22")
        for spine in ax3.spines.values():
            spine.set_edgecolor(grid_color)
        ax3.yaxis.grid(True, color=grid_color, linestyle="--", alpha=0.5)
        ax3.set_axisbelow(True)

        for bar, t in zip(bars3, ext_times):
            ax3.text(bar.get_x() + bar.get_width()/2,
                     bar.get_height() * 2,
                     fmt_time(t), ha="center", va="bottom",
                     color=title_color, fontsize=7, fontweight="bold")

        ax4 = fig.add_subplot(2, 2, 4)
        ax4.set_facecolor("#161b22")
        ax4.axis("off")
        for spine in ax4.spines.values():
            spine.set_edgecolor(grid_color)

        ratio = r2["time_s"] / r1["time_s"] if r1["time_s"] > 0 else 0

        summary = (
            f"SECINAJUMU KOPSAVILKUMS\n"
            f"{'-'*42}\n\n"
            f"  Varaviksnes tabulas uzbrukums (bez salt)\n"
            f"    Tabulas veidosana : {fmt_time(r0['build_time_s'])}\n"
            f"    Uzbrukuma laiks   : {fmt_time(r0['time_s'])}\n\n"
            f"  Vardnicu uzbrukums (bez salt)\n"
            f"    Meginajumi  : {r1['attempts']:,}\n"
            f"    Laiks       : {fmt_time(r1['time_s'])}\n\n"
            f"  Vardnicu uzbrukums (salt nezinams)\n"
            f"    Meginajumi  : {r2['attempts']:,} ({TIMEOUT_SECONDS}s)\n"
            f"    Faktiskais atrums : {r2.get('rate',0):,.0f} h/s\n"
            f"    Reala laika ekstr.: {fmt_time(r2.get('estimated_real_time',0))}\n\n"
            f"{'-'*42}\n"
            f"  Laika atskiriba (simulacija): x{ratio:,.0f}\n"
            f"  Salt aizsardziba: LOTI EFEKTIVA\n"
            f"{'-'*42}\n"
            f"  HIPOTEZE APSTIPRINATA:\n"
            f"    Hash + Salt -> uzbrukums praktiski\n"
            f"    neiespejams."
        )

        ax4.text(0.04, 0.97, summary,
                 transform=ax4.transAxes,
                 fontsize=8.5, color=title_color,
                 verticalalignment="top",
                 fontfamily="monospace",
                 linespacing=1.5)

        plt.tight_layout(rect=[0, 0, 1, 0.95])
        plt.savefig(CHART_FILE, dpi=150, bbox_inches="tight",
                    facecolor="#0d1117")
        plt.close()
        print(f"\n  [chart] Grafiks saglabats: {CHART_FILE}")
        return True

    except ImportError:
        print("  (!) pip install matplotlib - nav instalets.")
        return False


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    print()
    print("  " + "=" * 70)
    print("  |      VARDNICU UZBRUKUMS UN AIZSARDZIBA AR HASH + SALT")
    print("  |      Praktiska dala - Python simulacija")
    print("  " + "=" * 70)

    if not os.path.exists(DICTIONARY_FILE):
        print(f"\n  Kluda: '{DICTIONARY_FILE}' nav atrasts!")
        return

    wordlist = load_dictionary(DICTIONARY_FILE)
    print(f"\n  Vardnica ieladeta : {len(wordlist):,} paroles")
    print(f"  Merka parole      : '{TARGET_PASSWORD}'")
    pos = wordlist.index(TARGET_PASSWORD) + 1 if TARGET_PASSWORD in wordlist else 'N/A'
    print(f"  Pozicija vardnica : #{pos}")

    target_hash_no_salt = sha256(TARGET_PASSWORD)
    real_salt = gen_salt()
    target_hash_salted = sha256(real_salt + TARGET_PASSWORD)

    print(f"\n  SHA-256 (bez salt)  : {target_hash_no_salt}")
    print(f"  Realais salt        : '{real_salt}'")
    print(f"  SHA-256 (ar salt)   : {target_hash_salted}")
    print(f"\n  (!) Uzbrukuma simulacija sakas. Ludzu uzgaidiet...")

    input("\n  Nospiediet ENTER, lai saktu simulaciju...")

    r0 = attack_rainbow_table(target_hash_no_salt, wordlist)
    input("\n  ENTER -> turpinat uz uzbrukumu 1...")

    r1 = attack_no_salt(target_hash_no_salt, wordlist)
    input("\n  ENTER -> turpinat uz uzbrukumu 2 (lens, ~15s)...")

    r2 = attack_with_unknown_salt(target_hash_salted, wordlist)

    rate = r1.get("time_s", 1) / r1.get("attempts", 1)
    rate_per_sec = 1 / rate if rate > 0 else 0
    bcrypt_time = bcrypt_demo(TARGET_PASSWORD, rate_per_sec)

    header("3.3. REZULTATU GRAFIKS")
    save_chart(r0, r1, r2, bcrypt_time)

    header("3.3. KOPSAVILKUMA TABULA")
    print(f"  {'Metode':<35} {'Atrasta':>8} {'Megin.':>10} {'Laiks':>25}")
    sep()
    for r in [r0, r1, r2]:
        found_s = "JA " if r["found"] else "NE "
        name = r["name"].replace('\n', ' ')
        print(f"  {name:<35} {found_s:>8} {r['attempts']:>10,} {fmt_time(r['time_s']):>25}")
    sep("=")

    print(f"\n  Simulacija pabeigta! Skatiet: {CHART_FILE}")
    print()


if __name__ == "__main__":
    main()
