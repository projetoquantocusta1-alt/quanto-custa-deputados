/* Quanto Custa — bloco de doação (Pix) reutilizável.
   Injeta: (1) um quadro no rodapé e (2) um botão flutuante "Apoiar" que abre um painel.
   Cada página só precisa incluir este script e ter o arquivo pix-qr.png na mesma pasta.
   O QR e o código "copia e cola" apontam para o MESMO Pix (validado por CRC). */
(function () {
  "use strict";
  if (window.__qcDoacao) return; window.__qcDoacao = true;

  var PIX = "00020126580014br.gov.bcb.pix013644890239-d1b4-4fd2-bae4-d18dee1618075204000053039865802BR5911BRMA73706466009Sao Paulo610901227-20062230519daqr16019030097749163048154";
  var QR = (document.currentScript && document.currentScript.src || "").replace(/[^/]*$/, "") + "pix-qr.png";

  var CSS = `
  .qc-doar{background:linear-gradient(180deg,#fffdf7,#fff);border:1px solid #ecd9ad;border-radius:14px;
    padding:20px;margin:22px 0;box-shadow:0 2px 14px rgba(16,36,58,.06);color:#1B2733;
    font-family:Manrope,"Segoe UI",system-ui,sans-serif;line-height:1.5}
  .qc-doar h3{margin:0 0 6px;font-size:18px;color:#10243A;display:flex;align-items:center;gap:8px;font-weight:800}
  .qc-doar p{margin:0 0 10px;font-size:14.5px;color:#1B2733}
  .qc-doar .qc-sug{color:#10243A;font-weight:700}
  .qc-doar .qc-grid{display:flex;gap:18px;align-items:center;flex-wrap:wrap}
  .qc-doar .qc-qr{flex:0 0 auto;background:#fff;border:1px solid #DDE3EA;border-radius:12px;padding:8px;line-height:0}
  .qc-doar .qc-qr img{width:150px;height:150px;display:block;border-radius:6px}
  .qc-doar .qc-lado{flex:1 1 220px;min-width:220px}
  .qc-doar .qc-rot{font-size:12px;color:#5B6878;margin:0 0 6px}
  .qc-cola{display:flex;gap:8px;align-items:stretch}
  .qc-cola code{flex:1 1 auto;min-width:0;background:#F7F9FB;border:1px solid #DDE3EA;border-radius:8px;
    padding:9px 11px;font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:11px;color:#5B6878;
    white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .qc-copiar{flex:0 0 auto;border:0;border-radius:8px;cursor:pointer;background:#10243A;color:#fff;
    font-family:inherit;font-weight:700;font-size:13.5px;padding:0 16px;display:inline-flex;
    align-items:center;justify-content:center;gap:7px;white-space:nowrap;transition:background .15s}
  .qc-copiar:hover{background:#1b3a5c}
  .qc-copiar.qc-ok{background:#16865D}
  .qc-doar .qc-obs{margin:12px 0 0;font-size:12px;color:#5B6878}
  .qc-doar .qc-obs b{color:#10243A}

  #qc-doar-btn{position:fixed;right:16px;bottom:16px;z-index:38;border:0;cursor:pointer;
    background:#D69A32;color:#3a2d08;font-family:Manrope,"Segoe UI",system-ui,sans-serif;font-weight:800;
    font-size:14px;padding:11px 17px;border-radius:999px;box-shadow:0 6px 20px rgba(16,36,58,.22);
    display:inline-flex;align-items:center;gap:8px;transition:filter .15s,transform .15s}
  #qc-doar-btn:hover{filter:brightness(1.05);transform:translateY(-1px)}
  #qc-doar-painel{position:fixed;right:16px;bottom:72px;z-index:39;width:min(360px,calc(100vw - 32px));display:none}
  #qc-doar-painel.qc-aberto{display:block;animation:qcSobe .18s ease}
  @keyframes qcSobe{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
  #qc-doar-painel .qc-doar{margin:0;position:relative}
  #qc-doar-painel .qc-fechar{position:absolute;top:10px;right:10px;border:0;background:transparent;
    font-size:22px;line-height:1;color:#5B6878;cursor:pointer;padding:0;width:28px;height:28px}
  #qc-doar-painel .qc-grid{flex-direction:column;align-items:stretch;gap:12px}
  #qc-doar-painel .qc-qr{align-self:center}
  #qc-doar-painel .qc-qr img{width:168px;height:168px}
  #qc-doar-painel .qc-lado{flex:0 0 auto}
  #qc-doar-painel .qc-cola{flex-direction:column}
  #qc-doar-painel .qc-copiar{padding:11px 16px}
  /* empilha acima do botão "Gerar imagem" quando ele existe */
  body.qc-tem-gerador #qc-doar-btn{bottom:70px}
  body.qc-tem-gerador #qc-doar-painel{bottom:126px}
  /* some quando uma ficha em tela cheia está aberta */
  body.qc-ficha-aberta #qc-doar-btn,body.qc-ficha-aberta #qc-doar-painel{display:none}
  @media (max-width:560px){#qc-doar-btn span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}#qc-doar-btn{padding:12px}}
  `;

  function corpo(compacto) {
    var introP = compacto
      ? "Somos <b>pesquisadores independentes</b> e manter este trabalho gratuito tem custos."
      : "Somos <b>pesquisadores independentes</b>. Reunir, conferir e organizar os dados públicos que você vê aqui tem custos — e é com o apoio de quem usa o site que mantemos tudo <b>gratuito</b> e seguimos melhorando o material.";
    var obs = compacto ? "" :
      '<p class="qc-obs">Pagamento via <b>Pix</b>. Você escolhe o valor no seu aplicativo do banco.</p>';
    return (
      '<h3>💛 Apoie esta pesquisa</h3>' +
      '<p>' + introP + '</p>' +
      '<p class="qc-sug">Qualquer valor já ajuda — e, para quem puder, sugerimos R$ 15,90.</p>' +
      '<div class="qc-grid">' +
        '<div class="qc-qr"><img src="' + QR + '" alt="QR Code Pix para doação" width="150" height="150" loading="lazy"></div>' +
        '<div class="qc-lado">' +
          '<p class="qc-rot">🔑 Pix — aponte a câmera para o QR Code ou copie o código:</p>' +
          '<div class="qc-cola"><code>' + PIX.slice(0, 22) + '…' + PIX.slice(-9) + '</code>' +
            '<button type="button" class="qc-copiar">📋 Copiar código Pix</button></div>' +
          obs +
        '</div>' +
      '</div>'
    );
  }

  function ligarCopiar(scope) {
    scope.querySelectorAll(".qc-copiar").forEach(function (b) {
      b.addEventListener("click", function () {
        var done = function () {
          var t = b.innerHTML; b.classList.add("qc-ok"); b.innerHTML = "✓ Copiado!";
          setTimeout(function () { b.classList.remove("qc-ok"); b.innerHTML = t; }, 1900);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(PIX).then(done, function () { legado(); done(); });
        } else { legado(); done(); }
        function legado() {
          try {
            var ta = document.createElement("textarea"); ta.value = PIX;
            ta.style.position = "fixed"; ta.style.opacity = "0"; document.body.appendChild(ta);
            ta.focus(); ta.select(); document.execCommand("copy"); document.body.removeChild(ta);
          } catch (e) {}
        }
      });
    });
  }

  function montar() {
    var st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);

    // (1) quadro no rodapé
    var card = document.createElement("section");
    card.className = "qc-doar"; card.setAttribute("aria-label", "Apoie esta pesquisa");
    card.innerHTML = corpo(false);
    var rod = document.querySelector(".rodape");
    if (rod && rod.parentNode) rod.parentNode.insertBefore(card, rod);
    else (document.querySelector("main, .conteudo") || document.body).appendChild(card);

    // (2) botão flutuante + painel
    var btn = document.createElement("button");
    btn.id = "qc-doar-btn"; btn.type = "button";
    btn.setAttribute("aria-haspopup", "dialog"); btn.setAttribute("aria-expanded", "false");
    btn.title = "Apoiar o projeto com um Pix";
    btn.innerHTML = '💛 <span>Apoiar</span>';

    var pa = document.createElement("div");
    pa.id = "qc-doar-painel"; pa.setAttribute("role", "dialog"); pa.setAttribute("aria-label", "Apoie esta pesquisa");
    pa.innerHTML = '<section class="qc-doar"><button type="button" class="qc-fechar" aria-label="Fechar">×</button>' + corpo(true) + '</section>';

    document.body.appendChild(btn); document.body.appendChild(pa);
    if (document.getElementById("qc-ger-btn")) document.body.classList.add("qc-tem-gerador");

    function abrir(v) {
      pa.classList.toggle("qc-aberto", v); btn.setAttribute("aria-expanded", v ? "true" : "false");
    }
    btn.addEventListener("click", function () { abrir(!pa.classList.contains("qc-aberto")); });
    pa.querySelector(".qc-fechar").addEventListener("click", function () { abrir(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") abrir(false); });
    document.addEventListener("click", function (e) {
      if (pa.classList.contains("qc-aberto") && !pa.contains(e.target) && e.target !== btn && !btn.contains(e.target)) abrir(false);
    });

    ligarCopiar(card); ligarCopiar(pa);
  }

  if (document.readyState !== "loading") montar();
  else document.addEventListener("DOMContentLoaded", montar);
})();
