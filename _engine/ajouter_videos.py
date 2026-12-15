"""ajouter_videos.py v1.1.0 (15/12/2026 : vidéo n° 6 SMS ; v1.0.0 09/12/2026) — insère sous le « Short answer » d'une page du blog la vidéo YouTube DictoKey du
même sujet (bloc léger : miniature + lecteur youtube-nocookie chargé AU CLIC seulement, aucun cookie avant).
Né du bilan YouTube du 09/12 (dictokey/video-youtube/BILAN-YOUTUBE-2026-12-09.md) : 27 vues en 1 mois, faute d'exposition ;
le site amène ses propres visiteurs aux vidéos. Idempotent (marqueur dk-video). Met à jour dateModified, modified_time, sitemap.
Usage : python _engine/ajouter_videos.py [--dry]"""
import re, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent.parent
JOUR = "2026-12-15"
VIDEOS = {  # page -> (id YouTube, phrase d'intro)
    "how-to-enable-voice-typing-android": ("hicj1HfBfCo", "Turning on voice typing on Android and getting punctuation added automatically, step by step."),
    "gboard-voice-typing-not-working": ("E4Qa0fQgPsA", "The microphone is missing from the keyboard: the checks to make, step by step."),
    "samsung-voice-typing-not-working": ("u373e1erueA", "Turning on voice typing on a Samsung Galaxy, and what to do when it does not work."),
    "voice-typing-for-parkinsons-tremors": ("sMpa2BSfUMg", "Writing on your phone with your voice when your hands hurt or shake."),
    "voice-to-text-android-messages": ("LDZhnC6NcT4", "Sending a text message with your voice on Android, step by step."),
    "wispr-flow-alternative": ("UZhoO3CHB2k", "A free alternative to Wispr Flow on Android, without an account, shown on a real phone."),
}
SCRIPT = ('<script>document.querySelectorAll(".dk-video a[data-id]").forEach(function(a){a.addEventListener("click",function(e){'
          'e.preventDefault();var f=document.createElement("iframe");f.src="https://www.youtube-nocookie.com/embed/"+a.dataset.id+"?autoplay=1&rel=0";'
          'f.title=a.dataset.titre;f.allow="autoplay; encrypted-media; picture-in-picture";f.allowFullscreen=true;'
          'f.style.cssText="position:absolute;inset:0;width:100%;height:100%;border:0";a.replaceWith(f);});});</script>')
def bloc(vid, intro, titre):
    return f'''
  <!-- dk-video {vid} -->
  <div class="dk-video" style="margin:28px 0">
    <p style="margin:0 0 10px"><strong>Video tutorial (about 2 min).</strong> {intro} Narrated in French, with an English audio track (YouTube picks it from your language, or choose it under Settings, Audio track) and English subtitles.</p>
    <div style="position:relative;aspect-ratio:16/9;border-radius:12px;overflow:hidden;background:#111">
      <a href="https://www.youtube.com/watch?v={vid}" data-id="{vid}" data-titre="{titre}" style="position:absolute;inset:0;display:block" aria-label="Play the video: {titre}">
        <img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360" style="width:100%;height:100%;object-fit:cover">
        <span aria-hidden="true" style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:76px;height:54px;border-radius:14px;background:#e62117;color:#fff;font-size:26px;line-height:54px;text-align:center">&#9654;</span>
      </a>
    </div>
  </div>
  {SCRIPT}
'''
dry = "--dry" in sys.argv
sm = (ICI / "sitemap.xml").read_text(encoding="utf-8")
for slug, (vid, intro) in VIDEOS.items():
    p = ICI / "blog" / f"{slug}.html"; t = p.read_text(encoding="utf-8")
    if f"dk-video {vid}" in t: print("déjà fait", slug); continue
    titre = re.search(r"<h1>(.*?)</h1>", t, re.S).group(1); titre = re.sub(r"<[^>]+>", "", titre).replace('"', "&quot;")
    i = t.index('<div class="tldr">'); j = t.index("</div>", i) + len("</div>")
    t = t[:j] + "\n" + bloc(vid, intro, titre) + t[j:]
    t = re.sub(r'(<meta property="article:modified_time" content=")[^"]*(")', rf"\g<1>{JOUR}\2", t, count=1)
    t = re.sub(r'("dateModified": ")[^"]*(")', rf"\g<1>{JOUR}T08:00:00+00:00\2", t, count=1)
    url = f"https://dictokey.com/blog/{slug}.html"
    sm = re.sub(rf"(<loc>{re.escape(url)}</loc>\s*<lastmod>)[^<]*(</lastmod>)", rf"\g<1>{JOUR}\2", sm, count=1)
    if not dry: p.write_text(t, encoding="utf-8")
    print("ajouté" if not dry else "à ajouter", slug, vid)
if not dry: (ICI / "sitemap.xml").write_text(sm, encoding="utf-8")
