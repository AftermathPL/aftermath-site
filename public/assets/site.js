/* AFTERMATH · language (EN/PL), light/dark mode, menu, copy. Both languages live in the markup (.i-en / .i-pl). */
(function(){
  var d=document.documentElement;
  var UI={en:{copied:"Copied",copyFail:"Select the text and copy it manually"},pl:{copied:"Skopiowano",copyFail:"Zaznacz tekst i skopiuj ręcznie"}};
  function save(k,v){try{localStorage.setItem(k,v);}catch(e){}}
  function lang(){return d.dataset.lang==="pl"?"pl":"en";}

  function syncButtons(){
    document.querySelectorAll("[data-set-lang]").forEach(function(b){b.setAttribute("aria-pressed",String(b.dataset.setLang===lang()));});
    var dark=d.dataset.mode==="dark";
    document.querySelectorAll("[data-set-mode]").forEach(function(b){b.setAttribute("aria-pressed",String((b.dataset.setMode==="dark")===dark));});
    d.lang=lang();
    var t=d.dataset["title"+(lang()==="pl"?"Pl":"En")]; if(t) document.title=t;
    var mc=document.querySelector('meta[name="theme-color"]'); if(mc) mc.content=dark?"#0E1116":"#EEF0F3";
  }
  document.addEventListener("click",function(e){
    var b=e.target.closest("[data-set-lang]");
    if(b){d.dataset.lang=b.dataset.setLang;save("am-lang",b.dataset.setLang);syncButtons();return;}
    var m=e.target.closest("[data-set-mode]");
    if(m){d.dataset.mode=m.dataset.setMode;save("am-mode",m.dataset.setMode);syncButtons();return;}
    var c=e.target.closest("[data-copy]");
    if(c){
      var el=document.getElementById(c.dataset.copy), txt=el.textContent.trim();
      var fallback=function(){var r=document.createRange();r.selectNodeContents(el);var s=getSelection();s.removeAllRanges();s.addRange(r);say(UI[lang()].copyFail);};
      try{navigator.clipboard.writeText(txt).then(function(){say(UI[lang()].copied);},fallback);}catch(err){fallback();}
    }
  });

  var mb=document.querySelector(".menu-btn"), ln=document.querySelector(".links");
  if(mb&&ln) mb.addEventListener("click",function(){var o=ln.classList.toggle("open");mb.setAttribute("aria-expanded",String(o));});

  var toast=document.getElementById("toast"), tt;
  function say(m){if(!toast)return;toast.textContent=m;toast.classList.add("show");clearTimeout(tt);tt=setTimeout(function(){toast.classList.remove("show");},1800);}

  var yr=document.getElementById("yr"); if(yr) yr.textContent=new Date().getFullYear();
  syncButtons();
})();
