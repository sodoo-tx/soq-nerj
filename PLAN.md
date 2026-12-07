# SOQ - Нэрж Гэр Ахуй: Online Shop (online menu) · Master plan

> Ultra-minimal, dark, motion-first product "menu" for a Mongolian sheet-metal workshop.
> No checkout, no payments: browse → pick options → call **7220-3136** or message. Just like a restaurant menu.

---

## 1. Concept

| Idea | How it shows up |
|---|---|
| **Menu, not a store** | Products are shown like menu dishes. The visitor builds an **order list** (like telling a waiter) and sends it by phone call, SMS or Messenger. No accounts, no payments, no backend. |
| **Our speciality: change anything** | Every Household product has a **ӨӨРЧЛӨХ БОЛОМЖТОЙ** (customizable) or **СТАНДАРТ** (sold as is) label. Customizable products list *what* can change (soap count, bolt size and position, colour, size…) as chips you can tap. Your choices go into the order note. |
| **Negotiable prices** | Each product has a fixed price, a "from" price (`25,000₮-с`), or **ҮНЭ ТОХИРОЛЦОНО** (price by agreement). |
| **Laser-cut identity** | The motion language comes from how we actually make things: a laser line traces each card's outline before it "drops out" of the sheet. Image reveals use **slats that look like the soap dish's own slots**. Sparks follow the cursor like a cutting head. |

### Categories (v1)
1. **Гэр ахуй** (Household) — main. Soap holders, wall dishes, and the like. Customizable or standard.
2. **Хүүхдийн тоглоом** (Kids toys) — *coming soon*: sheet-metal 3D puzzles, knife-shaped fidget toys (CS/Valorant style, blunt, safe). Teaser cards plus "get notified" (links to the FB page).
3. **Захиалгат** (Custom) — client orders: dog panels, horse panels, warning signs, logos (codes C01–C03). All prices by agreement. A 5-step process is shown (idea → drawing → price → laser cut → delivery).

---

## 2. Design system

| Role | Value |
|---|---|
| Ground | `#0A0A0A` |
| Surface | `#111111` / line `#1E1E1E` |
| Ink | `#ECE8E1` |
| Muted | `#7D7872` |
| Accent (copper, from the soap dish) | `#D08A5E` |
| Accent 2 (laser) | `#FF5A1F` (used only for the laser line and sparks) |

**Type (switchable for now, from the floating `Aa` button; the choice is saved):**
- `IRINA` preset: Mogul Irina for display (all caps), ISOCPEUR MON for body
- `ISOCPEUR` preset: ISOCPEUR MON everywhere (the SolidWorks drawing look)
- `QUADRAT` preset: Mogul QuadratGrotesk for display, ISOCPEUR MON for body (bonus)
→ Once you choose, delete the other presets in `css/style.css` (`[data-font=…]`) and in `config.fonts` in `js/products.js`.

**Product photo standard** (matches your soap-dish studio render): 1216×832, dark seamless studio backdrop (generated with ComfyUI Z-Image-Turbo), product cut out with ComfyUI BiRefNet, fitted into the same box, floating, with a soft contact shadow. Pipeline: `tools/comfy/*.json`, then `tools/standardize.py`.

---

## 3. Motion plan (from the motion-effects skill principles)

| Moment | Effect | Detail that makes it premium |
|---|---|---|
| Load (≈1.6 s, once per session) | **Masked type** (#09): "НЭРЖ" outline fills from bottom to top with brushed metal; a laser marker line rides the fill edge | Fill is only visible *inside* the letters; the marker shows what is happening |
| Hero | Floating product cutout with **perspective tilt** (#13) toward the cursor; outlined giant word behind it | One vanishing point; the product rotates slowly, so it feels alive while held |
| Cursor | Laser dot + **spark particles** (canvas) | Sparks have gravity and fade; they are drawn only while moving |
| Product cards | **Laser trace**: an SVG outline draws around the card, then the image opens with **slat reveal** (#12) | Slats go in sequence, staggered by a beat, never all at once |
| Category switch | Sliding indicator + staggered re-entry | Stagger by 40 ms per card |
| Buttons | **Magnetic** pull (#08 falloff idea) | Smooth falloff with distance, not on/off |
| Marquee | Slow ticker of capabilities | Keeps the hold alive |
| Accessibility | `prefers-reduced-motion` turns everything off except fades | |

---

## 4. Tech architecture (free hosting, zero build)

```
site/                 ← this folder is the whole website (upload it as is)
  index.html
  css/style.css
  js/products.js      ← YOU EDIT THIS: config + categories + products
  js/app.js           ← rendering, order list, motion
  fonts/*.woff2
  img/products/       ← standard 1216×832 images (+ -cut.webp transparent, + .jpg for FB)
  img/gallery/        ← lifestyle photos
  fb/templates.html   ← Facebook post designer (1080×1080 / 1080×1350)
tools/
  comfy/              ← ComfyUI workflows (cutout + backdrop)
  standardize.py      ← places cutouts on the backdrop in the standard format
  export_posts.ps1    ← renders FB posts to PNG with headless Edge
marketing/
  fb-captions.md      ← 30-day Facebook calendar + captions
```

- **Pure static** HTML/CSS/JS, no frameworks, no build step, works offline.
- Deep links: `index.html#p/soap-sink` opens a product directly. Use these links in FB posts.
- The order list is saved in `localStorage`. Sent via `tel:`, `sms:`, Messenger (`m.me/<page>`), or copied to the clipboard.
- Open Graph tags give a nice preview when the link is shared on Facebook.

### Hosting
- **GitHub Pages** (recommended): free, HTTPS, custom domain possible. Push `site/` to a repo, then Settings → Pages.
- Alternatives: Cloudflare Pages / Netlify (drag-and-drop the `site` folder).
- **Blogspot is not a good fit.** It can't host a custom multi-file site cleanly. Use it only as a blog that links here.

---

## 5. How to add a product (2 minutes)
1. Render the product (any background). Run the ComfyUI cutout workflow: copy `tools/comfy/cutout_template.json`, set the image name, run it, and put the PNG in `assets/src/cutouts/`.
2. Add one line to `JOBS` in `tools/standardize.py`, then run `python -I tools/standardize.py`.
3. Copy a product block in `site/js/products.js` and edit the name, price, `customizable`, `options`, and `img`.

---

## 6. Growth plan

### Phase 0: Launch (week 1–2)
- Finish real prices and descriptions; choose one font preset.
- Deploy to GitHub Pages, connect the FB page link (`config.messenger`, `config.facebook`).
- Post daily using `marketing/fb-captions.md` + `site/fb/templates.html`.
- Pin a post on the FB page: "Бүх бүтээгдэхүүн нэг дор" (all products in one place) with the site link.

### Phase 1: Traction (month 1–3)
- **Content engine**: 1 product post, 1 behind-the-scenes laser-cutting video (Reels, 7–15 s), and 1 customer-made custom order every week. Laser-cutting videos are the strongest organic content for metal shops.
- **Customization as the hook**: before/after posts ("standard → your version"), "1 саван vs 2 саван" (1 soap vs 2 soap) polls.
- **Social proof**: photo of every delivered custom order (with permission) → add a "Хийсэн ажлууд" (our work) gallery to the site.
- Track: messages/week, calls/week, which product link was clicked (add a free counter: GoatCounter / Cloudflare Web Analytics, both cookie-free).
- Get a short domain (`nerj.mn` ~ yearly fee) → points to GitHub Pages.

### Phase 2: Kids line launch (month 2–4)
- Launch with a **pre-order countdown** on the site and FB (the toys section already has teaser cards).
- Bundles: puzzle + display stand; knife fidget sets in colours. Safe edges (rounded, blunt) are a selling point for parents.
- Gift seasons in Mongolia: **Цагаан сар**, **6/1 (Children's Day)**, **Шинэ жил** (New Year). Plan collections 4–6 weeks before each.

### Phase 3: Scale (month 4–12)
- **B2B**: house-number plates for apartment developers, signage for kennels/shops/cafés, branded corporate gifts (logo-cut). Make a simple "Байгууллагад" (for businesses) page with volume pricing.
- **Custom configurator v2**: the visitor picks a template (plate, sign), types text, sees a live SVG preview → sends it. This is a natural evolution of the options chips.
- **Order form → Google Sheet** (free, via Google Apps Script) when message volume gets high.
- **Payments**: QPay / SocialPay link for deposits on custom orders (50% upfront) once demand is steady.
- **Marketplaces**: list bestsellers on Shoppy.mn / Facebook Marketplace for extra reach.
- **Brand**: consistent finish names (Зэс / Хар мат / Мөнгөлөг = copper / matte black / silver) across the site, FB and packaging; a laser-engraved logo on every product.

### KPIs to watch
| Metric | Month 1 goal | Month 6 goal |
|---|---|---|
| FB page followers | 500 | 5,000 |
| Inquiries (calls + messages) / week | 10 | 50 |
| Custom orders / month | 5 | 30 |
| Repeat / referral share | — | 25% |

---

## 7. Open items for you
- [ ] Real prices (placeholders now) and which items are negotiable
- [ ] FB page URL / Messenger username → `config` in `js/products.js`
- [ ] Choose one font preset
- [ ] **Font licensing**: Mogul / ISOCPEUR MON fonts are embedded in a public site. Check their license allows web embedding.
- [ ] Real kids-toy renders when ready (replace the teaser line art)
