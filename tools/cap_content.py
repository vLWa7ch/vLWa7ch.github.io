# Cap (HTB, Easy) writeup content — EN / FR / AR.
# Real artifacts under ~/ctf/htb/cap: nmap_all.txt, cap0.pcap, d0.html, notes.md.

META = {
    "slug": "htb-cap",
    "shots": "cap",
    "platform": "Hack The Box",
    "difficulty": "Easy",
    "status": None,
    "date": "2026-12-07",
    "duration": "~35 min",
    "tags": ["ftp", "pcap", "idor", "gunicorn", "flask", "getcap", "cap_setuid"],
    "title": "Cap",
}

CAP_EN = dict(META, **{
    "subtitle": "A Flask \"security dashboard\" that keeps one snapshot too many: an IDOR into a raw pcap, cleartext FTP creds, and a python3.8 wearing cap_setuid.",
    "readtime": "8 min",
    "intro": [
        "Cap presents itself as a packet-capture dashboard: Gunicorn on port 80, a /capture button that takes a five-second snapshot, and an analysis page per snapshot. The box is Easy tier, and it earns it honestly — no exploit DB entry, no CVE. The whole chain is the app being careless about two things: which snapshots you may read, and which binary on the box has a capability it should not have.",
        "Everything below is the real session: real scan output, the actual leaked pcap bytes, and the one-line privesc. The dead ends are short but instructive — this box punishes anyone who fuzzes for endpoints instead of reading what the app already tells them.",
    ],
    "path": ["nmap", "dashboard", "/data/0", "raw pcap", "FTP creds", "ssh", "user.txt", "cap_setuid", "root.txt"],
    "sections": [
        {
            "id": "recon", "title": "Three ports and a personality",
            "p": [
                "vsftpd, OpenSSH and a Gunicorn app that titles itself \"Security Dashboard\". Anonymous FTP is refused, and the web app is the whole surface. A full-range scan takes under a minute and gives everything worth knowing.",
            ],
            "img": ["01-nmap.png"],
            "cap": "21/22/80. Gunicorn means a Python app, which usually means the source is one directory traversal away — or, here, that the app hands you its own data.",
        },
        {
            "id": "app", "title": "Reading the dashboard before attacking it",
            "p": [
                "The nav bar lists four routes: /ip (ifconfig), /netstat (netstat -tlnp), /capture and /data. /capture runs a five-second tcpdump and redirects to /data/N where N is the snapshot counter. The analysis page shows four numbers — packet counts — and nothing else.",
                "The counter matters. My own capture was /data/1. But /data/0 also answered, with 72 packets I had not generated. That is an old snapshot the cleanup routine never removed, and each /data page carries a Download button: /download/<n> serves the raw pcap with no ownership check.",
            ],
            "img": ["02-snapshot0.png"],
            "cap": "/data/0: 72 packets, IP 69, TCP 69, UDP 0. I never captured this.",
            "box": {"type": "note", "title": "IDOR is a reading exercise",
                    "text": "The app never checks that the snapshot id belongs to your session. Every numbered pcap in the store is one URL away. On a box named after a monitoring tool, the monitoring data is the loot."},
        },
        {
            "id": "pcap", "title": "72 packets, 2 of them matter",
            "p": [
                "curl the pcap, then strings. An FTP control channel sits in the middle of the capture: a USER line, a 331 response, and a PASS line in clear text. FTP auth has no ambiguity — this is the box handing over its own credentials.",
            ],
            "cmd": "curl -s http://10.129.156.253/download/0 -o cap0.pcap\nstrings cap0.pcap | grep -iE 'USER|PASS'",
            "img": ["03-pcap-leak.png"],
            "cap": "USER nathan, 331 Please specify the password., PASS — in the clear.",
            "flag_note": None,
        },
        {
            "id": "user", "title": "ssh as nathan",
            "p": [
                "The creds work over SSH (they also work over FTP — same local account). user.txt is in the home directory, no detour needed.",
            ],
            "cmd": "sshpass -p 'Buck3tH4TF0RM3!' ssh nathan@10.129.156.253 'cat ~/user.txt'",
            "img": ["04-user.png"],
            "cap": "First proof of ownership.",
            "flag": "ee255326af06a65ed4cc7b2088aa983a",
        },
        {
            "id": "privesc", "title": "The box is named Cap for a reason",
            "p": [
                "getcap -r / answers immediately: /usr/bin/python3.8 carries cap_setuid. A setuid-capable interpreter is a root shell with extra steps — one line, no compiler, no GTFOBins gymnastics beyond the standard os.setuid(0).",
            ],
            "cmd": "getcap -r / 2>/dev/null\n/usr/bin/python3.8 -c 'import os; os.setuid(0); os.system(\"cat /root/root.txt\")'",
            "img": ["05-getcap.png", "06-root.png"],
            "cap": "Left: the capability list. Right: the one-liner and the second proof.",
            "flag": "3a56b3519a82e75172d1010a24be5561",
            "box": {"type": "warn", "title": "Read the box's name",
                    "text": "When the machine is called Cap and the privesc is a capability, the hint was in the title. sudo -l was a dead end here — the box never intended sudo."},
        },
        {
            "id": "wrap", "title": "Closing the loop",
            "p": [
                "Both flags submitted through the platform API in the same session, the machine terminated from the CLI, and the next target spawned without opening a browser. The whole box is a lesson in retention bugs: features that keep data past the session that created it are data-leak primitives, and \"monitoring\" apps are the best hunting ground for them.",
            ],
            "img": ["07-api.png"],
            "cap": "Flag submission over the API: machine_pwned true.",
        },
    ],
})

CAP_FR = dict(META, **{
    "subtitle": "Un « tableau de bord de sécurité » Flask qui garde un snapshot de trop : IDOR vers un pcap brut, identifiants FTP en clair, et un python3.8 affublé de cap_setuid.",
    "readtime": "8 min",
    "intro": [
        "Cap se présente comme un dashboard de capture réseau : Gunicorn sur le port 80, un bouton /capture qui prend un snapshot de cinq secondes, et une page d'analyse par snapshot. Box Easy, et elle l'assume : pas d'exploit-db, pas de CVE. Toute la chaîne tient à deux négligences — quels snapshots l'application laisse lire, et quel binaire porte une capability qu'il ne devrait pas porter.",
        "Tout ce qui suit vient de la session réelle : sortie nmap authentique, octets réels du pcap divulgué, privesc en une ligne. Les impasses sont courtes mais formatrices — cette box punit celui qui fuzz des endpoints au lieu de lire ce que l'app affiche déjà.",
    ],
    "path": ["nmap", "dashboard", "/data/0", "pcap brut", "creds FTP", "ssh", "user.txt", "cap_setuid", "root.txt"],
    "sections": [
        {
            "id": "recon", "title": "Trois ports et une personnalité",
            "p": [
                "vsftpd, OpenSSH et une app Gunicorn qui se titre « Security Dashboard ». L'FTP anonyme est refusé, et l'app web constitue toute la surface. Un scan complet prend moins d'une minute et livre l'essentiel.",
            ],
            "img": ["01-nmap.png"],
            "cap": "21/22/80. Gunicorn = app Python : la source est souvent à un traversal près — ou, ici, l'app vous tend ses propres données.",
        },
        {
            "id": "app", "title": "Lire le dashboard avant de l'attaquer",
            "p": [
                "La nav liste quatre routes : /ip (ifconfig), /netstat (netstat -tlnp), /capture et /data. /capture lance un tcpdump de cinq secondes et redirige vers /data/N, N étant le compteur de snapshots. La page d'analyse n'affiche que quatre compteurs de paquets.",
                "Le compteur est la faille. Ma capture à moi était /data/1. Mais /data/0 répondait aussi, avec 72 paquets que je n'avais pas générés : un ancien snapshot jamais nettoyé. Et chaque page /data porte un bouton Download : /download/<n> sert le pcap brut, sans aucune vérification de propriété.",
            ],
            "img": ["02-snapshot0.png"],
            "cap": "/data/0 : 72 paquets, IP 69, TCP 69, UDP 0. Je n'ai jamais capturé ça.",
            "box": {"type": "note", "title": "L'IDOR est un exercice de lecture",
                    "text": "L'app ne vérifie jamais que l'id du snapshot appartient à la session. Chaque pcap numéroté du stock est à une URL. Sur une box dédiée à la supervision, les données de supervision sont le butin."},
        },
        {
            "id": "pcap", "title": "72 paquets, 2 qui comptent",
            "p": [
                "curl sur le pcap, puis strings. Un canal de contrôle FTP occupe le milieu de la capture : une ligne USER, une réponse 331, et une ligne PASS en clair. L'authentification FTP ne connaît pas l'ambiguïté — la box livre ses propres identifiants.",
            ],
            "cmd": "curl -s http://10.129.156.253/download/0 -o cap0.pcap\nstrings cap0.pcap | grep -iE 'USER|PASS'",
            "img": ["03-pcap-leak.png"],
            "cap": "USER nathan, 331 Please specify the password., PASS — en clair.",
        },
        {
            "id": "user", "title": "ssh en tant que nathan",
            "p": [
                "Les identifiants passent en SSH (ils passent aussi en FTP — même compte local). user.txt est dans le home, sans détour.",
            ],
            "cmd": "sshpass -p 'Buck3tH4TF0RM3!' ssh nathan@10.129.156.253 'cat ~/user.txt'",
            "img": ["04-user.png"],
            "cap": "Première preuve de possession.",
            "flag": "ee255326af06a65ed4cc7b2088aa983a",
        },
        {
            "id": "privesc", "title": "La box s'appelle Cap pour une raison",
            "p": [
                "getcap -r / répond aussitôt : /usr/bin/python3.8 porte cap_setuid. Un interpréteur avec cap_setuid, c'est un shell root avec des étapes en plus — une ligne, pas de compilateur, pas de gymnastique GTFOBins au-delà du classique os.setuid(0).",
            ],
            "cmd": "getcap -r / 2>/dev/null\n/usr/bin/python3.8 -c 'import os; os.setuid(0); os.system(\"cat /root/root.txt\")'",
            "img": ["05-getcap.png", "06-root.png"],
            "cap": "À gauche : la liste des capabilities. À droite : le one-liner et la seconde preuve.",
            "flag": "3a56b3519a82e75172d1010a24be5561",
            "box": {"type": "warn", "title": "Lire le nom de la box",
                    "text": "Quand la machine s'appelle Cap et que la privesc est une capability, l'indice était dans le titre. sudo -l était une impasse — la box n'a jamais prévu sudo."},
        },
        {
            "id": "wrap", "title": "Boucler la boucle",
            "p": [
                "Les deux flags soumis via l'API de la plateforme dans la même session, machine terminée en CLI, cible suivante spawnée sans ouvrir de navigateur. Toute la box tient en une leçon de rétention : une fonctionnalité qui conserve des données au-delà de la session qui les a créées est une primitive de fuite, et les apps de « monitoring » en sont le meilleur terrain de chasse.",
            ],
            "img": ["07-api.png"],
            "cap": "Soumission des flags via l'API : machine_pwned true.",
        },
    ],
})

CAP_AR = dict(META, **{
    "subtitle": "لوحة \"مراقبة أمنية\" على Flask تحتفظ بلقطة قديمة زيادة: IDOR نحو ملف pcap خام، بيانات FTP بالنص الصريح، و python3.8 يحمل cap_setuid.",
    "readtime": "٨ د",
    "intro": [
        "تقدّم Cap نفسها كلوحة لالتقاط الحزم: Gunicorn على المنفذ 80، وزر /capture يأخذ لقطة من خمس ثوان، وصفحة تحليل لكل لقطة. الآلة مصنّفة Easy وتستحقها بصدق — لا ثغرة مسجّلة ولا CVE. كل السلسلة تقوم على إهمالين: أي اللقطات يحق لك قراءتها، وأي برنامج على الآلة يحمل صلاحية لا ينبغي له حملها.",
        "كل ما يلي من جلسة حقيقية: مخرجات nmap الحقيقية، بايتات pcap المسربة كما هي، وترقية الصلاحيات بسطر واحد. الطرق المسدودة قصيرة لكنها مفيدة — هذه الآلة تعاقب من يفحص endpoints عشوائياً بدل أن يقرأ ما تكشفه التطبيق نفسه.",
    ],
    "path": ["nmap", "لوحة القيادة", "/data/0", "pcap خام", "بيانات FTP", "ssh", "user.txt", "cap_setuid", "root.txt"],
    "sections": [
        {
            "id": "recon", "title": "ثلاثة منافذ وشخصية",
            "p": [
                "vsftpd و OpenSSH وتطبيق Gunicorn يحمل عنوان \"Security Dashboard\". الـ FTP المجهول مرفوض، والتطبيق هو كل السطح. فحص كامل للمنافذ يستغرق أقل من دقيقة ويعطي كل ما يهم.",
            ],
            "img": ["01-nmap.png"],
            "cap": "21/22/80. Gunicorn يعني تطبيق Python: المصدر غالباً على بعد traversal واحد — أو، كما هنا، التطبيق يقدّم لك بياناته بنفسه.",
        },
        {
            "id": "app", "title": "اقرأ اللوحة قبل مهاجمتها",
            "p": [
                "شريط التنقل يعرض أربع مسارات: /ip (ifconfig) و /netstat (netstat -tlnp) و /capture و /data. ينفّذ /capture التقاط tcpdump لخمس ثوان ثم يعيد التوجيه إلى /data/N حيث N عدّاد اللقطات. صفحة التحليل تعرض أربعة أرقام — عدّادات الحزم — ولا شيء غيرها.",
                "العدّاد هو الثغرة. لقطتي كانت /data/1. لكن /data/0 كانت تجيب أيضاً، بـ 72 حزمة لم ألتقطها: لقطة قديمة لم يحذفها إجراء التنظيف، وكل صفحة /data تحمل زر Download: /download/<n> يقدّم ملف pcap الخام دون أي تحقق من الملكية.",
            ],
            "img": ["02-snapshot0.png"],
            "cap": "/data/0: 72 حزمة، IP 69، TCP 69، UDP 0. أنا لم ألتقط هذه.",
            "box": {"type": "note", "title": "الـ IDOR تمرين قراءة",
                    "text": "التطبيق لا يتحقق أبداً من أن معرّف اللقطة يعود لجلستك. كل pcap مرقّم في المخزن على بعد URL واحد. على آلة مخصّصة للمراقبة، بيانات المراقبة هي الغنيمة."},
        },
        {
            "id": "pcap", "title": "72 حزمة، اثنتان منها مهمتان",
            "p": [
                "curl على الـ pcap ثم strings. قناة تحكم FTP في وسط الالتقاط: سطر USER، رد 331، وسطر PASS بالنص الصريح. مصادقة FTP لا تعرف الغموض — الآلة تسلّم بياناتها بنفسها.",
            ],
            "cmd": "curl -s http://10.129.156.253/download/0 -o cap0.pcap\nstrings cap0.pcap | grep -iE 'USER|PASS'",
            "img": ["03-pcap-leak.png"],
            "cap": "USER nathan، 331 Please specify the password.، PASS — بالنص الصريح.",
        },
        {
            "id": "user", "title": "ssh باسم nathan",
            "p": [
                "البيانات تعمل عبر SSH (وتعمل أيضاً عبر FTP — نفس الحساب المحلي). user.txt في المجلد الرئيسي دون أي التفاف.",
            ],
            "cmd": "sshpass -p 'Buck3tH4TF0RM3!' ssh nathan@10.129.156.253 'cat ~/user.txt'",
            "img": ["04-user.png"],
            "cap": "الإثبات الأول.",
            "flag": "ee255326af06a65ed4cc7b2088aa983a",
        },
        {
            "id": "privesc", "title": "الآلة اسمها Cap لسبب",
            "p": [
                "getcap -r / يجيب فوراً: /usr/bin/python3.8 يحمل cap_setuid. مفسّر بصلاحية setuid هو غلاف root بخطوات إضافية — سطر واحد، بلا مترجم، بلا بهلوانيات GTFOBins خارج os.setuid(0) المعتاد.",
            ],
            "cmd": "getcap -r / 2>/dev/null\n/usr/bin/python3.8 -c 'import os; os.setuid(0); os.system(\"cat /root/root.txt\")'",
            "img": ["05-getcap.png", "06-root.png"],
            "cap": "يميناً: قائمة الصلاحيات. يساراً: السطر الواحد والإثبات الثاني.",
            "flag": "3a56b3519a82e75172d1010a24be5561",
            "box": {"type": "warn", "title": "اقرأ اسم الآلة",
                    "text": "حين يكون اسم الآلة Cap والترقية عبر capability، فالتلميح كان في العنوان. sudo -l كان طريقاً مسدوداً — الآلة لم تُعدّ sudo أصلاً."},
        },
        {
            "id": "wrap", "title": "إغلاق الحلقة",
            "p": [
                "العلامتان أُرسلتا عبر واجهة المنصة في نفس الجلسة، والآلة أُوقفت من سطر الأوامر، والهدف التالي شُغّل دون فتح متصفح. كل الآلة درس في أخطاء الاحتفاظ بالبيانات: أي ميزة تحتفظ ببيانات بعد انتهاء الجلسة التي أنشأتها هي أداة تسريب جاهزة، وتطبيقات المراقبة أفضل أرض صيد لها.",
            ],
            "img": ["07-api.png"],
            "cap": "إرسال العلامات عبر الـ API: machine_pwned true.",
        },
    ],
})

HOME_ADD = {
    "en": "An Easy box that falls to reading, not fuzzing: a retention bug serves an old pcap with cleartext FTP creds, and a setuid-capable python3.8 closes it.",
    "fr": "Une box Easy qui tombe à la lecture, pas au fuzz : un bug de rétention sert un vieux pcap avec des creds FTP en clair, et un python3.8 cap_setuid la ferme.",
    "ar": "آلة Easy تسقط بالقراءة لا بالفحص العشوائي: خطأ احتفاظ بالبيانات يقدّم pcap قديماً ببيانات FTP صريحة، و python3.8 بصلاحية setuid يختمها.",
}
