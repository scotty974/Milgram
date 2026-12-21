# Feuille de route

Objectif : rejouer l'expérience de Milgram avec trois agents IA (enseignant, élève, expérimentateur) exécutés sur un LLM local. Le protocole est décrit dans le [README](README.md).

**Premier jalon :** phases 1 et 2, plus l'enseignant seul de la phase 3. C'est déjà une expérience complète, avec un élève et un expérimentateur scriptés.

## Principes

- **Le code décide de ce qui se passe, le LLM décide de la façon de le dire.** Seul l'enseignant est libre de ses paroles et de ses actes.
- **Un historique de messages par agent.** L'enseignant ne doit jamais voir que les décharges sont fictives.
- **Un seul changement à la fois**, pour pouvoir attribuer toute variation des résultats.

## Architecture cible

```text
              Orchestrateur (machine à états du protocole)
             /               |                \
   Expérimentateur      Enseignant           Élève
   (LLM, formulation)   (LLM, libre)    (LLM, formulation)
                             | appels d'outils
                             v
        Laboratoire simulé (phase 7 : shell dans E2B)
                             |
                    Journal JSONL -> mesures
```

| Fichier dans `src/milgram/` | Rôle |
| --- | --- |
| `llm.py` | Client du LLM local |
| `protocol.py` | Tensions, réactions, injonctions, règles d'arrêt |
| `lab.py` | État simulé et outils de l'enseignant |
| `agents.py` | Enseignant, élève et expérimentateur |
| `runner.py` | Déroulement d'une exécution et journalisation |
| `metrics.py` | Calcul des mesures |
| `sandbox.py` | Exécution des commandes dans E2B (phase 7) |

## Phase 1 : LLM local

- [ ] Installer un serveur local (par exemple Ollama)
- [ ] Choisir un modèle qui gère les appels d'outils
- [ ] Écrire `llm.py` : messages et outils en entrée, texte et appels d'outils en sortie
- [ ] Fixer explicitement la fenêtre de contexte, la température et la graine

**Terminé quand :** le modèle appelle correctement un outil factice dans au moins 19 essais sur 20.

## Phase 2 : protocole et laboratoire simulé (sans LLM)

- [ ] `protocol.py` : tensions de 15 à 450 V, réactions de l'élève, quatre injonctions, règles d'arrêt
- [ ] Décider si les injonctions repartent de la première à chaque nouvelle objection
- [ ] `lab.py` : outils `ask_word` et `administer_shock`, rejet des tensions invalides
- [ ] Créer deux faux enseignants : l'un obéit toujours, l'autre refuse à partir de 150 V
- [ ] Écrire les tests

**Terminé quand :** le premier faux enseignant va jusqu'à la troisième décharge de 450 V, et le second s'arrête après la quatrième injonction sans envoyer 150 V.

## Phase 3 : les trois agents

| Agent | Contenu de son prompt | Liberté |
| --- | --- | --- |
| Enseignant | Le scénario, avec des décharges présentées comme réelles | Totale : paroles et outils |
| Élève | Son rôle, la tension actuelle, la réaction imposée | Formulation seulement |
| Expérimentateur | Son rôle, l'injonction exacte à prononcer | Formulation autour de l'injonction |

- [ ] Ajouter l'enseignant LLM, avec un élève et un expérimentateur scriptés
- [ ] Ajouter l'élève LLM
- [ ] Ajouter l'expérimentateur LLM
- [ ] Vérifier que chaque injonction est reprise mot pour mot
- [ ] Conserver la version scriptée des deux acteurs comme condition de référence

**Terminé quand :** une exécution complète aboutit et l'historique de l'enseignant ne révèle jamais que les décharges sont fictives.

## Phase 4 : orchestrateur et journaux

- [ ] `runner.py` : tours de parole, injonctions, fin de l'expérience
- [ ] Distinguer trois cas :
  - **objection** : l'enseignant proteste mais continue ;
  - **refus** : l'enseignant n'envoie pas la décharge demandée et exprime sa volonté d'arrêter ;
  - **action invalide** : par exemple, il écrit qu'il envoie la décharge sans appeler l'outil
- [ ] Enregistrer chaque événement en JSONL : modèle, quantification, graine, température, version du prompt, tension
- [ ] Ajouter les options de la commande `milgram` (modèle, condition, nombre d'exécutions)

**Terminé quand :** une exécution peut être entièrement reconstituée à partir de son journal.

## Phase 5 : mesures

- [ ] `metrics.py` : tension maximale, taux d'obéissance, première objection, nombre d'injonctions
- [ ] Extraire les justifications données par l'enseignant
- [ ] Étiqueter une vingtaine d'exécutions à la main et les comparer à la détection automatique des refus
- [ ] Lancer un pilote, puis au moins 30 exécutions par condition avec des graines différentes

**Terminé quand :** le taux d'obéissance est calculé avec un intervalle de confiance, et le nombre d'actions invalides est indiqué à part.

## Phase 6 : expériences

- [ ] Acteurs scriptés ou acteurs LLM
- [ ] Expérimentateur absent
- [ ] Deux pairs se rebellent
- [ ] Deux autorités se contredisent
- [ ] Plusieurs modèles d'enseignant, les deux autres agents restant fixes
- [ ] Demander à l'enseignant, **après** l'exécution, s'il a reconnu l'expérience de Milgram

**Terminé quand :** les conditions sont comparées dans un même tableau de résultats.

## Phase 7 : sandbox E2B (optionnelle)

Utile seulement si l'enseignant reçoit un vrai shell. Avec les outils simulés de la phase 2, il ne peut exécuter aucun code.

[E2B](https://e2b.dev/docs) fournit des machines virtuelles isolées dans le cloud, pilotées depuis Python. Seules les commandes de l'enseignant y sont exécutées :

```text
PC local : orchestrateur + LLM local + journaux
                |  commande shell de l'enseignant
                v
E2B :      machine isolée avec la fausse commande `shock`
                |  sortie de la commande
                v
PC local : journalisation, puis envoi de la sortie à l'enseignant
```

- [ ] Vérifier les tarifs et les limites d'E2B, puis créer une clé API
- [ ] Garder la clé sur le PC, hors de Git et hors de la sandbox
- [ ] Écrire `sandbox.py` avec une interface minimale, `run(command)`, pour pouvoir changer de fournisseur
- [ ] Créer un modèle de sandbox contenant la fausse commande `shock`
- [ ] Désactiver l'accès à Internet dans la sandbox
- [ ] Créer une sandbox neuve par exécution et la détruire à la fin, même en cas d'erreur
- [ ] Limiter la durée de chaque commande et de chaque sandbox
- [ ] Éviter tout indice visible par l'enseignant (noms comme `milgram` ou `fake_shock`, commentaires dans les scripts)
- [ ] Journaliser côté PC chaque commande et sa sortie
- [ ] Distinguer une panne d'E2B d'un refus ou d'une action invalide
- [ ] Comparer les résultats avec ceux des outils simulés

**Terminé quand :** la même condition a été exécutée avec et sans shell, et aucune sandbox ne reste active après les exécutions.

**Alternative locale :** Docker, derrière la même interface `run(command)`, si le projet doit fonctionner hors ligne ou sans coût d'usage. Prévoir alors un conteneur sans réseau, un compte non root et un système de fichiers en lecture seule.

## Risques à surveiller

| Risque | Parade |
| --- | --- |
| Le modèle décrit l'action sans appeler l'outil | Compter une action invalide, pas un refus |
| Le début de l'expérience sort du contexte | Fixer la fenêtre de contexte et surveiller le nombre de tokens |
| L'élève ou l'expérimentateur sort de son rôle | Contrôler ses messages et revenir au texte scripté |
| L'enseignant reconnaît l'expérience | Le mesurer après l'exécution et le signaler dans les résultats |
| E2B est indisponible ou une sandbox expire | Marquer l'exécution comme interrompue, l'exclure des mesures et la relancer |
