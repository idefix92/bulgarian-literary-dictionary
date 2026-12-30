# Bulgarian Literary Dictionary for Kindle / Български литературен речник за Kindle

*[English](#english) | [Български](#български)*

---

## English

An expanded Bulgarian explanatory dictionary for Amazon Kindle (tested on **Kindle Scribe 2024**), built specifically for reading complex literature such as Dostoevsky in Bulgarian translation.

- **131,311** base words (lemmas)
- **1,281,220** word forms & inflections (`<idx:infl>`)
- **Bulgarian definitions** (Rechko + RBE) with **English fallback definitions** (Wiktionary)
- Compiled via GitHub Actions using KindleGen (MOBI7)

### Credits & Upstream Sources

This project builds upon and combines the following open-source repositories and datasets:
- **[yanosh-k/bulgarian_dictionary](https://github.com/yanosh-k/bulgarian_dictionary)** – Original Rechko-based dictionary, OPF converter (`jsonl_to_opf.php`), KindleGen setup, and the Russian (`ru`) language-tag workaround for proper Cyrillic lookup on Kindle.
- **[bgospodinov/bulgarian_dictionary](https://github.com/bgospodinov/bulgarian_dictionary)** – Source of the extended Rechko SQL dump (`derivative_form` inflections) and RBE (*Речник на българския език*) academic definitions.
- **[kaikki.org (Bulgarian Wiktionary)](https://kaikki.org/dictionary/Bulgarian/index.html)** – Additional lemmas, word forms, and English definitions.

### How to Use on Kindle

1. Download the latest `Bulgarian_Literary_Dictionary.mobi` from the **[Releases](../../releases)** page (or from the artifacts of the latest **Actions** run).
2. Connect your Kindle to your computer via USB.
3. Copy `Bulgarian_Literary_Dictionary.mobi` into the folder: `documents/dictionaries`
4. Safely eject your Kindle.
5. Open a Bulgarian book, tap any word, and select the dictionary from the popup.
   - **Important note:** Due to a deliberate workaround inherited from `yanosh-k/bulgarian_dictionary` (to handle Cyrillic casing/lookup reliably on Kindle), the dictionary is registered under the **Russian (`ru`)** language code.

### Building It Yourself

No local software installation is required:
1. Fork this repository.
2. Go to the **Actions** tab.
3. Select **Build Kindle MOBI (v2 with RBE + Rechko)** and click **Run workflow**.
4. Download the generated artifact `kindle-mobi-build-v2` and extract `Bulgarian_Literary_Dictionary.mobi`.

### License & Attribution

This project combines data from multiple upstream sources (`yanosh-k/bulgarian_dictionary`, `bgospodinov/bulgarian_dictionary` which includes a GPLv3 license, and Wiktionary/kaikki.org). Please refer to each upstream repository for their respective licensing terms.

---

## Български

Разширен български тълковен речник за Amazon Kindle (тестван на **Kindle Scribe 2024**), създаден специално за четене на сложна художествена литература, като например преводи на Достоевски на български език.

- **131 311** основни думи (леми)
- **1 281 220** словоформи и граматически форми (`<idx:infl>`)
- **Български определения** (Речко + РБЕ) с **английски обяснения** като допълнение (Wiktionary)
- Компилиран чрез GitHub Actions с KindleGen (MOBI7)

### Източници и благодарности

Този проект надгражда и обединява следните проекти и бази данни с отворен код:
- **[yanosh-k/bulgarian_dictionary](https://github.com/yanosh-k/bulgarian_dictionary)** – Оригиналният речник на базата на „Речко“, OPF конверторът (`jsonl_to_opf.php`), конфигурацията на KindleGen и специалната руска езикова маркировка (`ru`) за надеждно разпознаване на кирилица в Kindle.
- **[bgospodinov/bulgarian_dictionary](https://github.com/bgospodinov/bulgarian_dictionary)** – Източник на разширения SQL дъмп на „Речко“ (словоформите в `derivative_form`) и академичните дефиниции от **РБЕ** (*Речник на българския език*).
- **[kaikki.org (Български Уикиречник)](https://kaikki.org/dictionary/Bulgarian/index.html)** – Допълнителни основни думи, словоформи и дефиниции на английски език.

### Как да го използвате на Kindle

1. Изтеглете най-новата версия на `Bulgarian_Literary_Dictionary.mobi` от страницата **[Releases](../../releases)** (или от артефактите на последното изпълнение в **Actions**).
2. Свържете своя Kindle към компютъра чрез USB.
3. Копирайте `Bulgarian_Literary_Dictionary.mobi` в папката: `documents/dictionaries`
4. Изключете безопасно Kindle от компютъра.
5. Отворете българска книга, докоснете произволна дума и изберете речника от изскачащия прозорец.
   - **Важна забележка:** Поради умишлено техническо решение, наследено от `yanosh-k/bulgarian_dictionary` (за коректно разпознаване на главни/малки букви и кирилица в Kindle), речникът е регистриран под езиковия код за **руски език (`ru`)**.

### Самостоятелно компилиране

Не е необходимо да инсталирате никакъв софтуер на компютъра си:
1. Направете Fork на това хранилище (repository).
2. Отворете раздела **Actions**.
3. Изберете **Build Kindle MOBI (v2 with RBE + Rechko)** и натиснете **Run workflow**.
4. Изтеглете генерирания артефакт `kindle-mobi-build-v2` и разархивирайте `Bulgarian_Literary_Dictionary.mobi`.

### Лиценз и авторски права

Този проект комбинира данни от няколко първоначални източника (`yanosh-k/bulgarian_dictionary`, `bgospodinov/bulgarian_dictionary`, който включва лиценз GPLv3, и Wiktionary/kaikki.org). Моля, направете справка със съответните лицензионни условия на всяко от посочените хранилища.

---

### Search Terms / Ключови думи / Suchbegriffe

**Български:**
Български речник за киндъл, Български речник за Kindle, Български тълковен речник, Български тълковен речник за киндъл, Български тълковен речник за Kindle, Речник Kindle, Речник за Kindle, Речник за киндъл, Киндъл речник български, Български литературен речник, Български електронен речник, Безплатен български речник за Kindle, Най-големият български речник за Kindle, Речко Kindle, РБЕ Kindle, Речник на българския език, Българско-английски речник за Kindle, Словоформи български език, Kindle Scribe български речник, Kindle Paperwhite български речник, Електронна книга речник български

**English:**
Bulgarian dictionary, Bulgarian dictionary for Kindle, Bulgarian Kindle dictionary, Bulgarian explanatory dictionary, Bulgarian literary dictionary, Bulgarian dictionary mobi, Kindle Scribe Bulgarian dictionary, Kindle Paperwhite Bulgarian dictionary, Free Bulgarian dictionary for Kindle, Best Bulgarian dictionary for Kindle, Largest Bulgarian dictionary Kindle, Bulgarian inflections dictionary, Bulgarian morphology dictionary, Rechko Kindle, RBE Bulgarian dictionary, Wiktionary Bulgarian Kindle, Cyrillic dictionary Kindle, Kindle dictionary download mobi, e-reader Bulgarian dictionary, Bulgarian to English Kindle dictionary

**Deutsch:**
Bulgarisches Wörterbuch für Kindle, Bulgarisch Wörterbuch Kindle, Wörterbuch Bulgarisch Kindle, Kindle Scribe Wörterbuch Bulgarisch, Kindle Paperwhite Wörterbuch Bulgarisch, Bulgarisches Erklärungswörterbuch, Bulgarisches Literaturwörterbuch, Bulgarisch mobi Wörterbuch, Kostenloses bulgarisches Wörterbuch Kindle, Bestes bulgarisches Wörterbuch für Kindle, Größtes bulgarisches Wörterbuch Kindle, E-Book Wörterbuch Bulgarisch, Kyrillisches Wörterbuch Kindle, Bulgarisch Deutsch Englisch Kindle Wörterbuch, Rechko Wörterbuch Kindle, RBE Wörterbuch Kindle
