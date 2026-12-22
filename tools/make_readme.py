"""Builds README.md of the profile from the data below."""
import os
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USER = "Ho3einX"
GH = "https://github.com/" + USER
BG = "0A0710"
RED = "FF2E4D"
VIOLET = "8B5CF6"
TEXT = "ECEAF4"

GIF_MOON = "https://media1.tenor.com/m/Eyu5a5GykrEAAAAd/mugen-samurai-champloo.gif"
GIF_KENSHIN = "https://media1.tenor.com/m/E-O1qD0rZiQAAAAC/kenshin.gif"
GIF_DUEL = "https://media1.tenor.com/m/5Celn-ccD-oAAAAC/anime-sword.gif"
GIF_AFRO = "https://media1.tenor.com/m/QFnwijPpykgAAAAC/vjb.gif"


def badge(label, logo, color=RED, bg="140A12", style="for-the-badge", logo_color=None):
    return ('<img src="https://img.shields.io/badge/%s-%s?style=%s&logo=%s&logoColor=%s" alt="%s" />'
            % (quote(label.replace("-", "--").replace("_", "__")), bg, style, quote(logo), logo_color or color, label))


def tech(label, logo, logo_color):
    return badge(label, logo, logo_color, "0B0B0F", "flat-square", logo_color)


def section(key, title):
    return '<p align="center"><img src="assets/section-%s.svg" width="100%%" alt="%s" /></p>\n' % (key, title)


DIVIDER = '<p align="center"><img src="assets/divider.svg" width="100%" alt="" /></p>\n'


def pin(repo, color=RED):
    return ('<a href="%s/%s"><img width="49%%" src="https://github-readme-stats.vercel.app/api/pin/?username=%s&repo=%s'
            '&theme=dark&hide_border=true&bg_color=%s&title_color=%s&icon_color=%s&text_color=%s" alt="%s" /></a>'
            % (GH, repo, USER, repo, BG, color, VIOLET if color == RED else RED, TEXT, repo))


FORGE = [
    ("⚔️", "Messenger Frameworks & Bots", "Typed async SDKs and bots, built from protocol research", [
        ("PyEitaa", "Python framework for the Eitaa messenger: login, sessions, events, 440+ raw methods",
         ["Python", "asyncio", "MTProto TL"]),
        ("RubX", "Fully typed async framework for Rubika: user API, Bot API and Rubino",
         ["Python", "asyncio", "typed"]),
        ("RubX-UserBot", "Modular, plugin based Rubika userbot built on RubX", ["Python", "plugins", "SQLite"]),
        ("HaikX", "Telegram self bot with plugins, AI commands and backups", ["Python", "Telegram"]),
        ("InstaX", "Async Instagram automation: commands, middleware, scheduler, workflows", ["Python", "instagrapi"]),
    ]),
    ("🏦", "FinTech API Clients", "Reverse engineered banking & exchange APIs as clean async clients", [
        ("Wepod", "Async client for the Wepod (Pasargad digital bank) API, 260 endpoints", ["Python", "httpx", "async"]),
        ("ZypodBank", "Fast async client for the Zypod (Pasargad teen bank) API, 204 endpoints", ["Python", "httpx", "async"]),
        ("bluFramework", "BluPy: unofficial Python client for the Blu Bank API", ["Python", "API"]),
        ("Nobitex", "Client for the Nobitex crypto exchange API", ["Python", "crypto"]),
    ]),
    ("🛡️", "Security, Reverse Engineering & OSINT", "Tools that open systems up and show how they work", [
        ("DEXFORGE", "Desktop APK workbench: inspect, edit Smali, read Java, rebuild, align, sign", ["Rust", "Tauri 2", "React"]),
        ("osint-telegram", "TELEINT: evidence first Telegram OSINT framework with offline HTML reports", ["Python", "OSINT"]),
        ("NetworkMapperPro", "Offline Android network mapper with port audit and an authorized web testing lab", ["Flutter", "Dart"]),
        ("WifiMapper", "Privacy first Android app that maps nearby WiFi access points with GPS", ["Flutter", "Dart"]),
        ("CryptoX", "Educational message vault with hand built cryptography in pure PHP", ["PHP", "crypto"]),
    ]),
    ("🏯", "Apps & Products", "Offline first, Persian first products for real businesses", [
        ("KarYar", "Business manager for salons, gyms, tutors and repair shops", ["Flutter", "offline first"]),
        ("Gym", "Offline Android gym manager: members, plans, payments, SMS", ["Flutter", "RTL"]),
        ("ANPR", "Vehicle and licence plate recognition with entry/exit log and speed estimation", ["Python", "CV", "GPU"]),
        ("SchoolSmart", "School management for managers, teachers and students", ["HTML", "web"]),
        ("KillZonePage", "Esports tournament platform front end", ["HTML", "web"]),
    ]),
]


def forge():
    out = []
    for icon, title, sub, repos in FORGE:
        out.append('<details open>\n<summary><b>%s&nbsp; %s</b> &nbsp;<sub>%s</sub></summary>\n<br/>\n' % (icon, title, sub))
        out.append('<table width="100%">\n<tr><th align="left">Project</th><th align="left">What it does</th><th align="left">Stack</th></tr>')
        for name, desc, stack in repos:
            chips = " ".join("<code>%s</code>" % s for s in stack)
            out.append('<tr><td><a href="%s/%s"><b>%s</b></a></td><td>%s</td><td>%s</td></tr>' % (GH, name, name, desc, chips))
        out.append("</table>\n</details>\n<br/>\n")
    return "\n".join(out)


def readme():
    typing = ("https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=700&size=20&duration=2800&pause=900"
              "&color=%s&center=true&vCenter=true&width=820&lines=%s" % (RED, ";".join(quote(x).replace("%20", "+") for x in [
                  "侍 Application Engineer",
                  "Reverse Engineering & Binary Analysis",
                  "Security Research & Pentesting",
                  "Android | Windows | Linux",
                  "Build. Break. Understand. Rebuild."])))
    stats = ("https://github-readme-stats.vercel.app/api?username=%s&show_icons=true&hide_border=true&include_all_commits=true"
             "&count_private=true&rank_icon=github&bg_color=%s&title_color=%s&icon_color=%s&text_color=%s&ring_color=%s"
             % (USER, BG, RED, VIOLET, TEXT, RED))
    langs = ("https://github-readme-stats.vercel.app/api/top-langs/?username=%s&layout=compact&hide_border=true&langs_count=8"
             "&bg_color=%s&title_color=%s&text_color=%s" % (USER, BG, RED, TEXT))
    streak = ("https://streak-stats.demolab.com?user=%s&hide_border=true&background=%s&ring=%s&fire=%s&currStreakLabel=%s"
              "&sideLabels=%s&currStreakNum=FFFFFF&sideNums=FFFFFF&dates=9A93AD&stroke=2A1520" % (USER, BG, RED, VIOLET, RED, TEXT))
    views = "https://komarev.com/ghpvc/?username=%s&style=for-the-badge&color=E1062C&label=PROFILE+VIEWS" % USER

    md = []
    md.append('<div align="center">\n')
    md.append('<a href="%s"><img src="assets/hero.svg" width="100%%" alt="Ho3einX, the Crimson Ronin" /></a>\n' % GH)
    md.append('<a href="%s"><img src="%s" alt="Typing tagline" /></a>\n' % (GH, typing))
    md.append("<p>\n  " + "\n  ".join([
        '<img src="%s" alt="Profile views" />' % views,
        '<img src="https://img.shields.io/github/followers/%s?style=for-the-badge&color=8B5CF6&labelColor=0A0710&logo=github&label=FOLLOWERS" alt="Followers" />' % USER,
        '<img src="https://img.shields.io/badge/REPOS-22%2B-E1062C?style=for-the-badge&labelColor=0A0710&logo=git&logoColor=white" alt="Repositories" />',
        '<img src="https://img.shields.io/badge/CODE%20IS%20MY%20KATANA-E1062C?style=for-the-badge&labelColor=0A0710" alt="Code is my katana" />',
    ]) + "\n</p>\n")
    md.append("<sub><i>静かに鍛え、正確に斬る。 · Train in silence. Strike with precision.</i></sub>\n")
    md.append("</div>\n")
    md.append(DIVIDER)

    md.append(section("about", "The warrior's code"))
    md.append('<table>\n<tr>\n<td width="58%" valign="top">\n')
    md.append("I'm a **software engineer** who lives on both sides of the blade: I **build** applications and "
              "**break them open** to see how they really work. I move from the application layer down to protocols, "
              "binaries and memory, then turn what I learn into clean, typed, documented tools.\n")
    md.append("```yaml\nronin:\n  name: Ho3ein\n  alias: CipherX\n  based_in: Iran\n  focus: [application engineering, reverse engineering, security research]\n"
              "  platforms: [Android, Windows, Linux]\n  forging_now: [PyEitaa, RubX, DEXFORGE]\n  code: \"Build. Break. Understand. Rebuild.\"\n```\n")
    md.append('</td>\n<td width="42%%" align="center" valign="middle">\n<img src="%s" width="100%%" alt="Samurai under the moon" />\n</td>\n</tr>\n</table>\n' % GIF_MOON)
    md.append(DIVIDER)

    md.append(section("identity", "Professional identity"))
    md.append('<table>\n<tr>\n<td width="50%" valign="top">\n\n**🛠️ Engineering**\n\n'
              "- Senior application engineering\n- Software architecture & clean design\n- Android application engineering\n"
              "- Windows desktop engineering\n- Linux systems & tooling\n- Async SDKs for real world APIs\n\n</td>\n"
              '<td width="50%" valign="top">\n\n**🗡️ Research & Security**\n\n'
              "- Reverse engineering & binary analysis\n- Protocol & API reverse engineering\n- Web & application penetration testing\n"
              "- Vulnerability research\n- Mobile app analysis (APK, Smali, native)\n- Anti debug & anti tamper concepts\n\n</td>\n</tr>\n</table>\n")
    md.append(DIVIDER)

    md.append(section("arsenal", "Technical arsenal"))
    rows = [
        ("Languages", "python,rust,php,dart,java,kotlin,c,cpp,go,ts,js"),
        ("Apps & Web", "flutter,androidstudio,tauri,react,html,css,bootstrap,nodejs"),
        ("Data & Ops", "sqlite,mysql,postgres,redis,docker,git,github,githubactions"),
        ("Platforms", "linux,windows,kali,ubuntu,bash,powershell,vscode,idea"),
    ]
    md.append('<div align="center">\n<table>\n')
    for name, icons in rows:
        md.append('<tr><td align="right"><b>%s</b></td><td><img src="https://skillicons.dev/icons?i=%s&theme=dark&perline=11" alt="%s" /></td></tr>' % (name, icons, name))
    md.append("</table>\n\n")
    md.append("**🔪 Reverse engineering & security toolkit**\n\n")
    md.append(" ".join([
        badge("Ghidra", "gnometerminal"), badge("x64dbg", "windows"),
        badge("jadx", "android", "3DDC84"), badge("apktool", "android", "3DDC84"), badge("Frida", "hackthebox", VIOLET),
        badge("Burp Suite", "burpsuite", "FF6633"), badge("Wireshark", "wireshark", "1679A7"), badge("Assembly x86/x64", "assemblyscript"),
        badge("Nmap", "kalilinux", VIOLET), badge("OWASP", "owasp"),
    ]) + "\n</div>\n")
    md.append(DIVIDER)

    md.append(section("expertise", "Reverse engineering and security expertise"))
    md.append('<table>\n<tr>\n<td width="62%" valign="top">\n\n'
              "| Domain | Focus |\n|:--|:--|\n"
              "| 🧬 **Binary analysis** | Native binaries · Windows PE internals · static & dynamic analysis |\n"
              "| ⚙️ **Low level** | x86 / x64 assembly · memory analysis · debugging |\n"
              "| 🔓 **Reverse engineering** | Ghidra · x64dbg · binary patching · app modification |\n"
              "| 📱 **Mobile research** | APK reversing · Smali · Android internals · protocol recovery |\n"
              "| 🌐 **Application security** | Web pentesting · vulnerability research · secure architecture |\n"
              "| 🎮 **Game research** | Game internals · anti debug & anti tamper concepts |\n\n")
    md.append('</td>\n<td width="38%%" align="center" valign="middle">\n<img src="%s" width="100%%" alt="Kenshin drawing his sword" />\n</td>\n</tr>\n</table>\n' % GIF_KENSHIN)
    md.append(DIVIDER)

    md.append(section("projects", "The forge"))
    md.append('<div align="center">\n%s\n%s\n<br/>\n%s\n%s\n</div>\n\n' % (pin("PyEitaa"), pin("RubX", VIOLET), pin("DEXFORGE", VIOLET), pin("Wepod")))
    md.append(forge())
    md.append(DIVIDER)

    md.append(section("stats", "Battle record"))
    md.append('<div align="center">\n<img src="%s" width="100%%" alt="Sword duel" />\n<br/><br/>\n' % GIF_DUEL)
    md.append('<a href="%s"><img height="175" src="%s" alt="GitHub stats" /></a>\n' % (GH, stats))
    md.append('<a href="%s"><img height="175" src="%s" alt="Top languages" /></a>\n<br/>\n' % (GH, langs))
    md.append('<img width="70%%" src="%s" alt="Contribution streak" />\n' % streak)
    md.append('</div>\n')
    md.append(DIVIDER)

    md.append(section("contact", "Summon the ronin"))
    md.append('<div align="center">\n<img src="%s" width="420" alt="Afro Samurai" />\n<br/><br/>\n' % GIF_AFRO)
    md.append('<a href="%s"><img src="https://img.shields.io/badge/GitHub-%s-0A0710?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" /></a>\n' % (GH, USER))
    md.append('<a href="mailto:cipherho3einx@gmail.com"><img src="https://img.shields.io/badge/Email-cipherho3einx-0A0710?style=for-the-badge&logo=gmail&logoColor=FF2E4D" alt="Email" /></a>\n')
    md.append('<a href="https://t.me/MrYuXu"><img src="https://img.shields.io/badge/Telegram-MrYuXu-0A0710?style=for-the-badge&logo=telegram&logoColor=8B5CF6" alt="Telegram" /></a>\n')
    md.append("<br/><br/>\n<sub>Open to collaboration on SDKs, reverse engineering research and security reviews.</sub>\n</div>\n\n")
    md.append('<p align="center"><img src="assets/footer.svg" width="100%" alt="一刀両断" /></p>\n')
    md.append('<p align="center"><sub>CODE WITH DISCIPLINE · RESEARCH WITH CURIOSITY · BUILD WITH PRECISION</sub></p>\n')

    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))


if __name__ == "__main__":
    readme()
