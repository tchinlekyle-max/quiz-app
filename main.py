import json
import random
from pathlib import Path


def charger_questions():
    chemin = Path(__file__).parent / "questions.json"
    with open(chemin, "r", encoding="utf-8") as f:
        return json.load(f)


def lancer_quiz():
    toutes_questions = charger_questions()

    print("=== QUIZ CULTURE & MANGA (50 QUESTIONS) ===")
    print("1. Tout mélanger (50 questions)")
    print("2. Culture générale uniquement (25 questions)")
    print("3. Manga uniquement (25 questions)")
    choix_mode = input("Choisis un mode (1/2/3) : ").strip()

    if choix_mode == "2":
        questions = [q for q in toutes_questions if q["categorie"].lower() == "culture"]
    elif choix_mode == "3":
        questions = [q for q in toutes_questions if q["categorie"].lower() == "manga"]
    else:
        questions = toutes_questions[:]

    random.shuffle(questions)
    score = 0
    lettres = ["A", "B", "C", "D"]

    for num, q in enumerate(questions, start=1):
        # On récupère le texte de la bonne réponse avant de mélanger les choix
        bonne_reponse_texte = q["choix"][q["reponse"]]
        choix_melanges = q["choix"][:]
        random.shuffle(choix_melanges)

        print(f"\n--- Question {num}/{len(questions)} [{q['categorie']}] ---")
        print(q["question"])

        for i, option in enumerate(choix_melanges):
            print(f"  {lettres[i]}. {option}")

        while True:
            rep = input("Ta réponse (A, B, C ou D) : ").strip().upper()
            if rep in lettres[:len(choix_melanges)]:
                break
            print("Entrée invalide. Tape A, B, C ou D.")

        index_choisi = lettres.index(rep)
        if choix_melanges[index_choisi] == bonne_reponse_texte:
            print("Bonne réponse !")
            score += 1
        else:
            print(f"Mauvaise réponse. La bonne réponse était : {bonne_reponse_texte}")

    print("\n==============================")
    print(f"Score final : {score} / {len(questions)}")
    print("==============================")


if __name__ == "__main__":
    lancer_quiz()