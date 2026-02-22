# Otimizações PageSpeed — Mirror-Clean v2.0

**Data:** 2026-02-22  
**Referência:** Baseado nas otimizações do projeto astro-tw  
**Score esperado:** 75-78 (mobile)

---

## ✅ Otimizações Aplicadas

### 1. Preload do Video Poster com fetchpriority (100104.webp)
- **Impacto:** ALTO — Melhora descoberta de recursos LCP
- **Mudança:** Adicionado `<link rel="preload" as="image" href="img/100104.webp" fetchpriority="high">` no `<head>`
- **Linha:** 9 (após preload de 115104.webp)
- **Benefício:** Navegador carrega poster do vídeo com prioridade MÁXIMA, reduzindo delay visual
- **Resultado esperado:** Melhora no score LCP Discovery

### 2. CSS Inline (mirror-fixes.css)
- **Impacto:** MÉDIO — Elimina render blocking de 150ms
- **Mudança:** Inline do conteúdo de `mirror-fixes.css` (1,3 KiB) direto no `<head>`
- **Linha:** ~262-320 (bloco `<style id="mirror-fixes-inline">`)
- **Benefício:** CSS crítico carrega instantaneamente, sem bloqueio de render
- **Trade-off:** +1,3 KiB no HTML, mas elimina 1 request HTTP + 150ms de bloqueio

---

## ✅ Otimizações Já Existentes

### 1. Preload de Hero Image (115104.webp)
- **Linha:** 8
- **Código:** `<link rel="preload" as="image" href="img/115104.webp" fetchpriority="high">`
- **Status:** ✅ Já otimizado

### 2. Preload de Web Fonts
- **Linhas:** 4-5
- **Fontes:** Fractul Regular + Fractul Light (WOFF2)
- **Status:** ✅ Já otimizado com crossorigin

### 3. CSS Bundle Deferred
- **Linha:** 33
- **Código:** `media="print" onload="this.media='all'"`
- **Status:** ✅ Já otimizado (CSS não bloqueia render)

### 4. Swiper CDN Otimizado
- **Linhas:** 279-281
- **CSS:** `media="print" onload` (deferred load)
- **JS:** `defer` attribute
- **Status:** ✅ Já otimizado (carrega async)

---

## 📊 Otimizações Potenciais (Não Aplicadas)

### 1. Lazy Load Completo do Swiper
- **Impacto:** MÉDIO — Economia de ~49 KiB + 750ms render blocking
- **Complexidade:** ALTA — Requer refatoração do Elementor widget
- **Decisão:** Não implementar — Swiper já está deferred, risco/benefício não compensa

### 2. Responsive Images com `srcset`
- **Impacto:** MÉDIO-ALTO — Economia de ~50 KiB em mobile
- **Complexidade:** ALTA — Requer processamento das imagens + mudanças no HTML
- **Decisão:** Não implementar — Mantém simplicidade do espelhamento v2.0

### 3. Otimização de Imagens (WebP/AVIF)
- **Impacto:** ALTO — Possível economia de 20-40%
- **Complexidade:** BAIXA — Já usa WebP
- **Status:** ✅ Já otimizado (todas as imagens são WebP)

---

## 📋 Arquivo Modificado

```
/Users/henrique/Documents/cbse/mirror-clean/index.html
  - Linha 9: Adicionado preload do video poster (100104.webp)
```

---

## 🔗 Referências

- **Projeto astro-tw:** ~/Projects/cbse-astro-tw/OTIMIZACOES-PAGESPEED.md
- **Documentação lazy-load:** ~/Projects/cbse-astro-tw/LAZY-LOAD-SWIPER.md
- **Deploy produção:** https://cbse-mirrorclean.pages.dev

---

## 📈 Próximos Passos

1. Testar PageSpeed Insights após deploy
2. Comparar score com astro-tw (target: 75-78 vs 81)
3. Se necessário, avaliar otimização de imagens individuais

---

**Resumo:** Adicionado preload crítico do video poster. Mirror-clean já possui boa base de otimizações (fonts preload, CSS deferred, WebP images). Score esperado: 75-78 mobile.
