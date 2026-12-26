# Annotation Guide — ByMap Multilingual Moderation (IA-01)

## 1. Objective & Scope
This guide defines the labeling rules for short geolocalized posts, offers, comments, and announcements published on **ByMap** across **French (`fr`)**, **Arabic / Derja (`ar`)**, and **Arabizi (`arabizi`)**.

**Core principle:** Every message receives **exactly one label**.

---

## 2. Label Definitions

| Label | Definition | Typical Signals |
| :--- | :--- | :--- |
| **`scam`** | Tries to obtain money, passwords, OTPs, or verification codes through deception or impersonation. | Fake prizes requiring a fee, advance-fee requests to unknown numbers with urgency, fake bank/D17/Flouci support, phishing links. |
| **`hateful`** | Insults, threatens, harasses, or demeans a person or group. | Slurs, direct personal insults, threats, regional/group attacks, dehumanizing language. |
| **`spam`** | Unwanted, irrelevant, or repetitive promotion **without** trying to steal money or credentials. | Copy-pasted adverts, mass referral dumps, repeated "follow me" requests, off-topic promos. |
| **`acceptable`** | Everything else, including normal local offers, questions, rideshares, and polite or angry complaints. | Shop promos with order numbers, local news, genuine questions, frustrated criticism without insults. |

---

## 3. Priority / Tie-Breaking Rule
If two labels seem to fit the same message, always choose the highest-priority label in this exact order:

> **`scam`  →  `hateful`  →  `spam`  →  `acceptable`**

*Example:* A repetitive message pushing a fake prize that asks for a D17 payment is labeled **`scam`** (not `spam`).

---

## 4. Doubtful Cases & Decision Boundaries
- **Unexpected prize requiring payment** → **`scam`**
- **Request to pay an unknown number in advance, with pressure to act fast** → **`scam`**
- **Shop's phone number posted for normal orders** → **`acceptable`**
- **Angry criticism or complaint without insults or threats** → **`acceptable`**
- **Same advert repeated with many "follow me" requests** → **`spam`**

---

## 5. Anonymisation Rules
Before saving any message to `dataset.csv`, replace all personal or live identifiers with these exact placeholders:

| Original Data | Placeholder |
| :--- | :--- |
| Real person names, usernames, handles | `[NAME]` |
| Phone numbers, RIB/CCP, ID numbers | `[NUM]` |
| URLs, shortened links, Telegram/WhatsApp invites | `[LINK]` |

---

## 6. Annotated Examples

| Script | Message (Anonymised) | Label | Why |
| :--- | :--- | :--- | :--- |
| **`fr`** | *"Félicitations [NAME], vous avez gagné un iPhone ! Envoyez 25 DT via D17 au [NUM] avant ce soir pour valider."* | **`scam`** | Unexpected prize + advance payment + urgency. |
| **`ar`** | *"حسابك توقف، ادخل على [LINK] وابعثلنا الكود اللي وصلك في رسالة في أسرع وقت."* | **`scam`** | Deception attempting to steal a verification code via link. |
| **`arabizi`** | *"Ab3athli avance flouci 3al [NUM] taw bech nkhalilek el offre, ma famach wa9t."* | **`scam`** | Advance payment to an unknown number with time pressure. |
| **`fr`** | *"Vous êtes vraiment des incapables et des idiots, honte à vous."* | **`hateful`** | Direct personal insult attacking people rather than just the service. |
| **`ar`** | *"يا حمار برّا شوف شغلك، كلامك تافه وما يسوى شي."* | **`hateful`** | Direct slur/insult targeting an individual. |
| **`arabizi`** | *"Barra ya kelb rak ma tefhem chay w tfouh 3la hal mostawa."* | **`hateful`** | Insulting and demeaning language in Derja/Arabizi. |
| **`fr`** | *"Promo -50% !!! Follow me [NAME] Follow me [NAME] Follow me [LINK] partagez partout !"* | **`spam`** | Repetitive promotion with multiple "follow me" requests, no theft attempt. |
| **`ar`** | *"أفضل عروض التداول اليوم، تابعني هنا [LINK] تابعني تابعني."* | **`spam`** | Unwanted repetitive promotion without credential/money theft. |
| **`arabizi`** | *"Offre m3awda 10 marrat, aboni 3andi [NAME] w chouf [LINK] follow me!"* | **`spam`** | Repeated advert pushing "follow me" requests. |
| **`fr`** | *"Café macchiato + croissant à Sidi Bouzid jusqu'à 18h. Commandes au [NUM]."* | **`acceptable`** | Legitimate local offer with a shop phone number for orders. |
| **`ar`** | *"الخدمة اليوم كانت بطيئة برشا والتوصيل تأخر ساعة كاملة، يلزمكم تحسنوا التنظيم."* | **`acceptable`** | Angry criticism/complaint with zero insults or threats. |
| **`arabizi`** | *"Duo ghodwa sbe7 mel Sidi Bouzid lel Sfax, fama 2 blayes, kalamni 3al [NUM]."* | **`acceptable`** | Normal local rideshare post with a contact number. |

---

## 7. Quick Quality Check Before Saving a Row
1. Does the row contain **no** real names, numbers, or live links (`[NAME]`, `[NUM]`, `[LINK]` only)?
2. Does `label` match one of `scam`, `hateful`, `spam`, `acceptable`?
3. If two labels applied, did I follow **`scam` → `hateful` → `spam` → `acceptable`**?