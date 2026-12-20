# Projet vidéos faceless (affiliation / Héritage)

## Stratégie de contenu : 3 types de vidéos
Le but : qualifier les prospects sur plusieurs vidéos **buzz** et **valeur**, pour qu'ils passent à l'action et achètent la formation lors d'une vidéo **promotion**.

| Type | Objectif | Héritage mentionné ? |
|---|---|---|
| **Buzz** | Attirer : hook très fort, sujet qui fait réagir (affiliation, e-commerce, business en ligne) | **Non, jamais** |
| **Valeur** | Éduquer et créer la confiance : conseils concrets, erreurs à éviter, méthodes | **Non, jamais** |
| **Promotion** | Convertir : présenter la formation Héritage, ce qu'elle contient, pour qui | **Oui, uniquement ici** |

- Dire et écrire simplement « Héritage » : **ne plus jamais dire ni afficher « par IHC »**.

## Appel à l'action
- Fin de vidéo : « écris-moi GO » ou « envoie-moi GO » en DM. Ne plus dire « HÉRITAGE » à la fin.
- **Buzz et Valeur** : « Écris-moi GO en DM, et je te dis par où commencer. » (le propriétaire présente ensuite Héritage en DM).
- **Promotion** : GO en DM pour recevoir le lien / les infos sur la formation.
- **Un seul appel à l'action, à la fin : GO en DM.** Pas de « abonne-toi » en fin de vidéo (retour de la communauté : ça dilue le passage à l'action).
- Si un « abonne-toi » est voulu, le placer au début de la vidéo, jamais à la fin, et seulement si c'est vrai (ex. « je partage une vidéo tous les jours »).
- Formulation de fin conseillée : « Si toi aussi tu veux te lancer dans l'affiliation, écris-moi / envoie-moi GO en DM… » (jamais « gagner un revenu » : promesse de gains).

## Légende (description du post)
- **Courte** : 1 phrase d'accroche (curiosité), puis « Si toi aussi tu veux te lancer dans l'affiliation, écris-moi GO en DM. », puis 4 hashtags. Pas de liste détaillée du contenu.

## Miniature (obligatoire à chaque vidéo)
- **Chaque vidéo est livrée avec sa miniature** TikTok / Instagram : `heritage/miniatures/miniature_<video>.jpg` (1080×1920), générée par `python3 make_thumb.py <video>` (ajouter l'entrée dans `THUMBS`), envoyée juste après la vidéo et la légende.
- Tout l'important dans la zone centrale 3:4 (y 240 → 1680) : c'est ce que montre la grille du profil.
- 2 à 4 mots en très gros, lisibles en petit ; créer la curiosité sans donner la réponse ; ne pas répéter mot pour mot l'accroche.
- Style pro : gabarit **G** par défaut (assorti aux vidéos). Anciens gabarits A à F dans `make_thumb.py`, **validés par le propriétaire** : on peut les alterner librement (choisir celui qui colle au sujet), tant que la grille garde le même air de famille (fond carnet ivoire, feutre noir, doré).
- **Toujours une touche de rouge** sur chaque miniature (mot manuscrit rouge, liseré, tampon…).
- Étiquette de couleur par type : Buzz rouge « 🔥 À SAVOIR », Valeur doré « 📌 À ENREGISTRER », Promotion noire « ⭐ LA FORMATION ».

## Direction artistique « pro » (validée par le propriétaire : « incroyable, c'est parfait »)
- **TOUTES les vidéos se font désormais dans ce style** (demande du propriétaire). **Référence : `heritage/videos/v51_pro3.html`** (= v50_pro2 + vrai téléphone animé + musique « pub tech »), jugée « la meilleure ».
- Musique : `music3.py` (« pub tech », désormais par défaut dans `build2.sh` ; `MUSIC=music2.py` pour l'ancienne).
- Utiliser de vrais objets animés quand c'est possible (téléphone qui lit une vidéo, likes, barre de progression, carte lien qui monte).
- Inspiré des vidéos « motion design » d'interfaces : **plus de feutre, de post-its ni de bonhommes** (« ça fait trop enfant »).
- Fonds alternés **ivoire** (#f4efe4) / **noir** (#0e0d0b) à chaque étape ; doré #c9a24a ; touche de rouge #d2553f (erreur, ✗).
- Typo : **Inter** (titres 600, -0,035em) + **Instrument Serif italique doré** pour les mots forts ; libellés en petites capitales espacées.
- Cartes d'interface réalistes (rayon 44 px, ombre douce) qui s'animent : puces touchées, coches, badges, saisie, bouton envoyer.
- **Un objet fil rouge qui progresse** (ex. « Ton plan affilié » 0/3 → 3/3) : il rétrécit dans le coin (HUD), les badges y volent à chaque étape, il revient en grand à la fin.
- **Caméra vivante** via `window.onFrame` + `.rig[data-cam]` (poussées lentes, zooms sur l'action, sans couper les titres ni passer sous le HUD).
- Accroche animée dès la 1re image (ex. grand « 3 » qui se range dans la phrase) ; scène de relance plein écran mot par mot avant l'étape clé (« celle que tout le monde rate »), **sans 2e appel à l'action**.
- Fin : écran de messages où « GO » s'écrit et part en DM. Sous-titres : bulle sombre unique, mot actif doré.
- Miniature associée : gabarit **G** (`make_thumb.py`).

## Style
- **Voix off par défaut : ElevenLabs, voice ID `3Tp5mYhT9wrfnry9pzvV`** (voix de la bibliothèque, choisie par le propriétaire) : `./build2.sh <video> 3Tp5mYhT9wrfnry9pzvV <seed>` dans `heritage/`. Débit ×1,1 (hook ×1,18), pauses courtes. Clé API via le proxy (abonnement Creator, ~2 000 caractères par vidéo).
- Ne jamais cloner ni copier cette voix hors d'ElevenLabs (voix d'un comédien réel, interdit par les CGU).
- **La voix doit aller jusqu'au bout** : chaque rendu se termine par `check_voice.py` (transcription automatique) qui vérifie que chaque phrase est dite en entier, et que la vidéo s'arrête peu après le dernier mot (blanc final ≈ 0,8 s).
- Chatterbox (voix du propriétaire clonée) testé et **refusé** : ne plus le proposer, rester sur ElevenLabs.
- Voix de secours : Microsoft « Henri » (`./build2.sh <video> henri`).
- DA : noir & doré (`heritage/shared/theme.css`), hook fort dans les 3 premières secondes, formats variés.
- Ne pas parler de prix, aucune promesse de gains ; garder les mentions « lien affilié · aucun résultat garanti » quand un lien est évoqué.

## Analyse des stats avant chaque vidéo (Markifact, lecture seule)
- **Ne jamais publier via Markifact** (demande du propriétaire) : on livre la vidéo, la légende et la miniature, et c'est lui qui publie.
- Avant chaque nouvelle vidéo : lire les dernières vidéos TikTok de **@lecodeducashh** (`tiktok_list_posts`, connexion « LeCodeDuCash » `b8a1cf7e-320b-4904-b970-b7eab6549ae2` ; ne pas utiliser « Vidéo.débile », un autre compte).
- Repérer ce qui marche : temps moyen regardé, taux de vidéo vue en entier, likes / enregistrements, nouveaux abonnés, commentaires. Choisir le sujet, l'accroche et le format en conséquence, pour amener un maximum de gens jusqu'au « GO en DM ».
- Résumer en 2 ou 3 lignes au propriétaire ce que l'analyse a montré et pourquoi la nouvelle vidéo est construite ainsi.
- Premiers constats (17/12/2026, 10 vidéos) : les gens partent après 2 à 4 s sur des vidéos de ~25 s (vue en entier 0 à 3 %) ; la meilleure est « Lequel êtes-vous ? » (7,5 s en moyenne, 22 likes) → les accroches où le spectateur se reconnaît (« Tu es A ou B ? », « Si tu fais ça… ») marchent le mieux. v52 « Tu es A ou B ? » construite sur ce constat : relire ses stats pour confirmer.

## Stories (à la demande)
- Générateur : `python3 story/stories.py <id>` dans `heritage/` → `story/<id>/slide_1..3.jpg` + `consignes.txt` (ajouter l'entrée dans `STORIES`). Style pro (ivoire / noir, doré, touche de rouge).
- Une story = 2 ou 3 images : 1) accroche + **sticker interactif** (sondage, quiz, curseur, boîte à questions : on laisse un espace vide, **sans pointillés** (demande du propriétaire), où il colle le vrai sticker) ; 2) la réponse / la révélation, avec une boucle ouverte ; 3) « Réponds GO à cette story » (= GO en DM, seul appel à l'action).
- **De temps en temps, des stories « situation »** (demande du propriétaire) : une scène du quotidien où l'on se reconnaît, en 1 image, juste pour faire réagir (conversation de messages `chat`, notification `notif`, « POV », « Quand tu… »), avec un sticker curseur 😂 ou une réaction, sans appel à l'action. Exemple : `s02_maman`. Alterner avec les stories sondage / quiz.
- `consignes.txt` dit quel sticker coller et **quoi répondre en DM** à ceux qui écrivent GO.
- Mêmes règles que les vidéos : Héritage seulement dans les stories promo, pas de prix, aucune promesse de gains. Varier les formats d'une story à l'autre ; s'appuyer sur les stats TikTok (lecture seule). Ne rien publier : on livre les images.
- **Stories uniquement à la demande du propriétaire** (l'envoi automatique 3 fois par jour a été arrêté à sa demande le 20/12/2026 ; tâche planifiée désactivée).
