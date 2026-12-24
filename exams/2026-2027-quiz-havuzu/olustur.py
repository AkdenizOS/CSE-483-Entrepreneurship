#!/usr/bin/env python3
"""sorular.json dosyasını denetler, konu dosyalarını ve README.md'yi üretir.

Kullanım: python3 olustur.py
"""
import collections
import json
import pathlib
import re
import unicodedata

HERE = pathlib.Path(__file__).parent
LAB = "https://akdenizos.org/lab/cse-483/quiz-havuzu.html"
LETTERS = "abcde"

pool = json.loads((HERE / "sorular.json").read_text(encoding="utf-8"))
sources, topics, questions = pool["sources"], pool["topics"], pool["questions"]
attempts = [s for s in sources if s.startswith("deneme")]
ND = len(attempts)


def key(text):
    """Büyük/küçük harf, noktalama, boşluk ve özel karakter (Ⅰ = I) farkını yok sayan karşılaştırma anahtarı."""
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"[\W_]+", "", text.replace("İ", "i").replace("I", "ı").lower().replace("ı", "i"))


def asked(q):
    return sum(s in attempts for s in q["sources"])


def in_quiz(q):
    """Hocanın quizinde çıktığı biliniyor: bir denemede ya da csehavuz'un "Çıkmış quiz" grubunda var."""
    return asked(q) > 0 or "csehavuz" in q["sources"]


def in_book_test(q):
    return "Kendimizi Sınayalım" in q["ref"]


def check():
    ids, stems = set(), collections.defaultdict(list)
    topic_ids = {t["id"] for t in topics}
    for q in questions:
        where = q["id"]
        assert where not in ids, f"{where}: id tekrar ediyor"
        ids.add(where)
        # Kitap aynı soru metnini farklı şıklarla iki kez kullanabiliyor; ortak şık varsa aynı sorudur.
        same_stem, options = stems[key(q["stem"])], {key(o) for o in q["options"]}
        for other, other_options in same_stem:
            assert not options & other_options, f"{where}: {other} ile aynı soru"
        same_stem.append((where, options))
        assert q["topic"] in topic_ids, f"{where}: bilinmeyen konu {q['topic']}"
        assert len(q["options"]) == 5 == len({key(o) for o in q["options"]}), f"{where}: 5 farklı şık olmalı"
        assert 0 <= q["answer"] < 5, f"{where}: cevap 0-4 olmalı"
        assert q["sources"] and set(q["sources"]) <= set(sources), f"{where}: bilinmeyen kaynak"


def asked_text(q):
    if asked(q):
        return f"{asked(q)}/{ND} deneme"
    return "quizde çıktı, sayısı belli değil" if in_quiz(q) else "henüz çıkmadı"


def topic_page(topic, items):
    kind = "video notu" if topic["group"] == "video" else "bölüm notu"
    out = [f"# {topic['title']}", "", f"{len(items)} soru. Konu anlatımı: [{kind}](../../{topic['note']}). Havuzun geneli: [README](README.md).", ""]
    for i, q in enumerate(items, 1):
        out += [f"## Soru {i}", "", f"**Kaç kez soruldu:** {asked_text(q)}", "", q["stem"].replace("\n", "  \n"), ""]
        out += [f"- {LETTERS[j]}) {o}" for j, o in enumerate(q["options"])]
        out += ["", "<details>", "<summary>Cevap</summary>", "", f"**{LETTERS[q['answer']]}) {q['options'][q['answer']]}**", "", q["why"], ""]
        if "note" in q:
            out += [f"**Dikkat:** {q['note']}", ""]
        out += [f"Kaynak: {q['ref']}. Görüldüğü yer: {', '.join(q['sources'])}.", "", "</details>", ""]
    return "\n".join(out).rstrip() + "\n"


def short(text, limit=110):
    text = text.replace("\n", " ").replace("|", "/")
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


def readme(by_topic, place):
    group = {g: [t for t in topics if t["group"] == g] for g in ("video", "kosgeb")}
    group_of = {t["id"]: t["group"] for t in topics}
    per = lambda t, a: sum(a in q["sources"] for q in by_topic[t["id"]])
    in_group = lambda g: [q for q in questions if group_of[q["topic"]] == g]
    split = lambda qs, bold="": " | ".join(f"{bold}{sum(in_quiz(q) == seen for q in qs)}{bold}" for seen in (True, False))
    video, kosgeb = in_group("video"), in_group("kosgeb")
    quiz = [q for q in questions if in_quiz(q)]
    repeated = [q for q in questions if asked(q) > 1]
    count = collections.Counter(map(asked, questions))

    out = ["# Quiz soru havuzu (2026-2027)", "",
           f"CSE 483 finaline hazırlık için **{len(questions)} benzersiz soru**, iki grupta:", "",
           f"- **Quiz havuzu ({len(quiz)} soru):** Moodle quizlerinde çıktığı bilinen sorular. Hoca soruları bu havuzdan seçiyor, finalde de gelebilirler.",
           f"- **Henüz çıkmamış KOSGEB soruları ({len(questions) - len(quiz)} soru):** çoğu kitabın \"Kendimizi Sınayalım\" testlerinden. Quizlerdeki KOSGEB sorularının çoğu da o testlerden geldi.", "",
           "Bir soru yeni bir denemede çıkınca kendiliğinden ilk gruba geçer. Soruların paylaşılmasına hoca izin verdi.", "",
           f"**[Quiz olarak çöz]({LAB})** (lab sayfası soruları bu klasördeki `sorular.json` dosyasından okur).", "",
           "Sorular iki kaynaktan geliyor: *Entrepreneurship for Engineers* videoları (İngilizce) ve *KOSGEB Girişimcilik",
           "El Kitabı* (Türkçe). Her video ve bölüm ayrı dosyada. Cevaplar kapalı durur; önce çöz, sonra \"Cevap\"a tıkla.", "",
           "**Şık harfini değil, şıkkın metnini öğren.** KOSGEB şıklarının sırası denemeden denemeye değişiyor. Video sorularında şimdiye kadar hep aynıydı, ama buna güvenme.", "",
           "Tablolarda \"Çıkan\" ve \"Çıkmayan\" yukarıdaki iki gruptur; D1, D2… o denemede konudan kaç soru çıktığını gösterir.", ""]
    for g, title in (("video", "Video soruları (İngilizce)"), ("kosgeb", "KOSGEB soruları (Türkçe)")):
        out += [f"## {title}", "", "| Konu | Çıkan | Çıkmayan | " + " | ".join(f"D{i}" for i in range(1, ND + 1)) + " |", "|------|" + "---|" * (ND + 2)]
        out += [f"| [{t['title']}]({t['file']}) | {split(by_topic[t['id']])} | " + " | ".join(str(per(t, a)) for a in attempts) + " |" for t in group[g]]
        out += [f"| **Toplam** | {split(in_group(g), '**')} | " + " | ".join(f"**{sum(per(t, a) for t in group[g])}**" for a in attempts) + " |", ""]

    out += ["## En çok sorulanlar", "", "| Kaç denemede çıktı | Soru sayısı |", "|---------|-------------|"]
    out += [f"| {n}/{ND} | {count[n]} |" for n in range(ND, -1, -1)]
    out += ["", "0 olanlar yalnızca derlemede, csehavuz'da veya kitap testlerinde var; bunlar bir deneme olmadığı için sayıma girmiyor. Birden çok kez çıkanlar:", "", "| Kaç kez | Soru | Yer |", "|---------|------|-----|"]
    for q in sorted(repeated, key=lambda q: -asked(q)):
        t, i = place[q["id"]]
        out.append(f"| {asked(q)}/{ND} | {short(q['stem'])} | [{t['title'].split(':')[0]}, Soru {i}]({t['file']}#soru-{i}) |")

    seen_v, seen_k = [q for q in video if asked(q)], [q for q in kosgeb if asked(q)]
    old = lambda qs: sum("derleme" in q["sources"] for q in qs)
    again = lambda qs: sum(asked(q) > 1 for q in qs)
    out += ["", "## Havuz nasıl çalışıyor", "", f"{ND} denemeden çıkanlar (örnek küçük; finalin aynı düzende olacağı kesin değil):", ""]
    complete = [a for a in attempts if sum(a in q["sources"] for q in questions) == 25]
    if len({tuple(per(t, a) for t in group["video"]) for a in complete}) == 1:
        out.append(f"- **Video soruları kotalı.** 25 sorusu da elimizde olan {len(complete)} denemenin hepsinde her videodan aynı sayıda soru geldi (yukarıdaki tablo). Video 13 ve 14'ten hiç soru yok.")
    out += [f"- **Video:** denemelerde {len(seen_v)} farklı soru görüldü, {old(seen_v)} tanesi derlemede de vardı, {again(seen_v)} tanesi birden çok denemede çıktı.",
            f"- **KOSGEB:** denemelerde {len(seen_k)} farklı soru görüldü, {old(seen_k)} tanesi derlemede de vardı, {again(seen_k)} tanesi birden çok denemede çıktı. {sum(map(in_book_test, seen_k))} tanesi kitabın \"Kendimizi Sınayalım\" testlerinde aynen var.",
            "- Tekrar oranı yüksekse havuz küçük ve büyük ölçüde elimizde demektir; düşükse daha görmediğimiz çok soru vardır.", "",
            "**Çalışma sırası:** önce video sorularının tamamı, sonra quizlerde çıkmış KOSGEB soruları, sonra henüz çıkmamış olanlar.", "",
            "## Kaynaklar ve doğrulama", "", "| Etiket | Ne |", "|--------|----|"]
    out += [f"| {s} | {d} |" for s, d in sources.items()]
    booked = sum(map(in_book_test, kosgeb))
    out += ["", f"- {len(kosgeb)} KOSGEB sorusunun {booked} tanesi kitabın \"Kendimizi Sınayalım\" testlerinde de var ve cevapları kitap anahtarıyla aynı. Kalan {len(kosgeb) - booked} sorunun dayanağı kitap metni.",
            "- Video sorularının resmî bir anahtarı yok. \"deneme\" etiketi olanların cevabı deneme çıktısında görünüyor; yalnız \"derleme\" etiketi olanlarınki çalışma sayfasından geliyor.", "",
            "## Soru eklemek", "",
            "`sorular.json` tek kaynaktır; konu dosyaları ve bu sayfa ondan üretilir, elle düzenleme.", "",
            "1. Yeni deneme için `sources` altına `deneme N` ekle.",
            "2. Soru zaten varsa yalnızca `sources` listesine denemeyi ekle. Yoksa sıradaki `id` ile yeni kayıt aç; var olan `id`leri değiştirme, lab'daki ilerleme onlara bağlı. `answer` doğru şıkkın sırasıdır (0 = a).",
            "3. `python3 olustur.py` çalıştır; tekrar eden soruyu ve eksik alanı yakalar.", "",
            "Lab sayfası `main` dalını okur, push'tan birkaç dakika sonra güncellenir. İsim, öğrenci numarası veya not yazma.", ""]
    return "\n".join(out)


check()
by_topic, place = {}, {}
for topic in topics:
    items = sorted((q for q in questions if q["topic"] == topic["id"]), key=lambda q: (not in_quiz(q), -asked(q)))
    by_topic[topic["id"]] = items
    place.update({q["id"]: (topic, i) for i, q in enumerate(items, 1)})
    (HERE / topic["file"]).write_text(topic_page(topic, items), encoding="utf-8")
(HERE / "README.md").write_text(readme(by_topic, place), encoding="utf-8")
print(f"{len(questions)} soru, {len(topics)} konu, {ND} deneme")
