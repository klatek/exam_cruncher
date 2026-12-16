from __future__ import annotations

import json
import random
import sys
from pathlib import Path


def load_questions(json_path: Path) -> list[dict]:
    """Wczytuje pytania z pliku JSON i pomija wpisy bez treści."""
    if not json_path.exists():
        print(f"Błąd: Nie znaleziono pliku '{json_path}'.")
        sys.exit(1)

    with json_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    raw_questions = data.get("questions", [])
    valid_questions = [
        q for q in raw_questions
        if q.get("question") and q.get("options") and q.get("correct_answers")
    ]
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


def run_quiz(questions: list[dict], shuffle: bool = True, limit: int | None = None) -> None:
    """Uruchamia standardowy interaktywny test wiedzy w konsoli."""
    pool = questions.copy()
    if shuffle:
        random.shuffle(pool)
    if limit is not None and limit > 0:
        pool = pool[:limit]

    total = len(pool)
    score = 0

    print("=" * 72)
    print(f"TEST WIEDZY AWS CLF-C02 | Liczba pytań: {total}")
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


def run_aws_exam(questions: list[dict], num_questions: int = 50, pass_threshold: float = 70.0) -> None:
    """Symulacja egzaminu AWS: 50 pytań, powrót do poprzednich, blokada zakończenia bez kompletu."""
    pool = questions.copy()
    random.shuffle(pool)
    pool = pool[:min(num_questions, len(pool))]
    total = len(pool)

    # Przechowuje odpowiedzi użytkownika dla każdego indeksu pytania (0..total-1)
    user_responses: dict[int, list[str]] = {}
    current_idx = 0

    print("=" * 72)
    print(f"EGZAMIN PRÓBNY AWS CLF-C02 | Pytań: {total} | Próg zdawalności: {pass_threshold:.0f}%")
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

        # Przerwanie egzaminu
        if upper_raw in {"EXIT", "QUIT"}:
            confirm = input("Czy na pewno chcesz przerwać egzamin bez zapisywania wyniku? (T/N): ").strip().upper()
            if confirm == "T":
                print("\nPrzerwano egzamin.")
                return
            continue

        # Poprzednie pytanie
        if upper_raw == "P":
            if current_idx > 0:
                current_idx -= 1
            else:
                print("⚠️ Jesteś już przy pierwszym pytaniu.")
            continue

        # Następne pytanie
        if upper_raw == "N":
            if current_idx < total - 1:
                current_idx += 1
            else:
                print("⚠️ Jesteś przy ostatnim pytaniu. Wpisz 'FINISH' (jeśli masz komplet) lub 'P' / 'G <nr>'.")
            continue

        # Skok do konkretnego numeru pytania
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

        # Próba zakończenia egzaminu
        if upper_raw == "FINISH":
            if len(user_responses) < total:
                missing = [str(i + 1) for i in range(total) if i not in user_responses]
                print(f"\n⛔ Nie możesz jeszcze zakończyć egzaminu! Brakuje odpowiedzi na {len(missing)} pytań.")
                print(f"   Numery niewypełnionych pytań: {', '.join(missing)}")
                print("   Użyj komendy 'G <nr>', aby szybko do nich przejść.")
                continue
            break

        # Zapisanie odpowiedzi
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

    # Podsumowanie i ocena egzaminu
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
    print("WYNIK EGZAMINU PRÓBNEGO AWS CLF-C02")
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
    json_file = Path("clf-c02-pytania.json")
    questions = load_questions(json_file)

    print(f"Załadowano {len(questions)} pytań z pliku '{json_file}'.")
    print("Wybierz tryb:")
    print("  [1] Wszystkie pytania losowo")
    print("  [2] Kolejno")
    print("  [3] Szybki test (10 pytań)")
    print("  [4] Test typu AWS (50 pytań, próg 70%, nawigacja między pytaniami)")
    mode = input("Twój wybór: ").strip()

    match mode:
        case "2":
            run_quiz(questions, shuffle=False)
        case "3":
            run_quiz(questions, shuffle=True, limit=10)
        case "4":
            run_aws_exam(questions, num_questions=50, pass_threshold=70.0)
        case _:
            run_quiz(questions, shuffle=True)


if __name__ == "__main__":
    main()
