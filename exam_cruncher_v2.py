from __future__ import annotations

import json
import random
import sys
from pathlib import Path


def select_json_file() -> Path:
    """Wybiera plik JSON z argumentu CLI lub wyszukuje pliki .json w bieżącym katalogu."""
    if len(sys.argv) > 1:
        cli_path = Path(sys.argv[1])
        if not cli_path.exists() or cli_path.suffix.lower() != ".json":
            print(f"Błąd: '{cli_path}' nie istnieje lub nie jest plikiem .json.")
            sys.exit(1)
        return cli_path

    json_files = sorted(
        f for f in Path(".").glob("*.json")
        if f.is_file() and not f.name.startswith(".")
    )

    if not json_files:
        print("Błąd: Nie znaleziono żadnego pliku .json w bieżącym katalogu.")
        sys.exit(1)

    if len(json_files) == 1:
        return json_files[0]

    print("Znaleziono kilka plików JSON w bieżącym katalogu:")
    for idx, file_path in enumerate(json_files, start=1):
        print(f"  [{idx}] {file_path.name}")

    while True:
        choice = input(f"\nWybierz numer pliku z bazą pytań (1-{len(json_files)}): ").strip()
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(json_files):
                return json_files[idx - 1]
        print(f"Nieprawidłowy wybór. Wpisz liczbę od 1 do {len(json_files)}.")


def load_questions(json_path: Path) -> list[dict]:
    """Wczytuje pytania z pliku JSON i pomija wpisy bez treści."""
    try:
        with json_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        print(f"Błąd: Plik '{json_path.name}' nie jest poprawnym plikiem JSON ({exc}).")
        sys.exit(1)

    if not isinstance(data, dict) or "questions" not in data or not isinstance(data["questions"], list):
        print(f"Błąd: Plik '{json_path.name}' nie zawiera poprawnej bazy pytań (brak listy 'questions').")
        sys.exit(1)

    raw_questions = data["questions"]
    valid_questions = [
        q for q in raw_questions
        if isinstance(q, dict) and q.get("question") and q.get("options") and q.get("correct_answers")
    ]

    if not valid_questions:
        print(f"Błąd: W pliku '{json_path.name}' nie znaleziono żadnych poprawnych pytań.")
        sys.exit(1)

    return valid_questions


def normalize_user_answer(raw_input: str) -> list[str]:
    """Zamienia odpowiedź użytkownika (np. 'b, e' lub 'BE') na posortowaną listę wielkich liter."""
    cleaned = raw_input.replace(",", " ").replace(";", " ").upper().strip()
    tokens = cleaned.split()

    letters: list[str] = []
    for token in tokens:
        if len(token) == 1 and token.isalpha():
            letters.append(token)
        else:
            letters.extend(ch for ch in token if ch.isalpha())

    return sorted(set(letters))


def format_explanation(question_data: dict) -> str:
    """Zwraca wyjaśnienie z pola 'explanation' lub generuje je z poprawnych odpowiedzi."""
    if explanation := question_data.get("explanation"):
        return str(explanation).strip()

    correct_letters = question_data.get("correct_answers", [])
    correct_texts = question_data.get("correct_answer_texts", [])
    pairs = [f"{letter}. {text}" for letter, text in zip(correct_letters, correct_texts)]
    return f"Prawidłowa odpowiedź według klucza egzaminacyjnego: {' | '.join(pairs)}"


def run_quiz(questions: list[dict], exam_title: str, shuffle: bool = True, limit: int | None = None) -> None:
    """Uruchamia standardowy interaktywny test wiedzy w konsoli."""
    pool = questions.copy()
    if shuffle:
        random.shuffle(pool)
    if limit is not None and limit > 0:
        pool = pool[:limit]

    total = len(pool)
    score = 0

    print("=" * 72)
    print(f"TEST WIEDZY ({exam_title}) | Liczba pytań: {total}")
    print("Wskazówka: Dla pytań wielokrotnego wyboru wpisz litery po przecinku (np. B, E).")
    print("Wpisz 'Q' lub 'EXIT', aby zakończyć test wcześniej.")
    print("=" * 72)

    for idx, q in enumerate(pool, start=1):
        q_num = q.get("question_number", idx)
        q_text = q["question"]
        options: dict[str, str] = q["options"]
        correct_answers = sorted(ans.upper() for ans in q["correct_answers"])
        valid_keys = set(options.keys())

        print(f"\n[{idx}/{total}] Pytanie #{q_num}:")
        print(f"{q_text}\n")

        for letter, option_text in options.items():
            print(f"  {letter}. {option_text}")

        while True:
            user_raw = input("\nTwoja odpowiedź: ").strip()
            if user_raw.upper() in {"Q", "EXIT", "QUIT"}:
                print("\nPrzerwano test przez użytkownika.")
                print(f"Wynik końcowy: {score}/{idx - 1}")
                return

            user_answers = normalize_user_answer(user_raw)
            if user_answers and set(user_answers).issubset(valid_keys):
                break

            print(f"Nieprawidłowy wybór. Dostępne opcje to: {', '.join(sorted(valid_keys))}.")

        if user_answers == correct_answers:
            score += 1
            print("\n✅ POPRAWNIE!")
        else:
            print(f"\n❌ NIEPOPRAWNIE! Twoja odpowiedź: {', '.join(user_answers)}")
            print(f"   Prawidłowa odpowiedź: {', '.join(correct_answers)}")

        print("\n📘 Wytłumaczenie tematyki:")
        print(f"   {format_explanation(q)}")
        print("-" * 72)

    percentage = (score / total * 100) if total else 0.0
    print("\n" + "=" * 72)
    print(f"KONIEC TESTU! Twój wynik: {score}/{total} ({percentage:.1f}%)")
    print("=" * 72)


def run_aws_exam(
    questions: list[dict],
    exam_title: str,
    num_questions: int = 50,
    pass_threshold: float = 70.0,
) -> None:
    """Symulacja egzaminu typu AWS: 50 pytań, powrót do poprzednich, blokada zakończenia bez kompletu."""
    pool = questions.copy()
    random.shuffle(pool)
    pool = pool[:min(num_questions, len(pool))]
    total = len(pool)

    user_responses: dict[int, list[str]] = {}
    current_idx = 0

    print("=" * 72)
    print(f"EGZAMIN PRÓBNY ({exam_title}) | Pytań: {total} | Próg zdawalności: {pass_threshold:.0f}%")
    print("Nawigacja:")
    print("  [litery]   - zapisz/zmień odpowiedź (np. A lub B, E) i przejdź dalej")
    print("  [P]        - poprzednie pytanie")
    print("  [N]        - następne pytanie (pomiń chwilowo)")
    print("  [G <nr>]   - skocz do pytania o numerze <nr> (np. G 12)")
    print("  [FINISH]   - zakończ i oceń egzamin (dostępne po wypełnieniu wszystkich)")
    print("  [EXIT]     - przerwij egzamin bez oceniania")
    print("=" * 72)

    while True:
        q = pool[current_idx]
        q_num = q.get("question_number", current_idx + 1)
        q_text = q["question"]
        options: dict[str, str] = q["options"]
        valid_keys = set(options.keys())

        answered_count = len(user_responses)
        saved_ans = user_responses.get(current_idx)
        saved_str = ", ".join(saved_ans) if saved_ans else "BRAK"

        print(f"\n[{current_idx + 1}/{total}] (Wypełniono: {answered_count}/{total}) | Pytanie z bazy #{q_num}")
        print(f"Aktualnie zapisana odpowiedź: [{saved_str}]")
        print(f"{q_text}\n")

        for letter, option_text in options.items():
            print(f"  {letter}. {option_text}")

        if answered_count == total:
            print("\n✅ Wszystkie pytania zostały wypełnione! Wpisz 'FINISH', aby zakończyć egzamin.")

        prompt = "\nOdpowiedź lub komenda (P / N / G <nr> / FINISH / EXIT): "
        raw = input(prompt).strip()
        upper_raw = raw.upper()

        if upper_raw in {"EXIT", "QUIT"}:
            confirm = input("Czy na pewno chcesz przerwać egzamin bez zapisywania wyniku? (T/N): ").strip().upper()
            if confirm == "T":
                print("\nPrzerwano egzamin.")
                return
            continue

        if upper_raw == "P":
            if current_idx > 0:
                current_idx -= 1
            else:
                print("⚠️ Jesteś już przy pierwszym pytaniu.")
            continue

        if upper_raw == "N":
            if current_idx < total - 1:
                current_idx += 1
            else:
                print("⚠️ Jesteś przy ostatnim pytaniu. Wpisz 'FINISH' (jeśli masz komplet) lub 'P' / 'G <nr>'.")
            continue

        if upper_raw.startswith("G "):
            target_str = upper_raw[2:].strip()
            if target_str.isdigit():
                target = int(target_str)
                if 1 <= target <= total:
                    current_idx = target - 1
                else:
                    print(f"⚠️ Podaj numer z zakresu od 1 do {total}.")
            else:
                print("⚠️ Nieprawidłowy format. Użyj np. 'G 15'.")
            continue

        if upper_raw == "FINISH":
            if len(user_responses) < total:
                missing = [str(i + 1) for i in range(total) if i not in user_responses]
                print(f"\n⛔ Nie możesz jeszcze zakończyć egzaminu! Brakuje odpowiedzi na {len(missing)} pytań.")
                print(f"   Numery niewypełnionych pytań: {', '.join(missing)}")
                print("   Użyj komendy 'G <nr>', aby szybko do nich przejść.")
                continue
            break

        parsed = normalize_user_answer(raw)
        if parsed and set(parsed).issubset(valid_keys):
            user_responses[current_idx] = parsed
            if current_idx < total - 1:
                current_idx += 1
            else:
                print("\n💾 Zapisano odpowiedź na ostatnie pytanie.")
                if len(user_responses) < total:
                    missing = [str(i + 1) for i in range(total) if i not in user_responses]
                    print(f"⚠️ Wciąż brakuje odpowiedzi na pytania: {', '.join(missing)}")
        else:
            print(f"⚠️ Nieprawidłowy wybór lub komenda. Dostępne opcje odpowiedzi: {', '.join(sorted(valid_keys))}.")

    score = 0
    wrong_questions: list[tuple[int, dict, list[str], list[str]]] = []

    for idx, q in enumerate(pool):
        correct = sorted(ans.upper() for ans in q["correct_answers"])
        given = user_responses[idx]
        if given == correct:
            score += 1
        else:
            wrong_questions.append((idx + 1, q, given, correct))

    percentage = (score / total * 100) if total else 0.0
    passed = percentage >= pass_threshold
    status_banner = "🎉 ZALICZONY (PASS)" if passed else "❌ NIEZALICZONY (FAIL)"

    print("\n" + "=" * 72)
    print(f"WYNIK EGZAMINU PRÓBNEGO ({exam_title})")
    print(f"Status: {status_banner}")
    print(f"Wynik:  {score}/{total} ({percentage:.1f}%) | Wymagane minimum: {pass_threshold:.0f}%")
    print("=" * 72)

    if wrong_questions:
        show_review = input("\nCzy chcesz wyświetlić przegląd błędnych odpowiedzi z wyjaśnieniami? (T/N): ").strip().upper()
        if show_review == "T":
            print("\n" + "-" * 72)
            print("PRZEGLĄD BŁĘDNYCH ODPOWIEDZI:")
            print("-" * 72)
            for q_idx, q, given, correct in wrong_questions:
                q_num = q.get("question_number", q_idx)
                print(f"\n[Pytanie {q_idx}/{total} | Baza #{q_num}]")
                print(q["question"])
                print(f"  ❌ Twoja odpowiedź:     {', '.join(given)}")
                print(f"  ✅ Poprawna odpowiedź:  {', '.join(correct)}")
                print(f"  📘 Wyjaśnienie: {format_explanation(q)}")
                print("-" * 72)


def main() -> None:
    json_file = select_json_file()
    questions = load_questions(json_file)
    exam_title = json_file.stem.upper()

    print(f"\nZaładowano {len(questions)} pytań z pliku '{json_file.name}'.")
    print("Wybierz tryb:")
    print("  [1] Wszystkie pytania losowo")
    print("  [2] Kolejno")
    print("  [3] Szybki test (10 pytań)")
    print("  [4] Test typu AWS (50 pytań, próg 70%, nawigacja między pytaniami)")
    mode = input("Twój wybór: ").strip()

    match mode:
        case "2":
            run_quiz(questions, exam_title=exam_title, shuffle=False)
        case "3":
            run_quiz(questions, exam_title=exam_title, shuffle=True, limit=10)
        case "4":
            run_aws_exam(questions, exam_title=exam_title, num_questions=50, pass_threshold=70.0)
        case _:
            run_quiz(questions, exam_title=exam_title, shuffle=True)


if __name__ == "__main__":
    main()
