#!/usr/bin/env python3
"""Quiz havuzunu ve ek soruları denetler, iki klasörün konu dosyalarını ve README.md'lerini,
bir de lab sayfasının menüsünü (lab/menu.json) ve arama dizinini üretir.

Kullanım: python3 exams/olustur.py
"""
import collections
import html
import json
import pathlib
import re
import runpy
import unicodedata

HERE = pathlib.Path(__file__).parent
POOL_DIR = HERE / "2026-2027-quiz-havuzu"
EXTRA_DIR = HERE / "2026-2027-ek-sorular"
MENU = HERE.parent / "lab" / "menu.json"
LAB = "https://akdenizos.org/lab/cse-483/quiz-havuzu.html"
LETTERS = "abcde"

pool = json.loads((POOL_DIR / "sorular.json").read_text(encoding="utf-8"))
extra = json.loads((EXTRA_DIR / "sorular.json").read_text(encoding="utf-8"))
topics, groups = pool["topics"], extra["groups"]
sources = pool["sources"] | extra["sources"]
attempts = [s for s in pool["sources"] if s.startswith("deneme")]
ND = len(attempts)


def key(text):
    """Büyük/küçük harf, noktalama, boşluk ve özel karakter (Ⅰ = I) farkını yok sayan karşılaştırma anahtarı."""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("İ", "i").replace("I", "ı").lower().replace("ı", "i")
    return re.sub(r"[\W_]+", "", text)


def asked(q):
    return sum(s in attempts for s in q["sources"])


def in_quiz(q):
    """Hocanın quizinde çıktığı biliniyor: bir denemede ya da csehavuz'un "Çıkmış quiz" grubunda var."""
    return asked(q) > 0 or "csehavuz" in q["sources"]


def in_book_test(q):
    return "Kendimizi Sınayalım" in q["ref"]


def check():
    ids, seen = set(), {}
    topic_ids, group_ids = {t["id"] for t in topics}, {g["id"] for g in groups}
    for q in pool["questions"] + extra["questions"]:
        where = q["id"]
        assert where not in ids, f"{where}: id tekrar ediyor"
        ids.add(where)
        # "Hangisi yapı taşı değildir?" gibi bir soru metni başka cevapla yeniden kullanılabiliyor; cevap da aynıysa aynı sorudur.
        same = key(q["stem"]), key(q["options"][q["answer"]])
        assert same not in seen, f"{where}: {seen[same]} ile aynı soru"
        seen[same] = where
        assert q["topic"] in topic_ids, f"{where}: bilinmeyen konu {q['topic']}"
        # key() burada kullanılamaz: "CAC < LTV" ile "CAC > LTV" yalnızca işaretle ayrılıyor.
        assert len({o.strip().casefold() for o in q["options"]}) == len(q["options"]), f"{where}: şıklar farklı olmalı"
        assert 0 <= q["answer"] < len(q["options"]), f"{where}: cevap şık sayısını aşıyor"
        assert q["sources"] and set(q["sources"]) <= set(sources), f"{where}: bilinmeyen kaynak"
    for q in pool["questions"]:
        assert in_quiz(q), f"{q['id']}: quizde çıkmamış, yeri 2026-2027-ek-sorular"
        assert len(q["options"]) == 5, f"{q['id']}: 5 şık olmalı"
    for q in extra["questions"]:
        assert not in_quiz(q), f"{q['id']}: quizde çıkmış, yeri 2026-2027-quiz-havuzu"
        assert q["group"] in group_ids, f"{q['id']}: bilinmeyen grup {q['group']}"
        assert len(q["options"]) in (4, 5), f"{q['id']}: 4 ya da 5 şık olmalı"


def asked_text(q):
    return f"{asked(q)}/{ND} deneme" if asked(q) else "quizde çıktı, sayısı belli değil"


def question(q, number, level):
    out = [f"{level} Soru {number}", ""]
    if in_quiz(q):
        out += [f"**Kaç kez soruldu:** {asked_text(q)}", ""]
    out += [q["stem"].replace("\n", "  \n"), ""]
    out += [f"- {LETTERS[j]}) {o}" for j, o in enumerate(q["options"])]
    out += ["", "<details>", "<summary>Cevap</summary>", "", f"**{LETTERS[q['answer']]}) {q['options'][q['answer']]}**", "", q["why"], ""]
    if "note" in q:
        out += [f"**Dikkat:** {q['note']}", ""]
    return out + [f"Kaynak: {q['ref']}. Görüldüğü yer: {', '.join(q['sources'])}.", "", "</details>", ""]


def intro(topic, count, label):
    kind = "video notu" if topic["group"] == "video" else "bölüm notu"
    return [f"# {topic['title']}", "", f"{count} soru. Konu anlatımı: [{kind}](../../{topic['note']}). {label}: [README](README.md).", ""]


def pool_page(topic, items):
    out = intro(topic, len(items), "Havuzun geneli")
    for i, q in enumerate(items, 1):
        out += question(q, i, "##")
    return out


def extra_page(topic, items):
    out, number = intro(topic, len(items), "Ek soruların geneli"), 0
    for g in groups:
        of_group = [q for q in items if q["group"] == g["id"]]
        if of_group:
            out += [f"## {g['title']}", "", f"{g['note']}.", ""]
        for q in of_group:
            number += 1
            out += question(q, number, "###")
    return out


def short(text, limit=110):
    text = text.replace("\n", " ").replace("|", "/")
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


def source_table(questions, own):
    used = {s for q in questions for s in q["sources"]}
    return ["| Etiket | Ne |", "|--------|----|"] + [f"| {s} | {d} |" for s, d in sources.items() if s in used or s in own]


def pool_readme(by_topic, place):
    questions = pool["questions"]
    group = {g: [t for t in topics if t["group"] == g and by_topic[t["id"]]] for g in ("video", "kosgeb")}
    per = lambda t, a: sum(a in q["sources"] for q in by_topic[t["id"]])
    video, kosgeb = ([q for t in group[g] for q in by_topic[t["id"]]] for g in ("video", "kosgeb"))
    repeated = [q for q in questions if asked(q) > 1]
    count = collections.Counter(map(asked, questions))

    out = ["# Quiz soru havuzu (2026-2027)", "",
           f"CSE 483 Moodle quizlerinde çıktığı bilinen **{len(questions)} benzersiz soru**. Hoca soruları bu havuzdan seçiyor, finalde de gelebilirler.", "",
           f"Quizlerde görülmemiş sorular burada değil, [ek sorular](../{EXTRA_DIR.name}/) klasöründe. Soruların paylaşılmasına hoca izin verdi.", "",
           f"**[Quiz olarak çöz]({LAB}#havuz)** (lab sayfası soruları bu klasördeki `sorular.json` dosyasından okur).", "",
           "Sorular iki kaynaktan geliyor: *Entrepreneurship for Engineers* videoları (İngilizce) ve *KOSGEB Girişimcilik",
           "El Kitabı* (Türkçe). Her video ve bölüm ayrı dosyada. Cevaplar kapalı durur; önce çöz, sonra \"Cevap\"a tıkla.", "",
           "**Şık harfini değil, şıkkın metnini öğren.** KOSGEB şıklarının sırası denemeden denemeye değişiyor. Video sorularında şimdiye kadar hep aynıydı, ama buna güvenme.", "",
           "D1, D2… o denemede konudan kaç soru çıktığını gösterir.", ""]
    for g, title, items in (("video", "Video soruları (İngilizce)", video), ("kosgeb", "KOSGEB soruları (Türkçe)", kosgeb)):
        out += [f"## {title}", "", "| Konu | Soru | " + " | ".join(f"D{i}" for i in range(1, ND + 1)) + " |", "|------|" + "---|" * (ND + 1)]
        out += [f"| [{t['title']}]({t['file']}) | {len(by_topic[t['id']])} | " + " | ".join(str(per(t, a)) for a in attempts) + " |" for t in group[g]]
        out += [f"| **Toplam** | **{len(items)}** | " + " | ".join(f"**{sum(per(t, a) for t in group[g])}**" for a in attempts) + " |", ""]

    out += ["## En çok sorulanlar", "", "| Kaç denemede çıktı | Soru sayısı |", "|---------|-------------|"]
    out += [f"| {n}/{ND} | {count[n]} |" for n in range(ND, -1, -1)]
    out += ["", "0 olanlar csehavuz'un \"Çıkmış quiz\" grubundan; hangi denemede çıktıkları belli olmadığı için sayıma girmiyor. Birden çok kez çıkanlar:", "", "| Kaç kez | Soru | Yer |", "|---------|------|-----|"]
    for q in sorted(repeated, key=lambda q: -asked(q)):
        t, i = place[q["id"]]
        out.append(f"| {asked(q)}/{ND} | {short(q['stem'])} | [{t['title'].split(':')[0]}, Soru {i}]({t['file']}#soru-{i}) |")

    seen_v, seen_k = [q for q in video if asked(q)], [q for q in kosgeb if asked(q)]
    again = lambda qs: sum(asked(q) > 1 for q in qs)
    out += ["", "## Havuz nasıl çalışıyor", "", f"{ND} denemeden çıkanlar (örnek küçük; finalin aynı düzende olacağı kesin değil):", ""]
    complete = [a for a in attempts if sum(a in q["sources"] for q in questions) == 25]
    if len({tuple(per(t, a) for t in group["video"]) for a in complete}) == 1:
        silent = [t["title"].split(":")[0] for t in topics if t["group"] == "video" and not by_topic[t["id"]]]
        out.append(f"- **Video soruları kotalı.** 25 sorusu da elimizde olan {len(complete)} denemenin hepsinde her videodan aynı sayıda soru geldi (yukarıdaki tablo). Hiç soru gelmeyenler: {', '.join(silent)}.")
    out += [f"- **Video:** denemelerde {len(seen_v)} farklı soru görüldü, {again(seen_v)} tanesi birden çok denemede çıktı.",
            f"- **KOSGEB:** denemelerde {len(seen_k)} farklı soru görüldü, {again(seen_k)} tanesi birden çok denemede çıktı. {sum(map(in_book_test, seen_k))} tanesi kitabın \"Kendimizi Sınayalım\" testlerinde aynen var.",
            "- Tekrar oranı yüksekse havuz küçük ve büyük ölçüde elimizde demektir; düşükse daha görmediğimiz çok soru vardır.", "",
            f"**Çalışma sırası:** önce bu havuz, sonra [ek sorulardaki](../{EXTRA_DIR.name}/) KOSGEB kitap testleri, sonra diğer ek sorular.", "",
            "## Kaynaklar ve doğrulama", ""]
    booked = sum(map(in_book_test, kosgeb))
    out += source_table(questions, pool["sources"])
    out += ["", f"- {len(kosgeb)} KOSGEB sorusunun {booked} tanesi kitabın \"Kendimizi Sınayalım\" testlerinde de var ve cevapları kitap anahtarıyla aynı. Kalan {len(kosgeb) - booked} sorunun dayanağı kitap metni.",
            "- Video sorularının resmî bir anahtarı yok; \"deneme\" etiketi olanların cevabı deneme çıktısında görünüyor.", "",
            "## Soru eklemek", "",
            "`sorular.json` tek kaynaktır; konu dosyaları ve bu sayfa ondan üretilir, elle düzenleme.", "",
            "1. Yeni deneme için `sources` altına `deneme N` ekle.",
            "2. Soru zaten varsa yalnızca `sources` listesine denemeyi ekle. Ek sorulardaysa kaydı aynı `id` ile buraya taşı ve `group` alanını sil. Hiç yoksa iki dosyadaki en büyük `id`den sonrakiyle yeni kayıt aç. Var olan `id`leri değiştirme, lab'daki ilerleme onlara bağlı. `answer` doğru şıkkın sırasıdır (0 = a).",
            "3. `python3 exams/olustur.py` çalıştır; tekrar eden, eksik alanı olan ya da yanlış klasörde duran soruyu yakalar.", "",
            "Lab sayfası `main` dalını okur, push'tan birkaç dakika sonra güncellenir. İsim, öğrenci numarası veya not yazma.", ""]
    return out


def extra_readme(by_topic):
    questions = extra["questions"]
    of_group = lambda qs, g: sum(q["group"] == g["id"] for q in qs)
    out = ["# Ek sorular (2026-2027)", "",
           f"CSE 483 finaline çalışmak için **{len(questions)} soru**. **Hiçbiri hocanın quizlerinde görülmedi**; çıktığı bilinen sorular [quiz havuzunda](../{POOL_DIR.name}/). Önce onları bitir.", "",
           "| Grup | Soru | Ne |", "|------|------|----|"]
    out += [f"| {g['title']} | {of_group(questions, g)} | {g['note']} |" for g in groups]
    out += ["", f"**[Quiz olarak çöz]({LAB})** (lab sayfası soruları bu klasördeki `sorular.json` dosyasından okur, her grup ayrı durur).", "",
            "Quiz havuzunda ya da başka bir ek grupta zaten olan sorular tekrar yazılmadı.", "",
            "## Konular", "", "| Konu | " + " | ".join(g["title"] for g in groups) + " |", "|------|" + "---|" * len(groups)]
    out += [f"| [{t['title']}]({t['file']}) | " + " | ".join(str(of_group(by_topic[t["id"]], g)) for g in groups) + " |" for t in topics if by_topic[t["id"]]]
    out += ["", "## Kaynaklar", ""] + source_table(questions, extra["sources"])
    out += ["", "## Soru eklemek", "",
            "`sorular.json` tek kaynaktır; konu dosyaları ve bu sayfa ondan üretilir, elle düzenleme. Konu listesi quiz havuzunun `sorular.json` dosyasındadır.", "",
            f"Buradaki bir soru quizde çıkarsa kaydı [quiz havuzuna](../{POOL_DIR.name}/README.md#soru-eklemek) taşınır. Değişiklikten sonra `python3 exams/olustur.py` çalıştır.", ""]
    return out


def write(folder, questions, page, readme):
    by_topic, place = {}, {}
    for old in folder.glob("*.md"):
        old.unlink()
    for topic in topics:
        items = by_topic[topic["id"]] = sorted((q for q in questions if q["topic"] == topic["id"]), key=lambda q: -asked(q))
        place.update({q["id"]: (topic, i) for i, q in enumerate(items, 1)})
        if items:
            (folder / topic["file"]).write_text("\n".join(page(topic, items)).rstrip() + "\n", encoding="utf-8")
    (folder / "README.md").write_text("\n".join(readme(by_topic, place)), encoding="utf-8")


def lab_menu():
    """Lab'ın sol menüsü. Başlıklar soru dosyalarından ve video sayfalarından gelir; "page" lab'daki sayfadır.
    Etkileşimli derslerin bölümü menu.json'da elle yazılır, olduğu gibi kalır."""
    asked_in, extra_in = (collections.Counter(q["topic"] for q in d["questions"]) for d in (pool, extra))

    def chapters(folder):
        return [{"title": t["title"].replace("Bölüm ", "").replace(":", " ·", 1), "page": f"kosgeb.html?bolum={int(t['id'][-2:])}", "file": t["note"],
                 "questions": {"page": f"quiz-havuzu.html#{t['id']}", "count": asked_in[t["id"]] + extra_in[t["id"]]}}
                for t in topics if t["note"].startswith(f"kosgeb/{folder}/")]

    def video(path):
        title = html.unescape(re.search(r"<h1>(.*?)</h1>", path.read_text(encoding="utf-8"))[1])
        return {"title": f"{int(path.name[:2])} · {title}", "page": f"video-notlari.html?sayfa=tr/{path.name}", "file": f"resources/videos/tr/{path.name}"}

    in_group = collections.Counter(q["group"] for q in extra["questions"])
    videos = [video(p) for p in sorted((HERE.parent / "resources/videos/tr").glob("[0-9]*.html"))]
    lessons = [p for p in json.loads(MENU.read_text(encoding="utf-8"))["parts"] if "slug" in p["items"][0]]
    return {
        "lead": "Quiz soruları, KOSGEB bölümleri ve ders videolarının notları tek yerde.",
        "start": {"title": "Quiz havuzunu çöz", "page": "quiz-havuzu.html#havuz"},
        "questions": [str((d / "sorular.json").relative_to(HERE.parent)) for d in (POOL_DIR, EXTRA_DIR)],
        "parts": [
            {"title": "Sorular", "note": f"Quizlerde çıkan {len(pool['questions'])} soru, ayrıca {len(extra['questions'])} ek soru", "items":
                [{"title": "Tüm sorularda ara", "page": "quiz-havuzu.html"}, {"title": "Quiz havuzu", "page": "quiz-havuzu.html#havuz", "count": len(pool["questions"])}]
                + [{"title": g["title"], "page": f"quiz-havuzu.html#{g['id']}", "count": in_group[g["id"]]} for g in groups]},
            {"title": "KOSGEB final", "note": "İleri Girişimcilik, Bölüm 9–16: not, video özeti ve sorular", "items": chapters("ileri")},
            {"title": "KOSGEB vize", "note": "Geleneksel Girişimcilik, Bölüm 1–8: not, video özeti ve sorular", "items": chapters("geleneksel")},
            {"title": "Ders videoları", "note": f"{len(videos)} videonun görselli notları, Türkçe ve İngilizce", "items": videos},
            *lessons,
        ],
    }


check()
MENU.write_text(json.dumps(lab_menu(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
write(POOL_DIR, pool["questions"], pool_page, pool_readme)
write(EXTRA_DIR, extra["questions"], extra_page, lambda by_topic, place: extra_readme(by_topic))
print(f"havuz {len(pool['questions'])}, ek {len(extra['questions'])} soru, {ND} deneme")
runpy.run_path(str(MENU.with_name("dizin.py")))
