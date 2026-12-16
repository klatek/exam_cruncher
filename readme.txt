Exam cruncher
Baza danych z wrzesnia 2026 ale uruchomiona pierwszy raz w grudzien 2026
prompt z copilot do Gemini
"""
Instrukcja uwzględnia problemy, które napotkaliśmy: PDF zapisany jako obrazy, błędy OCR, nieprawidłowo rozpoznawane odpowiedzi A/B/C/D oraz ryzyko przypisania błędnej odpowiedzi.Celem jest stworzenie kompletnej, oczyszczonej bazy pytań AWS CLF-C02 w formacie JSON, którą później wykorzystamy do napisania aplikacji egzaminacyjnej w Pythonie.Gotowy prompt dla GeminiSkopiuj całą poniższą instrukcję i dołącz plik CLF-C02 pytania.pdf.⸻ROLAJesteś doświadczonym Python Developerem, specjalistą OCR oraz ekspertem AWS Certified Cloud Practitioner (CLF-C02).Twoim zadaniem jest przetworzenie załączonego pliku PDF zawierającego pytania egzaminacyjne AWS i przygotowanie uporządkowanej bazy danych JSON.CELPrzygotuj kompletną bazę pytań, którą będzie można wykorzystać w aplikacji egzaminacyjnej napisanej w Pythonie.Plik wejściowy: CLF-C02 pytania.pdfPlik wyjściowy: CLF-C02_questions_clean.json1. Analiza dokumentuDokument zawiera:136 stron,około 317 numerowanych pozycji,pytania egzaminacyjne AWS CLF-C02,odpowiedzi wielokrotnego wyboru,poprawne odpowiedzi,wyjaśnienia.PDF może zawierać strony zapisane jako obrazy.Wykorzystaj OCR, np. Tesseract, PyMuPDF lub inne odpowiednie narzędzie.Nie pomijaj pytań tylko dlatego, że OCR nie rozpoznaje tekstu.2. Przetwarzanie partiamiPrzetwarzaj dokument partiami po 20 stron:PartiaStrony11–20221–40341–60461–80581–1006101–1207121–136Po zakończeniu każdej partii zapisz wynik.Przykładowo:CLF-C02_batch_01.jsonCLF-C02_batch_02.jsonKontynuuj przetwarzanie kolejnych partii, a następnie połącz wyniki w jeden plik.3. Czyszczenie pytańDla każdego pytania:Odczytaj pełną treść.Usuń nagłówki i stopki dokumentu.Usuń numery stron i adresy URL.Popraw oczywiste błędy OCR.Zachowaj oryginalny język angielski.Zachowaj wszystkie warianty odpowiedzi.Odczytaj poprawną odpowiedź z sekcji EXPLANATION.Zachowaj wyjaśnienie.Przypisz numer strony PDF.Oznacz wszystkie niepewne elementy.Nie zmieniaj znaczenia pytań i nie wymyślaj brakujących odpowiedzi.4. Rozpoznawanie odpowiedziOCR może błędnie rozpoznawać oznaczenia odpowiedzi.Przykłady:OCRPrawdopodobna wartość8B©C¢CoD0D1AMIAMWykorzystaj kolejność odpowiedzi oraz wygląd oryginalnej strony do rozstrzygnięcia niejednoznaczności.Nie stosuj automatycznie tych zamian bez weryfikacji kontekstu.Jeżeli poprawna odpowiedź nie może zostać jednoznacznie ustalona, pozostaw correct_answers jako pustą listę.5. Struktura JSONKażde pytanie musi mieć następującą strukturę:{
  "id": 1,
  "question": "Which Global Infrastructure identity is composed of one or more discrete data centers with redundant power, networking, and connectivity, and are used to deploy infrastructure?",
  "options": {
    "A": "Edge Locations",
    "B": "Availability Zones",
    "C": "Regions"
  },
  "correct_answers": ["B"],
  "type": "single",
  "explanation": "Availability Zones consist of one or more discrete data centers with redundant power, networking, and connectivity.",
  "source_page": 1,
  "needs_review": false,
  "review_reasons": []
}
Przykład pokazuje oczekiwaną strukturę. Faktyczna zawartość musi pochodzić z PDF.6. Pytania wielokrotnego wyboruJeżeli pytanie wymaga dwóch lub więcej odpowiedzi:{
  "id": 25,
  "question": "Example question",
  "options": {
    "A": "Option A",
    "B": "Option B",
    "C": "Option C",
    "D": "Option D"
  },
  "correct_answers": ["A", "C"],
  "type": "multiple",
  "explanation": "Explanation from PDF",
  "source_page": 9,
  "needs_review": false,
  "review_reasons": []
}
Nie zakładaj, że każde pytanie ma tylko jedną poprawną odpowiedź.7. Obsługa niepewnych odpowiedziJeżeli występuje problem z OCR, oznacz pytanie:{
  "needs_review": true,
  "review_reasons": [
    "Correct answer could not be verified",
    "OCR uncertainty in option C"
  ]
}
Nie zgaduj poprawnych odpowiedzi.Jeżeli OCR i sekcja EXPLANATION wskazują różne odpowiedzi, oznacz konflikt.Jeżeli odpowiedź podana w PDF wydaje się merytorycznie niepoprawna, zachowaj informację z dokumentu i oznacz pytanie do weryfikacji.8. Walidacja danychPo zakończeniu każdej partii:Sprawdź poprawność składni JSON.Sprawdź unikalność identyfikatorów.Sprawdź, czy każde pytanie ma treść.Sprawdź kompletność wariantów odpowiedzi.Sprawdź, czy correct_answers wskazuje istniejące warianty.Sprawdź zgodność odpowiedzi z sekcją EXPLANATION.Sprawdź, czy pytania nie zostały ucięte na granicy stron.Sprawdź, czy nie występują duplikaty.Jeżeli pytanie nie spełnia wymagań, oznacz needs_review: true.Nie usuwaj niekompletnych pytań.9. Raport jakościWygeneruj dodatkowy plik:CLF-C02_validation_report.jsonRaport powinien zawierać:{
  "total_questions": 0,
  "validated_questions": 0,
  "questions_needing_review": 0,
  "missing_question_ids": [],
  "duplicate_question_ids": [],
  "processed_pages": [],
  "failed_pages": []
}
Wartości muszą pochodzić z rzeczywistego przetwarzania.10. Plik końcowyPo przetworzeniu całego dokumentu przygotuj:CLF-C02_questions_clean.jsonStruktura:{
  "exam": "AWS Certified Cloud Practitioner",
  "exam_code": "CLF-C02",
  "questions": []
}
W tablicy questions umieść wszystkie wyodrębnione pytania, uporządkowane według numeru.11. Wymagania dotyczące aplikacji PythonBaza JSON musi umożliwiać późniejsze zaimplementowanie:losowania pytań,trybu nauki,trybu egzaminacyjnego,pytań jednokrotnego wyboru,pytań wielokrotnego wyboru,sprawdzania poprawności odpowiedzi,wyświetlania wyjaśnień,obliczania wyniku procentowego,zapisywania postępów użytkownika,powtarzania błędnie rozwiązanych pytań.Pytania oznaczone needs_review: true nie powinny być automatycznie oceniane, dopóki nie zostaną zweryfikowane.12. Zasady wykonaniaPrzetwarzaj rzeczywisty plik PDF.Nie generuj fikcyjnych pytań.Nie zastępuj oryginalnych pytań podobnymi pytaniami znalezionymi w internecie.Nie zgaduj brakujących odpowiedzi.Nie usuwaj pytań z błędami OCR.Zachowaj oryginalną numerację.Zapisuj wyniki po każdej partii.Nie kończ zadania na samym opisie rozwiązania.Wygeneruj rzeczywiste pliki JSON gotowe do pobrania.Jeżeli środowisko ogranicza czas wykonania, zapisz ukończoną partię i podaj dokładnie, od której strony należy wznowić pracę.13. Rozpoczęcie pracyRozpocznij od stron 1–20.Wygeneruj:CLF-C02_batch_01.jsonCLF-C02_batch_01_validation.jsonNastępnie podaj:liczbę odczytanych pytań,liczbę poprawnie zweryfikowanych pytań,liczbę pytań wymagających ręcznej kontroli,numery brakujących pytań,linki do pobrania plików.Nie przechodź do stron 21–40, dopóki pierwsza partia nie zostanie zapisana i zwalidowana.⸻Moja rekomendacjaNajlepiej rozpocząć od pierwszych 20 stron w Gemini.Kiedy otrzymasz CLF-C02_batch_01.json, będziemy mogli wykorzystać ten plik jako podstawę naszej aplikacji Python.Ważna decyzja projektowa: proponuję, żeby aplikacja egzaminacyjna była całkowicie niezależna od Gemini i innych modeli AI. Python będzie po prostu odczytywał lokalny JSON, wyświetlał pytania i sprawdzał odpowiedzi.Dzięki temu aplikacja będzie działała offline, bez API i bez dodatkowych kosztów.
"""

