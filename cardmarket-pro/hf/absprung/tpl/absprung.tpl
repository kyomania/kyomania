<!doctype html>
<html lang="%%LANG%%" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=834, height=1112" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face{font-family:"InterL";src:url(assets/fonts/Inter-Regular.otf);font-weight:400}
@font-face{font-family:"InterL";src:url(assets/fonts/Inter-Medium.otf);font-weight:500}
@font-face{font-family:"InterL";src:url(assets/fonts/Inter-SemiBold.otf);font-weight:600}
@font-face{font-family:"InterL";src:url(assets/fonts/Inter-Bold.otf);font-weight:700}
@font-face{font-family:"InterD";src:url(assets/fonts/InterDisplay-Bold.otf);font-weight:700}
@font-face{font-family:"InterD";src:url(assets/fonts/InterDisplay-SemiBold.otf);font-weight:600}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:834px;height:1112px;overflow:hidden;background:#000}
body{font-family:"InterL",sans-serif;color:#fff;-webkit-font-smoothing:antialiased}
.full{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.glass{position:absolute;border-radius:30px;background:linear-gradient(140deg,rgba(18,44,44,.78),rgba(8,20,22,.72));
 backdrop-filter:blur(18px) saturate(140%);-webkit-backdrop-filter:blur(18px) saturate(140%);
 box-shadow:0 24px 60px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.10);overflow:hidden}
.glass::before{content:"";position:absolute;inset:0;border-radius:inherit;padding:2px;
 background:linear-gradient(135deg,rgba(94,234,212,.85),rgba(45,212,191,.15) 45%,rgba(94,234,212,.55));
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
.sheen{position:absolute;top:0;bottom:0;width:40%;left:0;transform:translateX(-150%);background:linear-gradient(100deg,transparent,rgba(255,255,255,.13),transparent)}
.ib{position:absolute;width:92px;height:92px;border-radius:24px;background:linear-gradient(145deg,#2dd4bf,#0f766e);
 color:#04201d;display:flex;align-items:center;justify-content:center;box-shadow:0 0 30px rgba(45,212,191,.45)}
.ib svg{width:50px;height:50px;stroke-width:2.2}
#hold{}
#facts{position:absolute;left:0;width:834px;top:790px;display:flex;flex-direction:column;align-items:center;gap:14px}
.fact{display:flex;align-items:center;gap:14px;font-family:"InterD";font-weight:700;font-size:30px;color:#0b3b36;white-space:nowrap}
.fact .ck{width:34px;height:34px;flex:none}
.fact .ck circle{fill:#0f8f80;stroke:none}
.fact .ckp{fill:none;stroke:#fff;stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:20;stroke-dashoffset:20}
#welcome{position:absolute;left:0;width:834px;top:1010px;text-align:center;font-family:"InterD";font-weight:600;font-size:30px;color:#0f8f80}
#fade{position:absolute;inset:0;background:#000;opacity:0}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="%%DUR%%" data-width="834" data-height="1112">
 <video id="segA" class="clip full" src="raw.mp4" muted playsinline data-start="0" data-duration="20.0" data-media-start="0" data-track-index="0"></video>
 <img id="hold" class="clip full" src="assets/endhold.png" data-start="20.0" data-duration="%%HOLD%%" data-track-index="0">
 <audio id="mus" src="assets/music-%%LANG%%.wav" data-start="0" data-duration="%%DUR%%" data-track-index="5" data-volume="1"></audio>
%%AUDIO%%
 <div id="facts" class="clip" data-start="%%F0%%" data-duration="%%FD%%" data-track-index="3">%%FACTS%%</div>
 <div id="welcome" class="clip" data-start="%%W%%" data-duration="%%WD%%" data-track-index="4">%%WELCOME%%</div>
 <div id="fade" class="clip" data-start="%%FADE%%" data-duration="0.4" data-track-index="9"></div>
</div>
<script>
const tl=gsap.timeline({paused:true});
const FT=[%%FT%%];
FT.forEach((t,i)=>{tl.fromTo("#f"+i,{opacity:0,y:22,filter:"blur(8px)"},{opacity:1,y:0,filter:"blur(0px)",duration:.5,ease:"power3.out"},t);
 tl.to("#f"+i+" .ckp",{strokeDashoffset:0,duration:.35,ease:"power2.out"},t+.15);});
tl.fromTo("#welcome",{opacity:0,y:16},{opacity:1,y:0,duration:.6,ease:"power3.out"},%%W%%);
tl.fromTo("#fade",{opacity:0},{opacity:1,duration:.4},%%FADE%%);
window.__timelines=window.__timelines||{}; window.__timelines["main"]=tl;
</script>
</body>
</html>
