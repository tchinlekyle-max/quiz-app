import json
import random
from pathlib import Path
import flet as ft

VIES_INITIALES = 5


def charger_questions():
    chemin = Path(__file__).parent / "questions.json"
    with open(chemin, "r", encoding="utf-8") as f:
        donnees = json.load(f)
    random.shuffle(donnees)
    return donnees


def formater_vies(vies: int) -> str:
    pleines = max(0, vies)
    vides = max(0, VIES_INITIALES - pleines)
    return ("♥ " * pleines + "♡ " * vides).strip()


def obtenir_texte_bouton(ctrl) -> str:
    if getattr(ctrl, "data", None) is not None:
        return str(ctrl.data)
    content = getattr(ctrl, "content", None)
    if isinstance(content, str):
        return content
    return str(getattr(ctrl, "text", ""))


def definir_texte_bouton(btn, valeur: str):
    if hasattr(btn, "text"):
        btn.text = valeur
    elif hasattr(btn, "content"):
        btn.content = valeur


def main(page: ft.Page):
    page.title = "Quiz Maths 3e"
    page.bgcolor = "#0F172A"
    page.theme_mode = ft.ThemeMode.DARK
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO

    questions = charger_questions()
    index = 0
    score = 0
    vies = VIES_INITIALES

    texte_progression = ft.Text(size=13, color="#94A3B8", weight=ft.FontWeight.W_500)
    texte_vies = ft.Text(
        value=formater_vies(vies),
        size=14,
        color="#F87171",
        weight=ft.FontWeight.BOLD,
    )
    texte_score = ft.Text(size=13, color="#38BDF8", weight=ft.FontWeight.BOLD)

    badge_cat = ft.Container(
        content=ft.Text(size=12, color="#E2E8F0", weight=ft.FontWeight.BOLD),
        bgcolor="#1E293B",
        padding=ft.Padding(left=12, right=12, top=5, bottom=5),
        border_radius=20,
        visible=False,
    )

    texte_question = ft.Text(
        size=20,
        color="#F8FAFC",
        weight=ft.FontWeight.W_600,
        text_align=ft.TextAlign.CENTER,
    )

    colonne_choix = ft.Column(
        spacing=10,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    texte_feedback = ft.Text(
        size=15,
        weight=ft.FontWeight.BOLD,
        text_align=ft.TextAlign.CENTER,
    )

    bouton_suivant = ft.Button(
        "Question suivante",
        bgcolor="#2563EB",
        color="#FFFFFF",
        width=240,
        height=44,
        visible=False,
    )

    carte = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[texte_progression, texte_vies, texte_score],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                badge_cat,
                ft.Divider(height=10, color="#1E293B"),
                texte_question,
                colonne_choix,
                texte_feedback,
                bouton_suivant,
            ],
            spacing=14,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        width=480,
        bgcolor="#1E293B",
        padding=24,
        border_radius=18,
        border=ft.Border.all(1, "#334155"),
    )

    def afficher_fin_partie(titre_fin: str):
        badge_cat.visible = False
        bouton_suivant.visible = False
        colonne_choix.controls.clear()
        texte_progression.value = titre_fin
        texte_vies.value = formater_vies(vies)
        texte_score.value = f"{score} / {len(questions)}"
        texte_question.value = f"Score final : {score} sur {len(questions)}"
        colonne_choix.controls.append(
            ft.Button(
                "Rejouer une partie",
                bgcolor="#16A34A",
                color="#FFFFFF",
                width=240,
                height=46,
                on_click=rejouer,
            )
        )
        page.update()

    def afficher_question():
        nonlocal index
        texte_feedback.value = ""
        bouton_suivant.visible = False
        colonne_choix.controls.clear()

        if vies <= 0:
            afficher_fin_partie("Plus de vies !")
            return

        if index >= len(questions):
            afficher_fin_partie("Quiz terminé !")
            return

        q = questions[index]
        rep_brute = q["reponse"]
        if isinstance(rep_brute, int) and 0 <= rep_brute < len(q["choix"]):
            bonne = q["choix"][rep_brute]
        else:
            bonne = str(rep_brute)

        options = q["choix"][:]
        random.shuffle(options)

        texte_progression.value = f"Question {index + 1} / {len(questions)}"
        texte_vies.value = formater_vies(vies)
        texte_score.value = f"Score : {score}"
        badge_cat.content.value = str(q.get("categorie", "Maths 3e")).upper()
        badge_cat.visible = True
        texte_question.value = q["question"]

        for opt in options:
            btn = ft.Button(
                opt,
                data=opt,
                width=400,
                height=44,
                bgcolor="#0F172A",
                color="#F1F5F9",
            )
            btn.on_click = lambda e, choisi=opt, rep_ok=bonne, clique=btn: verifier(
                choisi, rep_ok, clique
            )
            colonne_choix.controls.append(btn)

        page.update()

    def verifier(choisi, rep_ok, bouton_clique):
        nonlocal score, vies
        if choisi == rep_ok:
            score += 1
            texte_score.value = f"Score : {score}"
            texte_feedback.value = "Bonne réponse !"
            texte_feedback.color = "#4ADE80"
            bouton_clique.bgcolor = "#15803D"
            bouton_clique.color = "#FFFFFF"
        else:
            vies = max(0, vies - 1)
            texte_vies.value = formater_vies(vies)
            texte_feedback.value = f"Mauvaise réponse (-1 vie) — Bonne réponse : {rep_ok}"
            texte_feedback.color = "#F87171"
            bouton_clique.bgcolor = "#B91C1C"
            bouton_clique.color = "#FFFFFF"
            for ctrl in colonne_choix.controls:
                if isinstance(ctrl, ft.Button) and obtenir_texte_bouton(ctrl) == rep_ok:
                    ctrl.bgcolor = "#15803D"
                    ctrl.color = "#FFFFFF"

        for ctrl in colonne_choix.controls:
            ctrl.disabled = True

        if vies <= 0:
            definir_texte_bouton(bouton_suivant, "Voir le résultat")
        else:
            definir_texte_bouton(bouton_suivant, "Question suivante")

        bouton_suivant.visible = True
        page.update()

    def suivante(e):
        nonlocal index
        if vies <= 0:
            afficher_fin_partie("Plus de vies !")
            return
        index += 1
        afficher_question()

    def rejouer(e):
        nonlocal index, score, vies, questions
        index = 0
        score = 0
        vies = VIES_INITIALES
        questions = charger_questions()
        afficher_question()

    bouton_suivant.on_click = suivante
    page.add(carte)
    afficher_question()


ft.run(main)
