
# TP2 – Analyse Lexicale avec les Automates Finis

**Étudiant : YOUB ABDELILLAH**  
**Module : Compilation**  
**TP : Analyse Lexicale – TP2**

## 1. Introduction

Dans ce TP, nous avons réalisé un analyseur lexical en utilisant le langage Python.

L'objectif est de comprendre comment un analyseur lexical fonctionne et comment il peut reconnaître les différents éléments d'un programme, comme les mots-clés, les identificateurs, les nombres et les opérateurs.

Nous avons utilisé deux méthodes :

- **TP1 :** Analyse lexicale basée sur les expressions régulières (Regular Expressions).
- **TP2 :** Analyse lexicale basée sur les automates finis (Finite Automata).

Le but est également de comparer les résultats des deux méthodes.

## 2. Les éléments lexicaux reconnus

Notre analyseur peut reconnaître plusieurs catégories de tokens :

| Type | Description | Exemples |
|---|---|---|
| KEYWORD | Mots réservés | `int`, `if`, `while`, `return` |
| IDENTIFIER | Noms des variables | `name`, `_total`, `student1` |
| INTEGER | Nombres entiers | `10`, `25`, `100` |
| REAL | Nombres réels | `3.14`, `0.5` |
| OPERATOR | Opérateurs | `+`, `-`, `=`, `==`, `>=` |
| SEPARATOR | Séparateurs | `;`, `,`, `(`, `)` |
| INVALID | Caractères non reconnus | `@`, `#` |

Les espaces et les retours à la ligne sont ignorés pendant l'analyse.

## 3. Automate fini pour les identificateurs

Un identificateur doit commencer par une lettre ou un underscore (`_`).

Après le premier caractère, il peut contenir des lettres, des chiffres ou des underscores.

L'automate utilise deux états :

- `q0` : état initial.
- `q1` : état final (acceptant).

### Table de transition

| État | Lettre ou `_` | Chiffre | Autre |
|---|---|---|---|
| q0 | q1 | Erreur | Erreur |
| q1 | q1 | q1 | Arrêt |

### Exemples

- `name` : accepté.
- `_value` : accepté.
- `student2` : accepté.
- `2student` : refusé comme identificateur.

## 4. Automate fini pour les nombres

L'automate reconnaît les nombres entiers et les nombres réels.

Il utilise quatre états :

- `q0` : état initial.
- `q1` : état final pour les nombres entiers.
- `q2` : état après le point décimal, non final.
- `q3` : état final pour les nombres réels.

### Table de transition

| État | Chiffre | Point `.` | Autre |
|---|---|---|---|
| q0 | q1 | Erreur | Erreur |
| q1 | q1 | q2 | Arrêt |
| q2 | q3 | Erreur | Erreur |
| q3 | q3 | Arrêt | Arrêt |

### Exemples

- `25` : entier accepté.
- `3.14` : réel accepté.
- `12.` : nombre complet refusé.
- `.5` : nombre refusé.

## 5. Fonctionnement de l'analyseur lexical

Le scanner parcourt le texte caractère par caractère, de gauche à droite.

Pour chaque caractère, il essaie de reconnaître un token selon les règles suivantes :

1. Ignorer les espaces et les tabulations.
2. Reconnaître les mots-clés et les identificateurs.
3. Reconnaître les nombres entiers et réels.
4. Reconnaître les opérateurs.
5. Reconnaître les séparateurs.
6. Signaler les caractères invalides.

Le programme utilise également le principe du *Longest Match*, c'est-à-dire qu'il essaie de reconnaître le token valide le plus long.

Chaque token contient son type, sa valeur, sa position, sa ligne et sa colonne.

## 6. Comparaison entre TP1 et TP2

| TP1 – Expressions régulières | TP2 – Automates finis |
|---|---|
| Utilisation du module Python `re`. | Utilisation des états et des transitions. |
| Reconnaissance basée sur des motifs. | Reconnaissance caractère par caractère. |
| Code plus court pour définir les règles. | Fonctionnement plus détaillé et explicite. |
| Facile à écrire et à modifier. | Permet de mieux comprendre les automates. |

Dans TP2, les identificateurs et les nombres sont reconnus avec des automates finis, sans utiliser les expressions régulières pour ces deux catégories.

## 7. Tests réalisés

Nous avons utilisé plusieurs exemples pour vérifier le fonctionnement de l'analyseur.

### Exemple 1 : Programme valide

```c
int total = 25;
float price = 3.14;

if (total >= 10) {
    total = total + 1;
}
```

L'analyseur doit reconnaître correctement les différents tokens.

### Exemple 2 : Caractère invalide

```c
int value = 10 @;
```

Le caractère `@` doit être signalé comme invalide.

### Exemple 3 : Identificateurs et nombres

| Entrée | Résultat attendu |
|---|---|
| `counter` | Identificateur valide |
| `_count2` | Identificateur valide |
| `8name` | Ne commence pas par un identificateur valide |
| `42` | Entier valide |
| `6.25` | Réel valide |
| `12.` | `12` puis `.` invalide dans le scanner |
| `.5` | `.` invalide puis `5` entier |

## 8. Exécution du programme

Pour exécuter le projet, il faut avoir Python installé.

Ouvrir le terminal dans le dossier du projet et utiliser la commande :

```bash
python main.py
```

Le programme affiche un menu qui permet de lancer les tests, saisir un texte ou comparer les deux méthodes.

## 9. Conclusion

À travers ce TP, nous avons appris comment fonctionne un analyseur lexical et comment les automates finis peuvent être utilisés pour reconnaître les identificateurs et les nombres.

Nous avons également compris la différence entre les expressions régulières et les automates finis.

Ce travail nous a permis de mieux comprendre une étape importante de la compilation : l'analyse lexicale.
