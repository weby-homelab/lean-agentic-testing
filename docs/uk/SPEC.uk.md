# Universal Lean Agentic Testing & TDD Protocol v2.0 (Українська версія)

> **Глобальний норматив (canonical mandate):**
> *"Before creating or running tests, identify the behavioral contract, existing evidence, affected dependencies and cheapest trustworthy verification level. Apply behavior-driven Red–Green–Refactor where applicable. Run focused checks during development, expand verification according to change impact, and preserve mandatory project gates. Never silently weaken, remove or bypass regression protection. Report actual evidence and remaining uncertainty."*

Англомовний канон: [../../SPEC.md](../../SPEC.md). Виконуваний скілл: [SKILL.uk.md](SKILL.uk.md).

---

## 1. Мета та охоплення

Єдина система прийняття рішень щодо тестування для будь-яких репозиторіїв, що охоплює AI-агентів (**Antigravity**, **OpenCode**, **Codex**, **Claude Code**) і локальні/CI перевірки без створення паралельних стандартів.

Головна оптимізаційна мета: **мінімізувати вартість отримання достовірного зворотного зв'язку без погіршення здатності виявляти дефекти та регресії.** Кількість тестів, LOC і coverage окремо не є показниками успіху (`VERIFIED PRACTICE`).

## 2. Принципи, підтверджені практикою

1. Кожен тест захищає визначену поведінку. (`VERIFIED PRACTICE`)
2. Кожен запуск має обґрунтовану причину. (`VERIFIED PRACTICE`)
3. Кожне видалення тесту потребує доказу збереження захисту. (`VERIFIED PRACTICE`)
4. Найдешевший достовірний тест має пріоритет. (`VERIFIED PRACTICE`)
5. Критичність ризику важливіша за швидкість. (`VERIFIED PRACTICE`)
6. Очікуваний результат визначається незалежно від реалізації. (`VERIFIED PRACTICE`)
7. Агент не може послаблювати контракт заради Green. (`LOCAL POLICY`)
8. Автоматичний Test Impact Analysis має консервативний fallback на `T6`. (`VERIFIED PRACTICE`)
9. Повна регресія залишається страховкою вибіркового тестування. (`VERIFIED PRACTICE`)
10. Всі твердження про покращення підтверджуються відтворюваними вимірюваннями. (`VERIFIED PRACTICE`)
11. Зміни поведінки, рефакторинг та оптимізацію тестів розділяють на окремі кроки. (`VERIFIED PRACTICE`, *Tidy First?*)
12. Локальний Green не підміняє обов'язкових перевірок CI. (`LOCAL POLICY`)
13. Production behavior не змінюється виключно заради спрощення тестів. (`LOCAL POLICY`)
14. Дотримання правил безпеки, детермінованої перевірки та повноважень (`shell=False`, без `eval`). (`LOCAL POLICY`)

## 3. Універсальний алгоритм тестування

1. Визначити поведінку, яку потрібно захистити (джерело вимоги).
2. Оцінити ризик зміни (impact, likelihood, dependencies, reversibility, criticality).
3. Перевірити наявні докази та тести.
4. Вирішити, чи потрібен новий тест (розширювати існуючі замість дублікатів).
5. Обрати мінімальний достовірний рівень (`L0–L4`) і набір залежностей.
6. Запустити фокусну перевірку (`T1–T4`).
7. Розширити регресію відповідно до впливу та інваріантів (`T4–T6`).
8. Виконати обов'язковий gate проєкту (CI/pre-PR).
9. Зафіксувати відтворювані докази й невизначеності.

## 4. Рівні тестів (`L0–L4`)

| Рівень | Призначення | Властивості |
| --- | --- | --- |
| **L0 Static** | format, lint, typing, schema, architecture boundaries, static security | AST/конфіг без запуску рантайму |
| **L1 Pure Domain** | розрахунки, правила, валідація, парсинг, переходи станів | без реальної БД, мережі та ФС-I/O; детермінований час і seed; мінімум mocks |
| **L2 Component / Contract / Integration** | HTTP/CLI контракти, authn/authz, tenant isolation, БД, транзакції, IPC, cross-language parity | реальні межі системи, синтетичний ефемерний стан |
| **L3 System / E2E** | критичні сценарії, packaging, install, upgrade, rollback | короткий smoke на PR + scheduled/pre-release |
| **L4 Suite QA** | mutation testing, negative controls, flaky detection, order independence | не запускається після кожного мікрокроку |

## 5. Рівні запуску (`T0–T7`)

- `T0` — без виконання тестів (читання, планування; для Docs — `L0` checks).
- `T1` — точний тест (новий або точково змінений тест).
- `T2` — пов'язана група тестів (фікс однієї функції, граничні значення).
- `T3` — змінений модуль (рефакторинг модуля).
- `T4` — залежні модулі (спільний helper або API).
- `T5` — релевантна інтеграція (permissions, authz, контракти, persistence).
- `T6` — повна регресія проєкту (lockfile, schema, global fixture, невідомий impact, **0 відібраних тестів для коду**).
- `T7` — system & release gate (release candidate, packaging, upgrade/rollback).

## 6. Ризик-орієнтований відбір

На кожну операцію за замовчуванням достатньо одного типового happy path; решта перевірок обґрунтовується незалежними ризиками (механічна квота тестів на endpoint — `REJECTED`). Для критичних відмов обов'язково перевіряється відсутність заборонених побічних ефектів.

## 7. Agentic TDD

11-кроковий цикл: `Understand → Define contract → Risk assessment → Existing evidence → Select test level → RED → GREEN → REFACTOR → Impact verification → Final gate → Evidence`.

- Import error, missing dependency, resource error або coverage threshold **не є** поведінковим Red.
- Для механічного рефакторингу: baseline Green → characterization tests → рефакторинг → еквівалентність.
- Для документації: `T0` / `L0` validation без штучних unit tests.

## 8. Незалежні контракти тестів

Кожен контракт фіксує: `initial state`, `input`, `action`, `expected result`, `expected side effects`, `forbidden side effects`, `failure behavior`. Шаблон: [../../templates/test-contract.md](../../templates/test-contract.md).

## 9. Tests as Data

За підходом Matteo Vaccari (*Tests as Data*, 11 листопада 2026, `martinfowler.com`) і Thoughtworks Technology Radar Vol. 35 (листопад 2026, кільце **Assess** для *Tests as Data over Tests as Code*, `VERIFIED PRACTICE`): коли AI-агент пише і код, і процедурні тести, людський контракт доцільно виносити в декларативні дані (YAML/JSON/CSV/golden vectors), відокремлені від раннера.

## 10. Цілісність оракула тестів

Заборонені практики (`LOCAL POLICY`): очікуваний результат через production-функцію, підгонка `expected` під `actual`, мовчазне видалення failing-тестів або послаблення асертів, необґрунтований `skip`/`xfail`, автоматичне прийняття snapshot/golden змін, зниження coverage floor, мокання самого рішення під тестом, перевірка виключно mock-викликів, приховування flaky через retries, заміна фактичних команд текстовими заявами.

## 11. Інженерія фікстур

Боротьба з DB World-Building: мінімальні валідні об'єкти, явні залежності, детерміновані фабрики (SHA-256 замість `hash()`), ізольований mutable state, контрольований час, заборона випадкової мережі та `sleep()`, ізоляція зовнішніх кешів (`HF_HUB_CACHE`). Rollback-транзакції не застосовуються там, де тестується реальна семантика `COMMIT`, deferred constraints, WAL або міжпроцесна видимість.

## 12. Functional Core, Imperative Shell

За Gary Bernhardt (*Boundaries*, 2012, `VERIFIED PRACTICE`): чисту доменну логіку відокремлюють від I/O-оболонки, переносячи основну масу перевірок у швидкий безмоковий `L1`.

## 13. Контрактне тестування

За Ian Robinson / Martin Fowler (*Consumer-Driven Contracts*, 2006, `VERIFIED PRACTICE`): контракти на міжсервісних і міжмовних межах (напр., JSON Schema Draft 2020-12 між Rust `serde`/`schemars` і Python `Pydantic v2`).

## 14. Property-Based Testing

Використання `Hypothesis` (Python) і `proptest` (Rust) для інваріантів, серіалізації, канонічного JSON, парсингу та часових меж (`VERIFIED PRACTICE`).

## 15. Мутаційне тестування

Включено до **Thoughtworks Technology Radar Vol. 35** (листопад 2026, кільце **Trial**, `VERIFIED PRACTICE`) проти «вічно зелених» AI-тестів. Обов'язково запускати в **ізольованій тимчасовій копії**, класифікувати кожен мутант (`killed`, `survived`, `equivalent`, `invalid`, `timeout`, `uncovered`, `inconclusive`) та не видавати малу вибірку за повну гарантію.

## 16. Управління нестабільними (Flaky) тестами

За Google Testing Blog (`Flaky Tests at Google`, `Hermetic Servers` — `VERIFIED PRACTICE`): root causes — race conditions, async waits, shared mutable state, non-hermetic network/cache, великі тести. Заборонено маскувати нестабільність сліпими retries.

## 17. Test Impact Analysis

Джерела: global invalidation triggers → явні мапінги профілю → статичний граф (AST/colocated/Go package) → межа пакета/crate (`Cargo.toml` `[package].name`) → збіг імен (допоміжно). Порожній selection для змін коду → завжди `T6`.

## 18. Оптимізація критичного шляху CI

Розділяти 4 метрики: (1) PR wall-clock, (2) runner minutes, (3) час виконання тестів, (4) підготовка середовища. Не дублювати version-independent лінтери, doc-drift і strict docs build у кожній гілці матриці.

## 19. Безпечна міграція тестів

8 рішень: `KEEP`, `EXTEND`, `MOVE_TO_UNIT`, `SIMPLIFY_FIXTURE`, `KEEP_INTEGRATION`, `MERGE_PROVEN_DUPLICATES`, `MOVE_TO_SCHEDULED`, `REMOVE_PROVEN_REDUNDANCY`.
8 кроків: зберегти старий → створити новий → запустити обидва → негативний контроль в ізольованій копії → перевірити ізоляцію → порівняти час → підтвердити інваріант → лише потім прибрати доведений дублікат.

## 20. Бюджети продуктивності

Стартові **`LOCAL POLICY` / `HEURISTIC`** орієнтири: `static_checks <= 10s`, `focused_feedback <= 5s`, `domain_unit_suite <= 60s`, `pr_wall_clock <= 10 хв`. Режим за замовчуванням — **`informational`**.

## 21. Оцінка поведінки AI-агентів

Перевіряється на сценаріях `A01–A20` із чітким розділенням **`SIMULATED`** (детерміновані тести скриптів) та **`MEASURED`** (живі ізольовані сесії LLM-агентів Before vs After).

## 22. Підключення проєкту (Onboarding)

`detect_test_stack.py` → `<repo>/.agents/testing-profile.yaml` (або `.json`) → `validate_test_policy.py` → `select_tests.py --dry-run` → baseline (`profile_tests.py`) → коротке посилання у `<repo>/.agents/AGENTS.md`.

## 23. Винятки та ескалація

Локальний профіль проєкту та обов'язкові CI gates мають пріоритет над евристиками. При відсутності середовища — `BLOCKED` / `UNVERIFIED`.

## 24. Definition of Done

1. Визначено контракт та рівень (`L0–L4`, `T0–T7`).
2. Дотримано Red–Green–Refactor (або characterization для рефакторингу).
3. Пройдено релевантні та обов'язкові gates без послаблення порогів.
4. Немає прихованих видалень тестів або симптом-маскування.
5. Є відтворювані receipts (команда, CWD, exit code, duration, counts, coverage) і явно вказані обмеження.

## 25. Авторитетні першоджерела (перевірено у грудні 2026)

| Джерело | Автор / Орг. | Дата | Класифікація | URL |
| --- | --- | --- | --- | --- |
| *Software Engineering at Google* | Titus Winters, Tom Manshreck, Hyrum Wright (Google) | 2020 (live) | `VERIFIED PRACTICE` | https://abseil.io/resources/swe-book |
| *Test Pyramid* | Martin Fowler (модель Mike Cohn) | 2012-05-01 | `VERIFIED PRACTICE` | https://martinfowler.com/bliki/TestPyramid.html |
| *The Practical Test Pyramid* | **Ham Vocke** (`martinfowler.com`) | 2018-02-26 | `VERIFIED PRACTICE` | https://martinfowler.com/articles/practical-test-pyramid.html |
| *Tests as Data* | **Matteo Vaccari** (Thoughtworks Italia / `martinfowler.com`) | 2026-11-11 | `VERIFIED PRACTICE` | https://martinfowler.com/articles/tests-as-data.html |
| *Test-Driven Development: By Example* & *Tidy First?* | Kent Beck | 2002 / 2023 | `VERIFIED PRACTICE` | https://www.oreilly.com/library/view/tidy-first/9781098151232/ |
| *Boundaries* (*Functional Core, Imperative Shell*) | Gary Bernhardt | 2012 | `VERIFIED PRACTICE` | https://www.destroyallsoftware.com/talks/boundaries |
| *Technology Radar* Vol. 35 (Mutation Testing: **Trial**; Tests as Data: **Assess**) | Thoughtworks | 2026-11 | `VERIFIED PRACTICE` | https://www.thoughtworks.com/radar |
| *State of AI-Assisted Software Development* | DORA (`dora.dev`) | 2025–2026 | `VERIFIED PRACTICE` | https://dora.dev/ |
| *Predictive Test Selection* | Meta Engineering | 2018 | `EXPERIMENTAL` | https://engineering.fb.com/2018/11/21/developer-tools/predictive-test-selection/ |
| *Consumer-Driven Contracts* | Ian Robinson (`martinfowler.com`) | 2006 | `VERIFIED PRACTICE` | https://martinfowler.com/articles/consumerDrivenContracts.html |
| *Hypothesis* | David MacIver, Zac Hatfield-Dodds | Active 2026 | `VERIFIED PRACTICE` | https://hypothesis.works/ |
| *Flaky Tests at Google* / *Hermetic Servers* | John Micco, Jeff Listfield, Chaitali Narla, Diego Salas (Google) | 2014–2017 | `VERIFIED PRACTICE` | https://testing.googleblog.com/ |
| *LLM Test Oracle Problem & Mutation-Guided Testing* | ArXiv | 2025–2026 | `VERIFIED PRACTICE` | https://arxiv.org/ |

## 26. Виміряні кейси

- [Пілот P.O.W.E.R. Framework v3.8.3 (2026-12-29)](case-study-power-framework.uk.md) — інтегровано в апстрім [`weby-homelab/power-framework#576`](https://github.com/weby-homelab/power-framework/pull/576).
