# Engineering Mentor

[English guide](README.en.md)

Ticketni tahlil qilish, kodni mustaqil yozish va bilimni keyinroq tekshirish uchun bitta skill. Barcha rejimlarda o‘zbekcha yoki inglizcha yozish mumkin.

## Boshlash

Shu papkani loyiha sifatida ochsangiz, Codex va Antigravity `.agents/skills` ichidagi fayllarni o‘qiydi. Claude Code uchun `.claude/skills` ichida shu manbaga nisbiy havola bor. Boshqa loyihalarda ham ishlatish uchun Mac’da `Install.command` faylini ikki marta bosing yoki ushbu papkadan quyidagi buyruqni bajaring.

```sh
python3 install.py
```

O‘rnatgich Python 3.9 yoki yangiroq versiyadan foydalanadi. U tarmoqqa ulanmaydi, qo‘shimcha paket so‘ramaydi va har bir dasturga mustaqil nusxa o‘rnatadi. Avvaldan mavjud, mazmuni boshqacha nusxaga tegmaydi. Yangi suhbat ochib, quyidagi usullardan birini sinang.

| Muhit | Sinov so‘rovi |
| --- | --- |
| Codex CLI yoki IDE | `$engineering-mentor mentor Bir event ikki marta kelganda ikkita bildirishnoma chiqyapti. Kodni o‘zim yozaman.` |
| Claude Code | `/engineering-mentor mentor Bir event ikki marta kelganda ikkita bildirishnoma chiqyapti. Kodni o‘zim yozaman.` |
| Antigravity | `/engineering-mentor mentor Bir event ikki marta kelganda ikkita bildirishnoma chiqyapti. Kodni o‘zim yozaman.` |

Kutiladigan birinchi javob muammoni qisqa ifodalaydi va avval nimani tekshirishingiz haqida bitta savol beradi. Yordam kerak bo‘lsa, “hint ber” deb yozing. Rejimlar skill nomidan keyin yoziladi. Ular alohida slash-buyruqlar sifatida o‘rnatilmaydi.

## Rejim tanlash

| Rejim | Qachon foydali |
| --- | --- |
| `analyze` | Jira, GitHub, Confluence yoki berilgan matndan talablar, qabul mezonlari va noaniqliklarni ajratish |
| `normal` yoki `learn` | Avval o‘z rejangiz, keyin qisqa tushuntirish va umumiy quiz |
| `fast` | Savollarsiz ishlash |
| `mentor` | Kodni o‘zingiz yozib, kerak bo‘lganda ishora olish |
| `deep` | Har bir muhim tanlovning sababini muhokama qilish |
| `exam` | Topshiriqni mustaqil bajarib, oxirida baho olish |
| `explain` | Bitta misol orqali kod yoki ma’lumot oqimini o‘rganish |
| `quiz` | Berilgan mavzu yoki ticket bo‘yicha yangi savollar |
| `review` | Takrorlash muddati yetgan savollar |
| `progress`, `weekly`, `roadmap` | Natijalar, oxirgi yetti kun yoki keyingi o‘quv rejasi |
| `journal` | Jurnalni boshqarish |

Bir misol. `/engineering-mentor analyze ABC-123. Quizni o‘tkazib yubor.` Agar Jira ulanishi bo‘lmasa, ticket matnini joylang. Skill kirish huquqini o‘zi yaratmaydi. Shu suhbatda boshqa o‘xshash quiz skillini ham chaqirish shart emas.

## Bir loyihada umumiy tarix

Jurnal boshida o‘chiq. Kerakli loyihada “Engineering Mentor, shu loyiha uchun jurnalni yoq” deb yozing. “Bugun qayd qilma” bir suhbatga, “avtomatik jurnalni o‘chir” keyingi suhbatlarga ta’sir qiladi. O‘chirilganda eski natijalar qoladi.

Natijalar `~/dev-learning/project-<hash>/` ichida mahalliy SQLite faylida ochiq holda saqlanadi. Uchala dastur bir kompyuterda, bir foydalanuvchi bilan bir xil loyiha va jurnal papkasiga kira olsa, tarixni bo‘lishadi. Git ishlatilmasa, har safar bir xil loyiha papkasidan boshlang. Alohida bulut sessiyalari va boshqa qurilmalar o‘rtasida avtomatik sinxronlash yo‘q. Faylga kirish cheklansa, suhbatda davom etish mumkin.

Ish joyingizda qayd saqlash qoidalarini tekshiring. Maxfiy ma’lumotlarni kiritmang. Jurnal agentning qisqa, umumlashtirilgan qaydlariga tayanadi. U kod yozayotganingizni fonda kuzatmaydi. `weekly` va `review` so‘ralgan paytda ishlaydi.

## O‘rnatish variantlari

| Buyruq | Natija |
| --- | --- |
| `python3 install.py --dry-run` | Faqat papkalarni ko‘rsatadi |
| `python3 install.py --check` | O‘rnatilgan fayllarni manba nusxasi bilan solishtiradi |
| `python3 install.py --target claude` | Bitta dasturga o‘rnatadi. Boshqa variantlar `codex` va `antigravity` |
| `python3 install.py --project /path/to/project` | Faqat ko‘rsatilgan loyihaga nusxa yozadi. Ular version control’da ko‘rinishi mumkin |
| `python3 -B -m unittest discover -s tests` | Vaqtinchalik papkalarda avtomatik testlarni bajaradi |

Bir loyihada takroriy nusxalar ko‘rinmasligi uchun odatda global yoki loyihaga xos o‘rnatishdan bittasini tanlang. Global nusxalar `~/.agents/skills/engineering-mentor`, `~/.claude/skills/engineering-mentor` va `~/.gemini/config/skills/engineering-mentor` papkalarida bo‘ladi. Olib tashlash kerak bo‘lsa, faqat kerakli dasturdagi shu papkani boshqa joyga ko‘chiring. Eski nusxa o‘zgartirilgan bo‘lsa, avval uni saqlang. Yangilash uchun undan keyin o‘rnatgichni yana ishga tushiring.

[Codex hujjatlari](https://developers.openai.com/codex/skills/) · [Claude Code hujjatlari](https://code.claude.com/docs/en/skills) · [Antigravity hujjatlari](https://antigravity.google/docs/skills/)

[Explore all four agent skills · Barcha skilllar](https://github.com/sarvarbekyusupov/agent-skills)
