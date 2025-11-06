

from collections import Counter, defaultdict
import os, math, csv, json

INPUT_FILE = r"D:\corpus2\ruwiki.xml-p1p224167"
OUTPUT_DIR = r"D:\corpus2\output"
MAX_K = 16

RUS_LETTERS = list("абвгдеёжзийклмнопрстуфхцчшщъыьэюя")
ALLOWED = set(RUS_LETTERS + ['.', ',', ' ', '!', '?'])

def normalize_line(line: str) -> str:
    line = line.lower()
    return ''.join(ch for ch in line if ch in ALLOWED)


def analyze_stream(file_path: str, max_k: int = MAX_K):
    overall = Counter()  # все символы
    contexts = {k: defaultdict(Counter) for k in range(1, max_k + 1)}
    buffer = ""  # окно последних символов
    total_chars = 0

    print(f"Начинаем чтение большого файла: {file_path}")

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line_num, line in enumerate(f, start=1):
            norm_line = normalize_line(line)
            for ch in norm_line:
                overall[ch] += 1
                total_chars += 1
                
                for k in range(1, max_k + 1):
                    if len(buffer) >= k:
                        ctx = buffer[-k:]
                        contexts[k][ctx][ch] += 1
                buffer += ch
                if len(buffer) > max_k:
                    buffer = buffer[-max_k:]

            if line_num % 10000 == 0:
                print(f"Обработано строк: {line_num:,} (символов: {total_chars:,})")

    print(f"\nГотово. Всего обработано символов: {total_chars:,}")
    return overall, contexts, total_chars


def save_results(overall, contexts, total_chars, out_dir):
    os.makedirs(out_dir, exist_ok=True)

    #k=0 
    k0_path = os.path.join(out_dir, "counts_k0.csv")
    with open(k0_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["context", "next_char", "count", "probability"])
        for ch, cnt in overall.most_common():
            writer.writerow(["", ch, cnt, cnt / total_chars])

    #Энтропия
    entropy = -sum((cnt / total_chars) * math.log2(cnt / total_chars) for cnt in overall.values())
    with open(os.path.join(out_dir, "entropy_overall.txt"), "w", encoding="utf-8") as f:
        f.write(f"entropy_bits_per_symbol = {entropy:.6f}\n")
        f.write(f"total_symbols = {total_chars}\n")

    print(f"Энтропия текста: {entropy:.6f} бит/символ")

    #k=1..MAX_K 
    for k, ctx_map in contexts.items():
        csv_name = os.path.join(out_dir, f"counts_k{k}.csv")
        json_name = os.path.join(out_dir, f"top5_k{k}.json")
        print(f"Сохранение статистики для k={k} (контекстов: {len(ctx_map)})...")

        # CSV
        with open(csv_name, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["context", "next_char", "count", "probability"])
            for ctx, counter in ctx_map.items():
                total_ctx = sum(counter.values())
                for ch, cnt in counter.most_common():
                    writer.writerow([ctx, ch, cnt, cnt / total_ctx])

        # JSON (топ-5 по вероятности)
        top5 = {}
        for ctx, counter in ctx_map.items():
            total_ctx = sum(counter.values())
            top5[ctx] = [
                {"next": ch, "count": cnt, "prob": cnt / total_ctx}
                for ch, cnt in counter.most_common(5)
            ]
        with open(json_name, "w", encoding="utf-8") as jf:
            json.dump(top5, jf, ensure_ascii=False, indent=2)

    print("\n Все результаты сохранены в:", out_dir)


def main():
    print("=== Анализ цепей Маркова для большого корпуса ===")
    print(f"Файл: {INPUT_FILE}")
    print(f"Результаты: {OUTPUT_DIR}\n")

    overall, contexts, total_chars = analyze_stream(INPUT_FILE, MAX_K)
    save_results(overall, contexts, total_chars, OUTPUT_DIR)

    print("\nАнализ завершён успешно.")

main()
        
