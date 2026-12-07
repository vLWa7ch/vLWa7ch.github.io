# Management (HTB, Easy) writeup content — EN / FR / AR.
# Real artifacts under ~/ctf/htb/management: nmap_all.txt, app.enc, app.js,
# deob_strings.json, cve-2026-33439-poc/, notes.md.

META = {
    "slug": "htb-management",
    "shots": "mgmt",
    "platform": "Hack The Box",
    "difficulty": "Easy",
    "status": None,
    "date": "2026-12-07",
    "duration": "~1 h 10 min",
    "tags": ["openam", "deserialization", "cve-2026-33439", "ldap", "opendj", "glpi",
             "xchacha20poly1305", "rdiff-backup", "sudo"],
    "title": "Management",
}

MGMT_EN = dict(META, **{
    "subtitle": "A managed-IT landing page that evals an AES-GCM blob, an OpenAM 16.0.5 behind a vhost nobody advertises, a patched deserialization CVE with a twin left open, and a sudo wildcard that ends in /root backed up to /tmp.",
    "readtime": "9 min",
    "intro": [
        "Management is an Easy box that hides almost everything it runs. The public site is a marketing SPA whose real content is an AES-GCM-encrypted, obfuscated JavaScript bundle — the key sits in the same HTML that loads it. Decrypting and deobfuscating that bundle is the recon step the box never advertises: it is the only place the second virtual host, sso.management.htb, exists at all.",
        "From there the chain is: fingerprint the Open Identity Platform fork of OpenAM (16.0.5), notice that the famous CVE-2021-35464 patch only covered one of the two parameters feeding the same Java deserializer, and use the unfiltered twin (CVE-2026-33439) for pre-auth code execution as the openam service account. The pivot runs through a GLPI service desk: its MySQL config, its LDAP bind secret, and GLPI's own XChaCha20-Poly1305 key — a crypto puzzle where the AAD detail is the whole answer. The password lands on SSH as owen, and the root flag falls to a sudo wildcard on rdiff-backup whose trailing * turns \"read-only, restricted to /opt/backup\" into \"read-write, everywhere\".",
    ],
    "path": ["nmap", "app.enc", "AES-GCM key", "sso vhost", "OpenAM 16.0.5", "jato.clientSession",
             "RCE as openam", "GLPI", "glpicrypt.key", "XChaCha20", "ssh owen", "user.txt",
             "sudo wildcard", "rdiff-backup", "root.txt"],
    "sections": [
        {
            "id": "recon", "title": "Six ports, one of them talks",
            "p": [
                "nginx on 80/443, SSH, and a trio that immediately names the stack: 1689 is an OpenDJ JMX RMI registry, 4444 is the LDAPS Administration Connector with CN=sso.management.htb, and 50389 is OpenDJ's LDAP with anonymous bind allowed. Anonymous search is allowed but blind — the ACIs hide every entry under dc=management,dc=htb — so the directory itself only tells you the vendor: OpenDJ 5.0.3, Open Identity Platform Community.",
            ],
            "img": ["01-nmap.png"],
            "cap": "22/80/443/1689/4444/50389. The JMX registry dumps org.opends.server.protocols.jmx — OpenDJ, not stock OpenLDAP.",
        },
        {
            "id": "spa", "title": "The SPA that evals its own ciphertext",
            "p": [
                "management.htb serves a skeleton HTML: a loader div, one stylesheet, and a script that fetches assets/app.enc, AES-GCM-decrypts it with a key hardcoded in the same page, and evals the result. There is no second request to guess at — the entire application is that blob.",
                "Ten lines of Python with cryptography's AESGCM decrypt it; the output is javascript-obfuscator output with a rotated string array. Pulling the array out and decoding it (the decoder is a base64 variant baked into the bundle) surfaces two fragments that never appear in cleartext anywhere else: an email for the contact form, and 'sso.mana' + the rest of a host that the bundle reassembles at runtime — https://sso.management.htb/. No subdomain brute-force would have been needed; the answer was in the ciphertext.",
            ],
            "img": ["02-spa-decrypt.png"],
            "cap": "Key in the page, ciphertext one fetch away. 63863 bytes of obfuscated Angular after decryption, 1287 strings recovered from the array.",
            "box": {"type": "note", "title": "Client-side encryption is encoding, not secrecy",
                    "text": "Shipping the key next to the ciphertext only hides content from casual view. The one thing it does do well here is defeat grep and subdomain wordlists: the vhost name exists only after decryption and string reassembly."},
        },
        {
            "id": "sso", "title": "OpenAM 16.0.5 and the patched door",
            "p": [
                "sso.management.htb is an OpenAM SSO portal: /openam/XUI/#login/, and the XUI's requirejs urlArgs leaks the version — v=16.0.5. That identifies the Open Identity Platform / 3A Systems fork of ForgeRock OpenAM, not stock ForgeRock, which matters because the public exploits diverge.",
                "The classic pre-auth RCE in this lineage is CVE-2021-35464: the jato.pageSession parameter is deserialized by JATO view beans. The 16.0.5 fix wrapped that path in a WhitelistObjectInputStream permitting ~40 safe classes, so every public PoC dies quietly. But reading the JAR shows a second parameter, jato.clientSession, reaching a different stream — ApplicationObjectInputStream.resolveClass() is just Class.forName, no whitelist. That is CVE-2026-33439: same room, unguarded door.",
            ],
            "cmd": "curl -sk https://sso.management.htb/openam/XUI/ | grep -o 'v=[0-9.]*'",
            "img": ["03-oracle.png"],
            "cap": "The round-trip oracle: echo the page's own jato.pageSession value back as jato.clientSession — the page grows by 209 bytes and gains a jato.clientSession hidden input, proving decode + deserialize with zero exploitation.",
            "box": {"type": "warn", "title": "When a patch names a parameter, hunt for its siblings",
                    "text": "The fix hardened jato.pageSession and left jato.clientSession calling the same deserializer through a lazy getter. Grep for every caller of the sink, not just the one the advisory mentioned."},
        },
        {
            "id": "rce", "title": "Pre-auth RCE as openam",
            "p": [
                "The public PoC for CVE-2026-33439 builds a PriorityQueue gadget through OpenAM's shaded Click classes into Xalan TemplatesImpl. One build detail matters: the serialized stream must be produced on JDK 21 — JDK 25 emits objects the target's JVM refuses to resolve.",
                "Delivery is a GET to any JATO view bean (PWResetUserValidation works); the gadget reads the command from a cmd header and writes stdout into the HTTP response, so every step afterwards is one request. uid=996(openam).",
            ],
            "img": ["04-rce.png"],
            "cap": "Build on JDK 21, deliver to /openam/ui/PWResetUserValidation, output in the response body — no listener needed.",
        },
        {
            "id": "glpi", "title": "The service desk under the SSO",
            "p": [
                "The openam account can read /opt/glpi — a GLPI install running on php-fpm against local MariaDB with no nginx vhost of its own. GLPI's config is plaintext by design: dbuser glpi, dbpassword 8rhu0L6Pw4Y7.",
                "The glpidb database holds the LDAP integration in glpi_authldaps: the bind DN cn=svc-glpi,ou=services,dc=management,dc=htb and its password — not a hash, an encrypted blob, base64 of nonce||ciphertext, with the key sitting next to the config: /opt/glpi/config/glpicrypt.key, 32 raw bytes.",
            ],
            "img": ["05-glpi.png"],
            "cap": "config_db.php hands over the database, and the database hands over the LDAP sync account — encrypted at rest with a key that is world-readable to the web service.",
        },
        {
            "id": "crypto", "title": "XChaCha20-Poly1305, AAD = the nonce",
            "p": [
                "The blob's shape — 24-byte nonce prepended, 32-byte key — fits both libsodium's secretbox and XChaCha20-Poly1305, and the first guess fails MAC verification with no diagnostic. GLPI's own GLPIKey source settles it: XChaCha20-Poly1305-IETF, and the nonce is passed a second time as the additional authenticated data.",
                "Miss that AAD detail and every attempt fails identically, whatever the key. With it, the decrypt is one libnacl call on the attacker machine: WpczC40GhTbk — the svc-glpi LDAP password, and, as it turns out, owen's SSH password too.",
            ],
            "img": ["06-decrypt.png"],
            "cap": "sodium_crypto_aead_xchacha20poly1305_ietf_encrypt($string, $nonce, $nonce, $key) — the AAD argument is the nonce itself. That is the entire puzzle.",
            "flag": "a3a6e4e6afd1df7ac6b51f37f341e02a",
            "box": {"type": "note", "title": "Read the source, not the ciphertext",
                    "text": "Guessing AEAD constructions from lengths alone wastes rounds. GLPI publishes GLPIKey.php; the primitive, the nonce length and the odd AAD are all spelled out there."},
        },
        {
            "id": "privesc", "title": "A sudo wildcard on rdiff-backup",
            "p": [
                "ssh as owen works with the recovered password; sudo -l shows exactly one rule, built to look safe: rdiff-backup in --server mode, restricted to /opt/backup, read-only. The trailing * is the bug twice over.",
                "First, a sudoers wildcard matches the whole rest of the command line, not one argument. Second, rdiff-backup's parser resolves a repeated flag with last-value-wins, so appending --restrict-path / --restrict-mode read-write replaces the jail while the line still matches the rule. The sudo'd server needs a client: --remote-schema runs the (local, unrestricted) command of your choice as the far end, and %s takes any host field you parse into the location. Back up root:: — that is / — into /tmp, and root.txt lands next to root's own SSH key, owned by owen.",
            ],
            "img": ["08-root.png"],
            "cap": "The client is unprivileged owen; the far end of the pipe is the sudo'd, now unrestricted server. The mirror of /root arrives in /tmp/rb.",
            "flag": "9135e779550755b75ef5d26188f1f532",
            "box": {"type": "warn", "title": "Restrict flags that overwrite their own restrictions",
                    "text": "--restrict-path is a plain store in rdiff-backup's argparse, not an append. A sudoers rule that pins it must forbid further arguments entirely — a trailing * hands the confinement back to the user."},
        },
        {
            "id": "wrap", "title": "Closing the loop",
            "p": [
                "Both flags submitted through the platform API in the same session — user first, then root, machine_pwned true — with the machine left running for the orchestrator. The box's lesson holds beyond it: encryption shipped to the browser is disclosure with extra steps, a patch scoped to one parameter leaves its siblings as zero-days, and a symmetric key stored beside the database it protects turns encryption at rest into plaintext at rest.",
            ],
            "img": ["09-api.png"],
            "cap": "Flag submission over the API: user owned, then root — machine_pwned true.",
        },
    ],
})

MGMT_FR = dict(META, **{
    "subtitle": "Une page vitrine qui eval un blob AES-GCM, un OpenAM 16.0.5 derrière un vhost que personne n'annonce, une CVE de désérialisation patchée à moitié, et un wildcard sudo qui finit en /root sauvegardé dans /tmp.",
    "readtime": "9 min",
    "intro": [
        "Management est une box Easy qui cache presque tout ce qu'elle fait tourner. Le site public est une SPA marketing dont le vrai contenu est un bundle JavaScript chiffré en AES-GCM et obfusqué — la clé est dans le HTML qui le charge. Déchiffrer et désobfusquer ce bundle est l'étape de recon que la box n'annonce pas : c'est le seul endroit où le second virtual host, sso.management.htb, existe.",
        "Ensuite la chaîne : fingerprinter le fork Open Identity Platform d'OpenAM (16.0.5), constater que le patch de la célèbre CVE-2021-35464 ne couvrait qu'un des deux paramètres menant au même désérialiseur Java, et exploiter son jumeau non filtré (CVE-2026-33439) pour du RCE pré-auth en tant que openam. Le pivot passe par un service desk GLPI : sa config MySQL, son secret LDAP, et la clé XChaCha20-Poly1305 de GLPI — une énigme crypto où le détail de l'AAD est toute la réponse. Le mot de passe ouvre SSH en tant que owen, et le flag root tombe par un wildcard sudo sur rdiff-backup dont le * final transforme « read-only sur /opt/backup » en « read-write partout ».",
    ],
    "path": ["nmap", "app.enc", "clé AES-GCM", "vhost sso", "OpenAM 16.0.5", "jato.clientSession",
             "RCE openam", "GLPI", "glpicrypt.key", "XChaCha20", "ssh owen", "user.txt",
             "wildcard sudo", "rdiff-backup", "root.txt"],
    "sections": [
        {
            "id": "recon", "title": "Six ports, un seul parle",
            "p": [
                "nginx sur 80/443, SSH, et un trio qui nomme aussitôt la stack : 1689 est un registre JMX RMI OpenDJ, 4444 le connecteur d'administration LDAPS avec CN=sso.management.htb, et 50389 le LDAP d'OpenDJ avec bind anonyme autorisé. La recherche anonyme est permise mais aveugle — les ACIs masquent chaque entrée sous dc=management,dc=htb — donc l'annuaire ne révèle que le vendeur : OpenDJ 5.0.3, Open Identity Platform Community.",
            ],
            "img": ["01-nmap.png"],
            "cap": "22/80/443/1689/4444/50389. Le registre JMX balance org.opends.server.protocols.jmx — OpenDJ, pas de l'OpenLDAP standard.",
        },
        {
            "id": "spa", "title": "La SPA qui eval son propre chiffré",
            "p": [
                "management.htb sert un squelette HTML : une div de chargement, une feuille de style, et un script qui fetch assets/app.enc, le déchiffre en AES-GCM avec une clé codée en dur dans la même page, et eval le résultat. Aucune seconde requête à deviner — toute l'application est ce blob.",
                "Dix lignes de Python avec AESGCM de cryptography le déchiffrent ; la sortie est du javascript-obfuscator avec un tableau de chaînes permuté. Extraire le tableau et le décoder remonte deux fragments qui n'apparaissent nulle part en clair : un e-mail pour le formulaire, et « sso.mana » + la suite d'un hôte que le bundle réassemble à l'exécution — https://sso.management.htb/. Aucun brute-force de sous-domaine n'était nécessaire ; la réponse était dans le chiffré.",
            ],
            "img": ["02-spa-decrypt.png"],
            "cap": "Clé dans la page, chiffré à un fetch. 63863 octets d'Angular obfusqué après déchiffrement, 1287 chaînes récupérées du tableau.",
            "box": {"type": "note", "title": "Le chiffrement côté client est de l'encodage, pas du secret",
                    "text": "Expédier la clé à côté du chiffré ne cache le contenu qu'à la vue distraite. Ce qu'il fait bien ici : vaincre grep et les wordlists de sous-domaines — le nom du vhost n'existe qu'après déchiffrement et réassemblage."},
        },
        {
            "id": "sso", "title": "OpenAM 16.0.5 et la porte patchée",
            "p": [
                "sso.management.htb est un portail OpenAM : /openam/XUI/#login/, et le urlArgs du XUI fuite la version — v=16.0.5. Cela identifie le fork Open Identity Platform / 3A Systems de ForgeRock OpenAM, et pas du ForgeRock standard, ce qui compte car les exploits publics divergent.",
                "Le RCE pré-auth classique de cette lignée est la CVE-2021-35464 : le paramètre jato.pageSession, désérialisé par les view beans JATO. Le correctif 16.0.5 enveloppe ce chemin dans un WhitelistObjectInputStream d'une quarantaine de classes sûres, donc tous les PoC publics meurent en silence. Mais la lecture du JAR révèle un second paramètre, jato.clientSession, qui atteint un autre flux — ApplicationObjectInputStream.resolveClass() n'est que Class.forName, sans liste blanche. C'est la CVE-2026-33439 : même pièce, porte non gardée.",
            ],
            "cmd": "curl -sk https://sso.management.htb/openam/XUI/ | grep -o 'v=[0-9.]*'",
            "img": ["03-oracle.png"],
            "cap": "L'oracle aller-retour : renvoyer la valeur jato.pageSession de la page comme jato.clientSession — la page grossit de 209 octets et gagne un champ caché jato.clientSession, preuve du décodage + désérialisation sans exploiter quoi que ce soit.",
            "box": {"type": "warn", "title": "Quand un patch nomme un paramètre, chassez ses jumeaux",
                    "text": "Le correctif a blindé jato.pageSession et laissé jato.clientSession appeler le même désérialiseur via un getter paresseux. Greppez tous les appelants du sink, pas seulement celui cité par l'advisory."},
        },
        {
            "id": "rce", "title": "RCE pré-auth en tant que openam",
            "p": [
                "Le PoC public de la CVE-2026-33439 construit un gadget PriorityQueue via les classes Click shadées d'OpenAM jusqu'au TemplatesImpl de Xalan. Un détail de build compte : le flux sérialisé doit être produit sur JDK 21 — le JDK 25 émet des objets que la JVM cible refuse de résoudre.",
                "La livraison est un GET sur un view bean JATO (PWResetUserValidation fonctionne) ; le gadget lit la commande dans un en-tête cmd et écrit stdout dans la réponse HTTP — chaque étape suivante est une requête. uid=996(openam).",
            ],
            "img": ["04-rce.png"],
            "cap": "Build sur JDK 21, livraison sur /openam/ui/PWResetUserValidation, sortie dans le corps de réponse — pas de listener.",
        },
        {
            "id": "glpi", "title": "Le service desk sous le SSO",
            "p": [
                "Le compte openam peut lire /opt/glpi — une installation GLPI en php-fpm contre un MariaDB local, sans vhost nginx propre. La config de GLPI est en clair par design : dbuser glpi, dbpassword 8rhu0L6Pw4Y7.",
                "La base glpidb contient l'intégration LDAP dans glpi_authldaps : le DN de bind cn=svc-glpi,ou=services,dc=management,dc=htb et son mot de passe — pas un hash, un blob chiffré, base64 de nonce||chiffré, avec la clé posée à côté de la config : /opt/glpi/config/glpicrypt.key, 32 octets bruts.",
            ],
            "img": ["05-glpi.png"],
            "cap": "config_db.php donne la base, et la base donne le compte de synchronisation LDAP — chiffré au repos avec une clé lisible par le service web.",
        },
        {
            "id": "crypto", "title": "XChaCha20-Poly1305, AAD = le nonce",
            "p": [
                "La forme du blob — nonce de 24 octets préfixé, clé de 32 octets — colle aussi bien au secretbox de libsodium qu'à XChaCha20-Poly1305, et le premier pari échoue à la vérification MAC sans diagnostic. Le source de GLPIKey tranche : XChaCha20-Poly1305-IETF, et le nonce est repassé en second argument comme donnée authentifiée additionnelle.",
                "Sans ce détail d'AAD, chaque tentative échoue à l'identique, quelle que soit la clé. Avec lui, le déchiffrement est un appel libnacl sur la machine attaquante : WpczC40GhTbk — le mot de passe LDAP de svc-glpi, et, pour corser, celui de owen en SSH.",
            ],
            "img": ["06-decrypt.png"],
            "cap": "sodium_crypto_aead_xchacha20poly1305_ietf_encrypt($string, $nonce, $nonce, $key) — l'argument AAD est le nonce lui-même. Toute l'énigme tient là.",
            "flag": "a3a6e4e6afd1df7ac6b51f37f341e02a",
            "box": {"type": "note", "title": "Lire le source, pas le chiffré",
                    "text": "Deviner des constructions AEAD sur les longueurs gaspille des essais. GLPI publie GLPIKey.php ; la primitive, la longueur du nonce et l'AAD étrange y sont écrits noir sur blanc."},
        },
        {
            "id": "privesc", "title": "Un wildcard sudo sur rdiff-backup",
            "p": [
                "ssh en tant que owen passe avec le mot de passe récupéré ; sudo -l montre une seule règle, construite pour paraître sûre : rdiff-backup en mode --server, restreint à /opt/backup, read-only. Le * final est le bug, deux fois.",
                "D'abord, un wildcard sudoers couvre toute la fin de ligne de commande, pas un argument. Ensuite, l'analyseur de rdiff-backup résout un drapeau répété en « le dernier gagne », donc ajouter --restrict-path / --restrict-mode read-write remplace la prison alors que la ligne matche toujours la règle. Le serveur sudoé a besoin d'un client : --remote-schema exécute la commande locale (non restreinte) de votre choix comme extrémité distante, et %s reçoit n'importe quel champ hôte parsé dans la location. Sauvegardez root:: — c'est-à-dire / — dans /tmp, et root.txt arrive à côté de la clé SSH de root, propriété de owen.",
            ],
            "img": ["08-root.png"],
            "cap": "Le client est owen sans privilèges ; l'autre bout du tube est le serveur sudoé, désormais sans restriction. Le miroir de /root atterrit dans /tmp/rb.",
            "flag": "9135e779550755b75ef5d26188f1f532",
            "box": {"type": "warn", "title": "Des drapeaux restrictifs qui s'écrasent eux-mêmes",
                    "text": "--restrict-path est un simple store dans l'argparse de rdiff-backup, pas un append. Une règle sudoers qui l'épingle doit interdire tout argument supplémentaire — un * final rend la confinement à l'utilisateur."},
        },
        {
            "id": "wrap", "title": "Boucler la boucle",
            "p": [
                "Les deux flags soumis via l'API de la plateforme dans la même session — user puis root, machine_pwned true — la machine restant active pour l'orchestrateur. La leçon dépasse la box : le chiffrement livré au navigateur est une divulgation avec des étapes en plus, un patch borné à un paramètre laisse ses jumeaux en zero-day, et une clé symétrique rangée à côté de la base qu'elle protège transforme le chiffrement au repos en clair au repos.",
            ],
            "img": ["09-api.png"],
            "cap": "Soumission des flags via l'API : user puis root — machine_pwned true.",
        },
    ],
})

MGMT_AR = dict(META, **{
    "subtitle": "صفحة هبوط تُنفّذ eval على كتلة AES-GCM، وخادم OpenAM 16.0.5 خلف vhost لا يُعلن عنه، وثغرة CVE مرقّعة بنصفها، ومحارف sudo ينتهي بـ /root منسوخاً إلى /tmp.",
    "readtime": "٩ د",
    "intro": [
        "Management آلة Easy تخفي تقريباً كل ما يشغّله. الموقع العام SPA تسويقية محتواها الحقيقي حزمة JavaScript مشفّرة بـ AES-GCM ومُلبَّدة — والمفتاح في نفس HTML الذي يحمّلها. فك التشفير وإزالة التلبيد هو خطوة الاستطلاع التي لا تعلن عنها الآلة: إنه المكان الوحيد الذي يوجد فيه المضيف الافتراضي الثاني sso.management.htb.",
        "من هناك السلسلة: تحديد نسخة Open Identity Platform من OpenAM (16.0.5)، وملاحظة أن ترقيع CVE-2021-35464 الشهيرة غطّى واحداً فقط من المعاملين المؤدية إلى نفس مزيل التسلسل في Java، واستغلال التوأم غير المرشَّح (CVE-2026-33439) لتنفيذ أوامر قبل المصادقة بحساب openam. الانتقال يمر عبر GLPI: إعداد MySQL الخاص به، وسرّ LDAP، ومفتاح XChaCha20-Poly1305 الخاص بـ GLPI — لغز تشفير تفصيلة الـ AAD فيه هي الجواب كله. كلمة السر تفتح SSH باسم owen، وعلامة root تسقط بسهولة محارف sudo على rdiff-backup يقلب * اللاحقة «قراءة فقط على /opt/backup» إلى «قراءة وكتابة في كل مكان».",
    ],
    "path": ["nmap", "app.enc", "مفتاح AES-GCM", "vhost ‏sso", "OpenAM 16.0.5", "jato.clientSession",
             "‏RCE ‏openam", "GLPI", "glpicrypt.key", "XChaCha20", "ssh owen", "user.txt",
             "محارف sudo", "rdiff-backup", "root.txt"],
    "sections": [
        {
            "id": "recon", "title": "ستة منافذ، واحد منها يتكلم",
            "p": [
                "nginx على 80/443 و SSH وثلاثي يسمّي البنية فوراً: 1689 هو سجل JMX RMI لـ OpenDJ، و4444 موصل إدارة LDAPS بشهادة CN=sso.management.htb، و50389 هو LDAP لـ OpenDJ مع ربط مجهول مسموح. البحث المجهول مسموح لكن أعمى — قوائم ACI تخفي كل مدخل تحت dc=management,dc=htb — فالدليل لا يكشف سوى المورّد: OpenDJ 5.0.3، Open Identity Platform Community.",
            ],
            "img": ["01-nmap.png"],
            "cap": "22/80/443/1689/4444/50389. سجل JMX يفرغ org.opends.server.protocols.jmx — OpenDJ، وليس OpenLDAP العادي.",
        },
        {
            "id": "spa", "title": "الـ SPA التي تُنفّذ eval على شيفرتها",
            "p": [
                "يقدّم management.htb هيكل HTML: div تحميل، وورقة أنماط، وسكربت يستدعي assets/app.enc ويفك تشفيره بـ AES-GCM بمفتاح مكتوب في نفس الصفحة ثم ينفّذ eval على الناتج. لا توجد طلبات أخرى للتخمين — التطبيق كله هو تلك الكتلة.",
                "عشرة أسطر Python بمكتبة AESGCM تفك التشفير؛ والناتج خرج javascript-obfuscator بجدول سلاسل متناوب. استخراج الجدول وفك ترميزه يكشف شظيتين لا تظهران بالوضح في أي مكان آخر: بريد إلكتروني لنموذج التواصل، و«sso.mana» مع بقية اسم مضيف يعيد الحزمة تجميعه وقت التشغيل — https://sso.management.htb/. لم يكن أي تخمين نطاقات فرعية ضرورياً؛ الجواب كان داخل النص المشفّر.",
            ],
            "img": ["02-spa-decrypt.png"],
            "cap": "المفتاح في الصفحة والنص المشفّر على بعد طلب واحد. 63863 بايت من Angular الملبَّد بعد فك التشفير، و1287 سلسلة مستعادة من الجدول.",
            "box": {"type": "note", "title": "التشفير في المتصفح ترميز لا سرّية",
                    "text": "إرسال المفتاح بجوار النص المشفّر لا يخفي المحتوى إلا عن النظرة العابرة. ما يجيده هنا فقط: هزيمة grep وقوائم كلمات النطاقات الفرعية — اسم الـ vhost لا يوجد إلا بعد فك التشفير وإعادة التجميع."},
        },
        {
            "id": "sso", "title": "‏OpenAM 16.0.5 والباب المرقَّع",
            "p": [
                "‏sso.management.htb بوابة OpenAM: ‏/openam/XUI/#login/، و urlArgs في XUI يسرّب الإصدار — ‏v=16.0.5. ذلك يحدّد النسخة Open Identity Platform / 3A Systems من ForgeRock OpenAM لا ForgeRock الأصلي، وهذا مهم لأن الثغرات العلنية تتباعد بينهما.",
                "‏RCE ما قبل المصادقة الكلاسيكي في هذه السلالة هو CVE-2021-35464: المعامل jato.pageSession يُزال تسلسله عبر view beans في JATO. ترقيع 16.0.5 لفّ ذلك المسار في WhitelistObjectInputStream يسمح بنحو أربعين آمنة، فكل الثغرات العلنية تموت بصمت. لكن قراءة الـ JAR تكشف معاملاً ثانياً، jato.clientSession، يصل إلى مجرى مختلف — ApplicationObjectInputStream.resolveClass() ليس سوى Class.forName بلا قائمة سماح. تلك CVE-2026-33439: نفس الغرفة وباب غير محروس.",
            ],
            "cmd": "curl -sk https://sso.management.htb/openam/XUI/ | grep -o 'v=[0-9.]*'",
            "img": ["03-oracle.png"],
            "cap": "الاختبار الذهاب والإياب: أعد قيمة jato.pageSession الخاصة بالصفحة كـ jato.clientSession — تكبر الصفحة بـ 209 بايتات ويظهر حقل مخفي jato.clientSession، إثبات لفك الترميز وإزالة التسلسل دون أي استغلال.",
            "box": {"type": "warn", "title": "حين يسمّي الترقيع معاملاً، اصطد أشقاءه",
                    "text": "الترقيع جثّم jato.pageSession وترك jato.clientSession يستدعي نفس مزيل التسلسل عبر getter كسول. ابحث عن كل مستدعٍ للنقطة، لا فقط عن الذي ذكره التنبيه."},
        },
        {
            "id": "rce", "title": "‏RCE قبل المصادقة باسم openam",
            "p": [
                "يبني الـ PoC العلني لـ CVE-2026-33439 سلسلة PriorityQueue عبر أصناف Click المحجوبة داخل OpenAM وصولاً إلى TemplatesImpl في Xalan. تفصيلة واحدة مهمة: يجب إنتاج التدفق المتسلسل على JDK 21 — أما JDK 25 فيصدر كائنات ترفض JVM الهدف حلّها.",
                "التسليم طلب GET على أي view bean لـ JATO (‏PWResetUserValidation يفي)؛ يقرأ الـ gadget الأمر من ترويسة cmd ويكتب stdout في استجابة HTTP، فكل خطوة بعدها طلب واحد. ‏uid=996(openam).",
            ],
            "img": ["04-rce.png"],
            "cap": "البناء على JDK 21، والتسليم على /openam/ui/PWResetUserValidation، والناتج في جسم الاستجابة — لا حاجة لـ listener.",
        },
        {
            "id": "glpi", "title": "مكتب الخدمة تحت الـ SSO",
            "p": [
                "يمكن لحساب openam قراءة /opt/glpi — تثبيت GLPI يعمل على php-fpm مقابل MariaDB محلي دون vhost خاص به. إعداد GLPI بالنص الصريح بحكم التصميم: ‏dbuser glpi و dbpassword ‏8rhu0L6Pw4Y7.",
                "تحتوي قاعدة glpidb على تكامل LDAP في glpi_authldaps: ‏DN الربط cn=svc-glpi,ou=services,dc=management,dc=htb وكلمة مروره — ليست hash بل كتلة مشفّرة، base64 لـ nonce||مشفّر، والمفتاح بجوار الإعداد: ‏/opt/glpi/config/glpicrypt.key، ‏32 بايتاً خاماً.",
            ],
            "img": ["05-glpi.png"],
            "cap": "‏config_db.php يسلّم القاعدة، والقاعدة تسلّم حساب مزامنة LDAP — مشفّر في الخزين بمفتاح مقروء لخدمة الويب.",
        },
        {
            "id": "crypto", "title": "‏XChaCha20-Poly1305، والـ AAD هو الـ nonce",
            "p": [
                "شكل الكتلة — ‏nonce بـ 24 بايتاً في المقدمة ومفتاح بـ 32 — يطابق secretbox في libsodium كما يطابق XChaCha20-Poly1305، والخيار الأول يفشل في تحقق MAC دون أي تشخيص. شيفرة GLPIKey نفسها تحسمها: ‏XChaCha20-Poly1305-IETF، والـ nonce يُمرَّر مرة ثانية كبيانات مصادَقة إضافية.",
                "بغضّ النظر عن تفصيلة الـ AAD هذه تفشل كل محاولة بالطريقة نفسها مهما كان المفتاح. معها، فك التشفير استدعاء libnacl واحد على آلة المهاجم: ‏WpczC40GhTbk — كلمة مرور svc-glpi في LDAP، وهي أيضاً، كما يتضح، كلمة مرور owen في SSH.",
            ],
            "img": ["06-decrypt.png"],
            "cap": "‏sodium_crypto_aead_xchacha20poly1305_ietf_encrypt($string, $nonce, $nonce, $key) — وسيط الـ AAD هو الـ nonce نفسه. اللغز كله هناك.",
            "flag": "a3a6e4e6afd1df7ac6b51f37f341e02a",
            "box": {"type": "note", "title": "اقرأ الشيفرة لا النص المشفّر",
                    "text": "تخمين بنيات AEAD من الأطوال يهدر المحاولات. تنشر GLPI ملف GLPIKey.php؛ البدائي وطول الـ nonce والـ AAD الغريب مكتوبة هناك بوضوح."},
        },
        {
            "id": "privesc", "title": "محارف sudo على rdiff-backup",
            "p": [
                "يمرّ ssh باسم owen بكلمة المرور المستعادة؛ ويعرض sudo -l قاعدة واحدة صُمّمت لتبدو آمنة: ‏rdiff-backup بوضع --server مقيَّداً بـ /opt/backup وقراءة فقط. الـ * اللاحق هو الثغرة مرتين.",
                "أولاً، محارف sudoers يغطي بقية سطر الأوامر كله لا وسيطاً واحداً. ثانياً، محلّل rdiff-backup يحلّ الراية المكررة بـ«الأخير يفوز»، فإضافة ‏--restrict-path / و--restrict-mode read-write تستبدل القفص بينما ما يزال السطر مطابقاً للقاعدة. يحتاج الخادم المُرقَّع بـ sudo إلى عميل: ‏--remote-schema ينفّذ الأمر المحلي (غير المقيَّد) الذي تختاره كطرف بعيد، و%s يستقبل أي حقل مضيف في الموقع. انسخ root:: — أي / — إلى /tmp، وتهبط root.txt بجوار مفتاح SSH الخاص بـ root، بملكية owen.",
            ],
            "img": ["08-root.png"],
            "cap": "العميل هو owen بلا صلاحيات؛ والطرف الآخر من الأنبوب هو الخادم المُرقَّع بـ sudo بلا قيود الآن. تنعكس /root في /tmp/rb.",
            "flag": "9135e779550755b75ef5d26188f1f532",
            "box": {"type": "warn", "title": "رايات تقييد تكتب فوق نفسها",
                    "text": "‏--restrict-path مخزن عادي في argparse الخاص بـ rdiff-backup وليس append. أي قاعدة sudoers تثبّته يجب أن تمنع الوسائط اللاحقة كلياً — الـ * اللاحق يعيد القيد إلى المستخدم."},
        },
        {
            "id": "wrap", "title": "إغلاق الحلقة",
            "p": [
                "أُرسلت العلامتان عبر واجهة المنصة في نفس الجلسة — user ثم root و machine_pwned true — والآلة بقيت شغّالة للمنسّق. درس الآلة يتجاوزها: التشفير المرسل إلى المتصفح إفصاح بخطوات إضافية، والترقيع المحصور بمعامل واحد يترك أشقاءه ثغرات غير معلنة، والمفتاح المتماثل المخزّن بجوار القاعدة التي يحميها يحوّل التشفير في الخزين إلى نص صريح في الخزين.",
            ],
            "img": ["09-api.png"],
            "cap": "إرسال العلامتين عبر الـ API: ‏user ثم root — ‏machine_pwned true.",
        },
    ],
})

MGMT_HOME_ADD = {
    "en": "An Easy box where the marketing page encrypts its own JS to hide the real target: decrypt it, pre-auth deserialization on OpenAM's unfiltered jato.clientSession, a GLPI XChaCha20 secret, and a sudo wildcard on rdiff-backup.",
    "fr": "Une box Easy où la page marketing chiffre son JS pour cacher la vraie cible : déchiffrez-la, désérialisation pré-auth sur le jato.clientSession non filtré d'OpenAM, un secret GLPI en XChaCha20, et un wildcard sudo sur rdiff-backup.",
    "ar": "آلة Easy تشفّر صفحتها التسويقية JS لإخفاء الهدف الحقيقي: فك تشفيرها، ثم إزالة تسلسل قبل المصادقة عبر jato.clientSession غير المرشَّح في OpenAM، وسرّ GLPI بـ XChaCha20، ومحارف sudo على rdiff-backup.",
}
