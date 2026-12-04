# Virtual Car: продолжение разработки в новом чате

## B3A329 — deterministic dynamic warm-up (candidate)

- Base `a57c52c4ed251ea4e78927e732e5a8c147b291ef` exact CI #284 PASS. Owner B3A325/B3A326 voltage GUI 5/5 and protocol accepted; B3A327/B3A328 extended ECM GUI 4/4 and protocol accepted. See PR #453 comments 7152309991, 7152341374, 7152708461. Loaded DLL hash, physical J2534, T111/T122 remain unproven.
- New default-off [B3A329_DynamicEcmLab] Enabled=1 requires baseline/extended ECM, existing D2/current-data, GGD CEM and both supply sync gates (which require B3A319). Select timeline at device Open, independent of static scenario; exact keyframes 0,2,4,60,180 s. Linear integer interpolation of existing synthetic snapshots; speed/pedal zero; A45F unchanged. Last state latched. Per-request and READ_VBATT refresh under existing lock; independent requests may straddle a change. No new ECU routes/writes. No thread/timer or control interface.
- Local GCC -Werror ASan/UBSan PASS on exact timeline and harness (FNV1a dd3a62a2/ef8f4445), matching model with comments omitted (f9f1f5e6). Five endpoints, 180001 millisecond samples and existing encoders, disabled/static, wrap within 180 s, terminal latch, restart. Clock assumes no more than one full GetTickCount wrap between Open and first completion observation. No Windows/native or original VIDA dynamic run yet.
- B3A330: native isolated x86 matrix added. Independent GetTickCount bracket oracle per request; checks 12 values per phase, 750/2000/5000/60000/180000/181000ms and reopen at 750ms; includes terminal latch, HS/LS READ_VBATT, ECM RPM both encodings, voltage, coolant, MAF/load, REM/CCM/CEM voltage, unchanged A45F, wrong bus, NRC31. Seven missing-prerequisite static controls; current-data negative also omits GGD due to fixture design. Existing static matrix unchanged. Re-ran local timeline harness with GCC Werror ASan/UBSan PASS; native C# and PowerShell not executable locally. Next: exact development CI, then separate owner-local provider if green. Preserve installed B3A325 and original owner logs.

## B3A324 R2 — fix actual D2 response length header

- Exact development `cac78811d82d8ba82ef748c0616bed0eb4a5f7ac` [CI #283](https://github.com/vorlocsev/virtualcar/actions/runs/45506708435) FAILED native supply scenario 0, D2 RX payload. Previous native ECM/READ_VBATT/REM D0D4 controls passed. No deployment of failed build.
- Root cause: real lab_current_frames uses C8+header+payload_length: CD for one byte, CE for two bytes. B3A324 incorrectly checked CD on two-byte replies; native expected header also incorrect. Owner B3A322 DLL log independently shows CE 46 E6 1A 02 80 00 00 and CE 29 E6 00 80 03 20 00.
- Fix only B3A324 header check and two native expected response headers; existing request routes and frame generator untouched. Native error now includes expected/actual full frame and index.
- Local GCC Werror ASan/UBSan PASS exact corrected helper and expanded harness; real frame generator with four exact route entries (two target, REM D0D4 and CEM 1A02 controls) PASS. New CI portable integration extracts full production route table + generator and checks all 98 routes with five states, disabled mode and wrong baud; full-table test not yet executed locally. Exact local hashes 9b44bf21/f3ab7b99/e6fa80a4. No raw owner data committed.
- Next: verify exact development CI then B3A325 owner-local provider; no VIDA 5/5 claim until actual acceptance.

## B3A324 — remaining observed voltage routes (candidate)

- Trusted development `d5a0747e3250f8496ba0ebeaaccdb9d985edc7f9`, exact [VMware #282](https://github.com/vorlocsev/virtualcar/actions/runs/45468263653) PASS. Owner B3A321 screenshot and B3A322 combined trace: ECM 120D and REM D0D4 14 V; REM 1A02 8000, CCM 0080 0320 and global indicator 12.5 V. Background CEM DD02 32, A45F 07; no READ_VBATT marker in captured interval. DD02 plausible global source, not causally established.
- Owner-private B3A323 R2 catalog: 13785 candidates, 1819 REID. Direct 16-bit REM "Battery voltage, REM" x*25/65535 and CCM "Supply voltage" x/64; 8-bit CEM supply x*0.25/x/4. Match prior displayed baseline; exact selected variants not bound. A45F unchanged.
- New independent default-off [B3A324_SupplyVoltageSyncLab] Enabled=1 requires B3A319 and B3A309; existing D2/current-data and GGD CEM route gates unchanged. Only existing REM 1A02, CCM 0080 and CEM DD02 payload adjusted. 14 V -> 8F5C,0380,38. Exact production helper and expanded harness GCC -Werror ASan/UBSan rechecked PASS (FNV1a 90b3b3d0/c4e79744): 15 scenario values, disabled controls, 60003 rounding checks, 4080 request mutations, invalid headers and shapes.
- Nine new isolated x86 matrix invocations: five states, invalid fallback, three prerequisite negatives; verify two D2 responses, CEM DD02/A45F with both TX flags, wrong baud and unknown DID silence. CI pending. No original VIDA or physical testing of this candidate. No private raw data committed.
- Next: exact post-merge CI and separate owner-local provider (no Virtual in name), repeat five-value acceptance, retain B3A321. Verify F443/D994 and nonzero DA48 separately.

## B3A320 — REM voltage sync (candidate)

- Trusted development `1601703e5176a7a6934d442993e3216415b54eac`: exact [VMware #281](https://github.com/vorlocsev/virtualcar/actions/runs/45416351896) 38/38 PASS, 1199 Python PASS / 4 skipped; 16 native runs checked READ_VBATT HS and LS, custom voltage preserved when disabled or baseline off.
- Owner private D0D4 export: 415 unique variants. PPE voltage formulas vary; 76 use x*0.125, 259 x*0.125+5, other factors also occur. 32 simple eight-bit offset-zero AS/PPE x*0.125 definitions. Exact selected REM CarCom variant not bound. Previous owner GUI/log: REM 46 A6 D0 D4 01 -> E6 D0 D4 64, 12.5 V, consistent with no-offset formula. No claim for all ECU variants.
- New independent default-off `[B3A320_RemVoltageSyncLab]` Enabled=1 requires B3A319 and B3A309 and existing B3A267 current-data gate. Override only byte 5 of an already-generated exact single REM response. No new routes. Nearest 125 mV: 12.5/10.5/14.2/14/14 V -> 64/54/72/70/70; 14.2 represented as 14.25. Local exact helper/harness GCC Werror ASan/UBSan PASS, 20,001 input voltages and 2,040 single-byte request mutations, five scenario/disabled pairs, invalid shape guards. Native tests pending.
- Next: exact CI and new owner-local provider; capture ECM and REM values, READ_VBATT, actual GUI indicator, F443/D994 and nonzero DA48; verify selected REM variant when available. No physical CAN, raw catalog or logs committed, no CEM/TCM change.

## B3A319 — синхронизация ECM и J2534 READ_VBATT (candidate)

- Base development `a542fc91585bd62e7dad99724de93d2da2410385`: B3A318 adds F443/D994; exact [VMware #280](https://github.com/vorlocsev/virtualcar/actions/runs/45415265459) must finish successfully before merging this candidate. No original-client acceptance of those two DIDs yet.
- Owner B3A317 screenshot showed ECM 14.00 V vs Vehicle Communication 12.5 V. Source confirms READ_VBATT uses independent Vehicle.BatteryMv; REM D0D4 still has a fixed 0x64 synthetic payload. No actual IOCTL trace for this screenshot.
- New explicit default-off `[B3A319_BatterySyncLab]` Enabled=1, only with B3A309 baseline reads enabled. Resolve configured voltage at PassThruOpen from selected ECM snapshot (0..4 or fallback 0); otherwise keep Vehicle.BatteryMv. No change to IOCTL argument semantics, D2 routes, CEM/REM/TCM or programming.
- Local extracted production model and harness GCC -Werror ASan/UBSan PASS (FNV1a 36a7b1c7/cbe56b33): five snapshots x four switch combinations, existing voltage payloads, invalid flags and reset. Native test now checks READ_VBATT on both HS and LS channels using non-default 12345 mV control, six sync cases (including invalid), baseline-off negative control. Windows CI pending.
- Next: exact-head CI then separate VIDA provider, capture READ_VBATT and compare ECM/Vehicle Communication; independently verify REM D0D4 scaling from original CarCom before any D2 change. Preserve B3A317 and original owner data.

## B3A318 — два наблюдавшихся запроса ECM (candidate)

- Trusted development `2e460a9aad54a2b9a3497add9971689ed8e5bae2`: exact [VMware #279](https://github.com/vorlocsev/virtualcar/actions/runs/45410000759), 38/38 PASS, Python 1198 PASS/4 skipped, 342 native DID exchanges, D2 98/98.
- B3A317 owner GUI 9/9 scenario 4 values PASS; ECM 14 V vs Vehicle Communication 12.5 V. Fresh owner log ~20 s: 843/843 matched ECM frames, provider J2534 Diagnostic Lab B3A317, channel 2; F44A positive 281, F443 and D994 each 281 NRC31, no timeout markers. No nonzero DA48/F40C or battery IOCTL captured in this window.
- Catalog confirms F443 16-bit unsigned scaling x*100/255 and D994 32-bit float g/s. Add to existing B3A314 opt-in; synthetic equal calculated/absolute load is a simplifying assumption, D994 big-endian binary32 a candidate, not OEM wire evidence. Local exact model/harness GCC ASan/UBSan PASS previous 95 + 10 new state/DID vectors; exhaustive binary32 centi-g/s conversion 65536/65536 matches reference. Native 9-process matrix adds 36 DID exchanges; CI pending.
- Next: verify exact-head CI; original VIDA accept F443/D994 and capture nonzero DA48/F40C. Separately investigate READ_VBATT (uses Vehicle.BatteryMv), REM/CEM voltage and global indicator. No cross-ECU sync yet; no private raw data committed.

## B3A316 — фиксированные лабораторные сценарии ECM (candidate)

- Trusted development `5189093b37d13514d4a40f7597baaf5d2433ca6a`: exact [VMware #278](https://github.com/vorlocsev/virtualcar/actions/runs/45408147891), 38/38 PASS; Python 1197 PASS / 4 skipped; 19 DID in four native opt-in combinations, D2 98/98. Shared model test passed.
- New opt-in `[B3A316_EcmScenarioLab]`, Enabled=1, State=0..4: stopped, cranking, cold idle, warming idle, warm idle; selected only on PassThruOpen, reset to state 0 for missing/invalid/disabled selection. Existing two DID group switches remain independent. All snapshots synthetic stationary vehicle, no automatic timeline or cross-ECU synchronization.
- Local exact model/harness GCC -Werror ASan/UBSan PASS 95 state/DID vectors plus disabled/invalid reset and previous boundary tests. Native test matrix extended by five isolated x86 processes, full CI pending. Nonzero DA48 original VIDA acceptance still pending.
- Next: inspect exact post-merge CI, install separate owner-local provider (no Virtual in visible name) for VIDA 19-DID and nonzero scenario acceptance. Keep B3A311 intact; no private catalog/logs, programming or release publication.

## B3A315 — общая неизменяемая модель ECM (candidate)

- Trusted baseline: development `ae6e123846152b57b18df3fdfa1c7b5290c18237`, exact [VMware #277](https://github.com/vorlocsev/virtualcar/actions/runs/45405450416), 38/38 PASS; Python 1196 passed / 4 skipped; all four native ECM switch combinations (152 DID exchanges), D2 98/98.
- Owner VIDA B3A311: 1265/1265 positive matched requests for five DID (120D/D998/D99B/DA48/F40D), 253 each, no timeouts; F40C/F40F not selected. 12 extended candidates native PASS but original VIDA not yet tested.
- B3A315 shares one immutable physical-unit snapshot across independent B3A309 and B3A314 opt-ins; stopped bytes unchanged, no new routes. Local exact model+harness GCC ASan/UBSan PASS; full wrappers/native CI pending at PR creation. Nonzero DA48 IEEE binary32 big-endian is a candidate, not original-client evidence. No dynamic input or ECU programming.
- Next: verify exact post-merge CI then separate provider (no Virtual in name) for original VIDA 19-DID acceptance; before dynamic input, verify nonzero scaling with controlled synthetic data. No private logs/catalog committed.

## B3A312 — приёмка ECM Live Data и следующий owner-VM gate (2026-11-24)

- Проверенный development: `48759ceada3eb0b0be4c00d14d531b3c7e6f3afa`, PR #444, exact-head VMware CI [#275](https://github.com/vorlocsev/virtualcar/actions/runs/45394372250): SUCCESS 38/38 шагов; Python 1194 PASS / 4 skipped; нативный x86 ECM 14/14 enabled и 14/14 default-off, неизвестный DID, wrong bus/ID и F187 PASS; D2 98/98. Новый тест ECM использует нестрогие фильтры. Артефакт #14920532216, срок 2026-11-27 12:35 UTC.
- B3A311: пользователь сообщил установку проверенной DLL, сохранение B3A303, успешную смену имени на J2534 Diagnostic Lab B3A311 и восстановление J2534DiagnosticConnection. До исправления наблюдался VirtualDiagnosticConnection с прежним именем, причинная связь с именем не доказана. Запрет Virtual в именах VIDA-провайдеров закреплён в AGENTS.md; старые регистрации не менялись.
- Owner screenshot: оригинальная VIDA 2014D/2015A, XC90 V8 MY2009, ECM Parameters: 12.50 V, 20 C coolant, 20 C intake, 0 rpm, 0 km/h. **5/5 GUI values PASS**, не OEM payload capture. Ранее B3A303 дал ReadVin, профиль, сеть, CEM/ECM identification, DTC и CEM Live Data; не переносить автоматически эти отдельные результаты на B3A311.
- Следующий gate: свежий приватный append-window лога оригинальной VIDA и J2534 при B3A311; проверить 7 DID 120D/D998/D99B/DA48/F40C/F40D/F40F, точные ответы, корреляцию TX/RX, повторяемость, правильный канал и PID. Два альтернативных представления оборотов и температуры могут потребовать отдельного выбора в GUI. Оригинальный лог и конфигурация остаются у владельца; в GitHub только ограниченная сводка.
- NOT VERIFIED: 7/7 DID непосредственно в оригинальном сеансе, точный DLL/module binding в новом сеансе, сравнительная регрессия всех GUI gates B3A311, T111/T122, SectorV, физический J2534. Не программировать ECU; не публиковать релиз без подтверждения.

## B3A338 — привязка снимка J2534-модуля к выбранному PID (2026-11-20)

- Прошлый доверенный `development` после B3A337: `7b727973f85a487f8da434bc744fbd205179f9a0`, PR #414, exact-head VMware #44667734195: **SUCCESS 36/36**, Python 1059 PASS / 4 skipped.
- В `audit_vmware_sectorv_process.ps1` подготовлен необязательный операторский параметр `-VidaProcessId` вместе с `-VidaProcessName`, `-ReferenceDll` и `-OperatorSession`: выбирает именно указанный PID из процесса по имени; проверяет доступность `StartTime` до и после снимка модулей. Это только локальное наблюдение, без вывода PID, StartTime, пути или SHA.
- В `-SelfTest` добавлены 8 синтетических проверок отсутствия/неоднозначности PID, завершения, непрочитанного времени старта, правильного выбора и сбоя при смене времени старта. Нет оригинальной VIDA в CI.
- Следующая задача #326: получить **подлинное owner-VM наблюдение** исходного VIDA-процесса, точного пути `diagnostic.config.xml`, окна времени и J2534-модуля и сопоставить с приватным B3A336 Procmon. Затем отдельно подтвердить GetScript(ReadVin), J2534 TX/RX и принятие VIN/ECU интерфейсом.
- Данные оригинального VIDA-сеанса здесь отсутствуют; `ReadVin`, VIN acceptance, ECU ID и активный DiagnosticConnection остаются **NOT VERIFIED**. Без отдельной проверки не менять оригинальную VIDA, main, релизы, CEM фикстуры или реестр.

## Контрольная точка B3A335 / подготовка B3A336 (2026-11-20)

- Trusted `development` после B3A335: `e1d91d0a7e53ca0c2402b55bc127b57b0c047499`, PR #412, автоматический VMware #44665634996: **SUCCESS 36/36**; Python 1051 PASS, 4 skipped, новые 8/8.
- B3A332 (кандидат XML), B3A333 (модуль зарегистрированной J2534 DLL в процессе по имени), B3A334 (Procmon CSV) дают только независимые обезличенные отчёты; B3A335 **не доказывает**, что это один исходный сеанс.
- B3A336: разработка `audit_vida_procmon_exact_source.py` и 8 синтетических групп: владелец явно указывает существующий CSV, локальный `diagnostic.config.xml`, имя процесса и PID; внутри частного CSV сверяется нормализованный точный путь + PID без публикации значений. Автотест exact-development-SHA обязателен после интеграции.
- Даже совпадение строки CSV по PID/пути НЕ доказывает подлинный процесс VIDA, тот же файл и его байты во время захвата, активный `DiagnosticConnection`, реальный `GetScript(ReadVin)` или принятый VIN/ECU.
- **Следующий владелецкий gate:** независимый захват того же оригинального процесса, времени, файла и версии J2534 в изолированной гостевой Windows; затем оригинальные ReadVin TX/RX и GUI приёмка. Не запускать VIDA на доверенном CI, не публиковать приватные записи; #326 / #4 остаются OPEN. `main`/релизы/DLL не изменять.

## B3A59: статический preflight ResponseId перед VIDA ReadVin (2026-11-13)

- [PR #343](https://github.com/vorlocsev/virtualcar/pull/343) дополняет
  `audit_vida_b3a53_b9fb_loader.py`: после штатной структурной проверки
  B9FB он классифицирует `ResponseId` по документированному
  `spnda/volvo_vida_db` фильтру VIDA 2014D (нечётный 29-битный
  ID, маска/шаблон 1), а также различает явный hex, native default
  и ошибочный INI, приводящий к native default.
- Значения CAN ID, VIN, кадры, путь и PID не печатаются.
  `actual_j2534_d2_filter_and_29bit_flags_verified=false` всегда.
  Предварительная пригодность `ResponseId` НЕ равна реальной
  установке фильтра, полученному RX, принятому VIN или OEM ECU.
- Новый тестовый файл имеет 8 синтетических групп; **8/8 PASS только
  в изолированном parity-mirror окружении**, `compileall` PASS.
  Локальный `git hash-object` теста совпадает с GitHub blob
  `209b11971a0592a9ecc7472d06d07a49d3777cdb`.
  Полный suite и exact-HEAD VMware CI этим не подтверждены.
- Следующий owner-only gate: использовать opt-in генератор синтетического
  13-frame B9FB, проверить конфигурацию и факт native загрузки,
  затем J2534 RX и оригинальный VIDA ReadVin. Нужны отдельные доказательства
  для каждого gate; main и релизы не трогать.


## B3A58: решение владельца использовать синтетический B9FB как виртуальный эталон (2026-11-13)

- Владелец подтвердил отсутствие физического CEM; поиски OEM происхождения
  B9FB не блокируют лабораторный прогресс. Отдельные утверждения об
  оригинальном захвате ECU не делаются.
- Эталон виртуального CEM: ранее существовавший 13-кадровый синтетический
  B9FB D2 target 0x50 (случай B3A6/B3A7, форма совпадает с публичным
  донорским шаблоном кроме VIN). Готовый приватный VIN и сами кадры в
  GitHub не публикуются.
- Новый opt-in генератор `emulator/tools/build_synthetic_cem_b9fb_profile.py`
  берёт публичную синтетическую фикстуру + приватный vehicle-identity.json
  и меняет 17 байт VIN-поля, сохраняя остальные B9FB байты и strict
  routing. Создаёт только новый локальный INI с меткой
  `synthetic_canonical_b9fb_v1_from_public_2005_donor`; без автоустановки,
  замены активного INI или действий с VIDA. Условие: MY2009 и 13 валидных
  кадров. Восемь offline-регрессионных тестов.
- Следующий этап: добровольная установка приватного эталона в изолированном
  VMware вместо старого активного FrameCount=0, затем точная проверка
  native загрузки 13 кадров и GUI ReadVin. Отсутствие OEM происхождения
  не блокер; оригинальная VIDA ReadVin и ECU ID по-прежнему NOT_VERIFIED.
- Для интеграции PR нужен review и exact-head trusted development VMware CI;
  main и релизы не трогать.


## B3A54b: сверка приватного vehicle-identity.json с B9FB lab кандидатом (2026-11-13)

- Ранее B3A12 владелец подтвердил `Vehicle.VIN` и `Vehicle.ModelYear`
  в закрытом `vehicle-identity.json` и согласование LAB INI.
  Подтверждённый путь JSON в Windows:
  `%USERPROFILE%\\Downloads\\VirtualCar-VIN-MY2009-Apply\\vehicle-identity.json`.
  Ни значение VIN, ни исходный JSON не передаются в GitHub.
- B3A54 ввёл локальную сравнивающую проверку существующего приватного
  13-кадрового D2 B9FB; теперь optional `--identity-json`
  дополнительно сверяет VIN из JSON с `[Vehicle] VIN` кандидата и
  семнадцатибайтным полем одного опубликованного 88-байтного примера.
  Неизвестные поля JSON не экспортируются. Дубликаты отклоняются,
  несовпадение не переписывается; даже `equal` не является VIN PASS VIDA.
- Историческая VIDA B3A47 имеет 0 загруженных B9FB RX в обоих CEM
  маршрутах; **текущий** активный INI также содержит два нулевых
  счётчика. Не подставлять приватный VIN в донорский шаблон и не
  заменять рабочую DLL/INI автоматически.
- Новые тесты покрывают согласованный JSON, несовпадение и
  неверную структуру / privacy. Требуется exact-head VMware CI
  после PR. Следующий owner-only шаг: указать настоящий частный
  B9FB INI (его абсолютный путь не подтверждён) и существующий
  JSON в читающей проверке B3A54; приватных байтов не присылать.
- Оригинальный VIDA ReadVin, OEM CEM источник, CAN/baud
  аутентификация и ECU идентификация всё ещё NOT_VERIFIED,
  #326/#4 OPEN, main и релизы не трогать.


## B3A54: использовать существующий приватный VIN / закрытый 13-frame B9FB без подделки ECU (2026-11-13)

- Ранее B3A12 владелец подтвердил: личный VIN в приватной
  `virtualcar.ini` совпадал с закрытым профилем; ранее был
  приватный B9FB lab-кандидат на 13 кадров. **Не** равнять
  его с публичным синтетическим донором. Не показывать VIN.
- Новые B3A50/B3A52/B3A53 владельца: 6 B9FB запросов; 0 RX;
  оба базовых D2_40/D2_50 в старой DLL загружали 0 кадров;
  в текущем INI оба B9FBFrameCount=0. Фактическая успешная
  оригинальная VIDA идентификация осталась NOT_VERIFIED.
- Новый `audit_vida_b3a54_private_b9fb_vin.py` работает только
  с явно выбранным владельцем локальным приватным INI (и
  необязательным текущим активным INI): проверяет существующее
  D2 framing через `audit_p2_b9fb_shape`, наблюдаемый
  88-байтный пример, совпадение приватного VIN с 17-байтным
  полем, буквальное равенство шестизначных суффиксов и факт
  отсутствия приватного кандидата в активном файле. Ничего
  не генерирует, не записывает и не публикует.
- 8 тестовых синтетических групп; после PR review требуется
  exact-head trusted VMware CI. Owner-only проверка
  **приватного профиля** ещё не выполнена; вывод заранее
  не придумывать. Все категории являются только локальным
  структурным аудитом, а не OEM attestation или ReadVin PASS.
- Не менять native J2534 DLL, оригинальную VIDA, приватный
  VIN, реальный активный INI и StrictRouting; #326/#4 OPEN,
  main/release не трогать.


## B3A53: Native B9FB loader gate: absent vs invalid frames (2026-11-13)

- Owner B3A52 detected 14/14 historical `Active INI` native fixture records
  from one text logger PID; both `CEM_40` / `CEM_50` B9FB base
  frame counts `zero_frames_loaded`. Same frozen B3A47 runtime
  showed six D2 B9FB requests, zero delivered RX and original VIDA
  `No response from vehicle`. This does **not** identify whether
  there were no configured frames or the loader rejected them.
- Source inspection of `emulator/src/virtualcar.c` `load_config`,
  `parse_num`, `parse_hex`, `parse_frame8` and
  `validate_d2_fixture` shows possible causes of `frame_count=0`:
  no/zero/invalid/out-of-range FrameCount, invalid response ID,
  missing or malformed 8-byte frame, invalid D2 sequence.
- Pure read-only `emulator/tools/audit_vida_b3a53_b9fb_loader.py`
  audits an explicit **current** local `virtualcar.ini` and returns
  only categories and bounded counts for `D2_40/D2_50`. Eight
  synthetic regression tests; accepted *framing* remains not-OEM-verified.
- Portable owner-only `Invoke-VirtualCar-B3A53-CurrentINI.py`
  requires unchanged B3A52 script in Downloads (exact SHA pinned),
  verifies prior B3A47 log SHA and historical same-prefix Active INI,
  and then reads only the **current file at the previous source path**;
  it never prints the path, VIN, PID, CAN or original fixtures.
  Synthetic end-to-end private manifest/baseline/INI smoke PASS.
- Next: review PR, exact-head trusted VMware CI; owner may run portable
  and share **categorical** output to discriminate current INI issues.
  Current file is not attested as identical to old loaded file.
  No new VIDA run or ECU connection; no reply synthesis, no main/release.
  #326/#4 OPEN; positive original VIDA VIN not verified.


## B3A52: историческая загрузка D2 B9FB в родной DLL, без доступа к VIN (2026-11-12)

- Оригинальная VIDA вернула No response from vehicle, 10/10 J2534 Connect OK;
  B3A50 строго сопоставил 6/6 B9FB: 0x40/125k x2 no_fixture,
  0x50/250k x3 strict_route_rejected, 0x50/500k x1 no_fixture, RX=0.
- B3A51 доказал источник в коде: [Vehicle] VIN доступен UDS/OBD
  синтетическим обработчикам, но **не** формирует D2 B9FB.
- В лабораторном PR #319 native source после Active INI: пишет 14
  `P2 fixture target/opcode/response-id/frame-count (BE)` меток.
  Новый `audit_vida_b3a52_loaded_fixtures.py` сопоставляет последнюю
  историческую инициализацию с тем же текстовым PID, что и фактические
  D2 B9FB запросы из замороженного B3A47 append-окна, и выдаёт только
  категории zero_frames_loaded / frames_loaded_unverified / not_observed.
  Восемь синтетических регрессионных тестов; ни VIN, ни путь, ни исходный
  CAN/ECU ответ или идентификатор процесса не публикуется.
- Отдельная owner-only версия для Downloads
  `Invoke-VirtualCar-B3A52-LoadedFixtures.py` проверяет старый
  приватный B3A46 manifest, исходный SHA256 B3A47 и читает не более
  8 МиБ до baseline + точно прежний B3A47 append window.
  Не требует запуска VIDA и никогда не переписывает INI.
- Следующий gate: ревью PR, интеграция в development, точный
  автоматический VMware CI, owner-only категориальный вывод B3A52.
  Нет Active INI → статус not_observed, а не ложный PASS.
  PID-совпадение не доказывает оригинальное DLL process binding.
  #326/#4 OPEN, оригинальный VIN/ECU RX NOT_VERIFIED, main/release без изменений.


## B3A51: отделить наличие 17-символьного VIN от готовности D2 B9FB (2026-11-12)

- В `virtualcar.c` `[Vehicle] VIN` используется в синтетических ответах UDS
  `22 F190` / `22 F114` и OBD `09 02`. Volvo D2 `B9FB`
  **не формируется из этой переменной**: только из явно заданных
  `[D2_40]` / `[D2_50]` кадров, валидированных отдельно.
- Операторский B3A50 (замороженный старый append window оригинальной VIDA)
  доказал 6/6 D2 маршрутов: 0x40/125k 2 no_fixture;
  0x50/250k 3 strict_bus_rejected; 0x50/500k 1 no_fixture,
  RX=0, оригинальная VIDA сообщила No response from vehicle.
- Новый `audit_vida_b3a51_vin_d2_readiness.py` проверяет только
  явно заданный локальный `virtualcar.ini`: наличие VIN без публикации,
  `StrictRouting`, объявленные B9FB FrameCount и наличие ключей.
  Не читает значения кадров для имитации OEM ответа, не редактирует
  конфигурацию и не проверяет процессную атрибуцию старого запуска.
  Восемь синтетических регрессионных тестов.
- Следующий gate: review, merge `development`, автоматический VMware CI
  success на точном SHA, затем по желанию owner-only локальный
  аудит **реального** INI из DLL для подтверждения текущей конфигурации.
  Никакой запуск оригинальной VIDA или генерация VIN ответа не требуется.
- Истинный ответ CEM для MY2009 не подтверждён, Issues #326/#4 OPEN;
  `main`, релизы и исходные данные не трогать.


## B3A50: шесть D2 запросов в оригинальной VIDA, source-backed offline attribution (2026-11-12)

- Оператор зафиксировал оригинальную VIDA ошибку `No response from the vehicle`.
  B3A49 из замороженного окна B3A47: 10/10 Connect OK;
  6 D2 request metadata, из них 3 `strict_bus_rejected`
  и 3 `no_validated_fixture`, 0 RX staged/delivered; 7 TX всего,
  K-Line только LOCAL ACK (5), 1 P3 F114 без фикстуры.
- Лабораторный код PR #319 пишет четыре BE слова для каждого D2:
  target/opcode/baud/flags, и 4-байтную метку исхода.
  Новый `audit_vida_b3a50_d2_matrix.py` (8 синтетических тестов)
  классифицирует `CEM_40/50`, `B9FB/B9F0/B9FC`, скорость и
  исход только при однозначной локальной паре в пределах 24 строк.
  Публикуются исключительно категории; PID, VIN, CAN, пути и хеши
  исходных журналов остаются приватными.
- Следующий gate: ревью PR, merge в доверенный `development`,
  автоматический VMware CI на точном SHA и проверка
  **сохранённого** B3A47 окна владельцем. Не запускать VIDA заново.
  Эмуляторные базовые скорости 0x40/125k и 0x50/500k не удостоверяют
  настоящий OEM маршрут XC90 V8 MY2009.
  Issues #326 и #4 OPEN, без вымышленных ответов CEM, `main`
  и публичных релизов.


## P0: B3A47, приватная передача B3A46 → B3A45 (2026-11-12)

- Для исходного `development` `01084365d255ac28512e15670017fe61fe18e3c0`
  автоматический VMware CI #43279167318 завершился `success`.
  Предыдущий B3A46 standalone Downloads баг исправлен PR #331.
- B3A45 был способен читать лишь вручную заданный `--virtual-log` и
  ошибочно принимал каталог пользователя за корень репозитория при
  отдельном запуске из Downloads. Этот узкий этап исправляет ROOT и
  добавляет `--candidate-manifest` с обязательным 1-based
  `--candidate-index` из приватного B3A46 manifest.
- Разрешены только фиксированная схема, `native_marker_in_tail`,
  положительный счётчик маркеров и `SectorVVirtualCar.log` без
  символьной ссылки. Прямая передача `--virtual-log` остаётся.
  Восемь синтетических проверок охватывают выбор источника, ошибки,
  конфиденциальность, отказ от перезаписи и устаревший CLI.
- Следующий gate: ревью PR, точный merge SHA `development`, **новый**
  owner-only автоматический VMware CI success и затем **операторский**
  B3A46 manifest + B3A45 baseline/delta в одной оригинальной VIDA
  guest-сессии. Клиентский вызов, загруженная оригинальной VIDA DLL,
  ответ CEM, принятый VIN и физический J2534 остаются NOT_VERIFIED.
  Исходные журналы и manifest в GitHub не загружать, #326 и #4
  не закрывать, `main` и релизы не менять.


## P0: граф ReadVin в экспортированном XML VIDA (2026-11-10)

- В 17 языковых XML из проверенной SQLite-копии граф находится под
  `script/content`. Старый аудитор возвращал нулевые счётчики, поскольку
  искал узлы и обработчики только под `script`.
- Аудитор поддерживает обе структуры и отклоняет дубли и смешанные графы.
  Повторная проверка всех 17 документов дала 14 узлов, 7 ReadVinComponent,
  2 объявления AddVIN и 1 SetX40Serial. XML обрабатывался только в памяти.
- Это структурная проверка. Следующий шаг по
  [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) требует
  независимого подтверждения выбранного профиля и фактического TX/RX.
  Автоматический VMware CI проверяется по точному SHA `development`.

## P0: генерация и выдача B9FB в локальных журналах (2026-11-09)

- База исследования `34c1d0473e001e33ba19fbc94f3c9b7ee8b8b6a5`.
  В гостевой Windows анализатор складывал `RX (simulated)` с выдачей J2534
  и ошибочно оценивал 121 ответ по 26 записей. Общий парсер теперь берёт
  выданные кадры, а при их отсутствии использует отдельный поток генерации.
  Семь проверок включают полный, частичный и повторный RX.
- Повторная проверка 12 локальных журналов и 24 INI дала три полных
  симуляторных набора `0x50` и один полный набор только из INI с
  неподтверждённым происхождением. `0x40` наблюдался без RX. Группа
  отличается только наблюдаемым 17-байтным полем. Код MY2009 в одном
  симуляторном ответе не устанавливает источник физического CEM.
- Для [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) всё ещё
  нужна независимая разрешённая запись от XC90 V8 MY2009. Проверяйте
  автоматический VMware CI на точном SHA `development`.

## P0: приватный поиск B9FB-вариантов, отличающихся наблюдаемым 17-байтным полем (2026-11-09)

- **База:** `development` `a9f6f052968aef08cd31e7cda2f0fd52aaddac16`,
  [CI #42692395600](https://github.com/vorlocsev/virtualcar/actions/runs/42692395600)
  `success` (615 Python-тестов, один skip, 33/33 GitHub steps).
- Codex в локальной гостевой Windows уже подтвердил загрузку точной x86
  LAB DLL в WOW64 SectorV и 11 B9FB-запросов без RX при `B9FBFrameCount=0`.
  В Issue #4 зафиксированы 24 локальных INI и 12 J2534-файлов, среди которых
  встречаются симуляторные ответы и последовательности с подставленным годом
  в VIN-подобном поле. Прямой независимый MY2009 ECU origin не установлен.
- В отдельной feature-ветке добавлен read-only инструмент
  `emulator/tools/audit_p2_b9fb_local_variants.py` для **локального**
  группирования кандидатов с точным совпадением CAN ID, 13 кадров,
  контрольных байтов и всех байтов за исключением второго 17-байтного
  наблюдаемого текстового поля в одной опубликованной 88-байтной структуре.
  Отчёт содержит только категории, индексы источников/сеансов, количества
  значений и текстовую маркировку эмулятора без путей, VIN, CAN-кадров и
  хешей. Совпадение НЕ удостоверяет модель, OEM происхождение или VIN.
- Восемь изолированных проверок: транспорт и закрытый статус replay, только
  17-байтная вариация, отличие вне поля, отличие CAN ID, смешанная
  симуляторная маркировка, сломанная последовательность, негативный/иной
  формат, CLI-конфиденциальность и запрет перезаписи.
- **Сначала** PR review и автоматический CI на exact merged SHA, потом
  использовать анализатор *только внутри гостевой Windows* с разрешёнными
  исходными журналами. Ни исходные логи, ни донорские INI, ни реальные VIN
  в GitHub не загружать. Не менять `main` и PR #2, не создавать публичный
  релиз, не считать PDF/SQL VIDA OEM проверенными.
- [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) остаётся
  OPEN до независимого подтверждения происхождения B9FB и реального
  read-only принятия VIN/ECU в GUI; физический J2534 не тестирован.

---


## P0: D2/B9FB import needs explicit candidate selection, never source authenticity by length (2026-11-09)

- Last verified integration baseline `development` SHA
  `665989bc394ec302a89718ed4f7b9994b9ec0062`,
  [VMware CI #42688487593](https://github.com/vorlocsev/virtualcar/actions/runs/42688487593)
  `success` after [PR #293](https://github.com/vorlocsev/virtualcar/pull/293).
- The user-operated real isolated VMware SectorV session `p0-gui-004` confirmed
  the exact x86 LAB J2534 DLL loaded in the WOW64 SectorV process (matching
  module, registered temporary Registry32 entry and sole J2534-window PID).
  GUI showed Connected/12.5 V then VIN read failed, empty ECU identity.
  CEM B9FB: 0x40/125 kbit/s five `no_fixture`, 0x50/500 five `no_fixture`,
  0x50/250 one `strict_route_rejected`, all eleven 0 RX; P3 `22F114`
  twice unimplemented/unhandled. Runtime origin of individual backend requests
  remains uncorrelated; no OEM success or physical J2534.
- Privacy/provenance defect in `tools/import_p2_trace.py`: with more than one
  D2 response it silently did `max(groups,key=len)`. The guest's local
  candidate collection includes simulator-generated responses, so this can
  choose a perfectly framed but non-OEM sequence by length alone.
- Focused mitigation on a development child branch: retain frame-only
  `sessions()` compatibility, add read-only per-session textual origin
  classification (emulator-marked vs unknown), require explicit zero-based
  `--session-index` if multiple responses, reject invalid indices before
  writing, and prepend a `replay_approved=false` comment to each *private*
  imported INI. Never infer authentic CEM from missing emulator markers.
  Eight regression groups cover one/many, shorter-negative selection,
  invalid/out-of-range, both origin classes, mixed RX and output preservation.
- **Gate:** reviewed focused PR into `development`, then actual automatic
  trusted owner-only VMware CI **success on the exact merged SHA**. This
  change does not produce any real B9FB source data, does not ship a new LAB
  INI, and does not allow VIN/ECU acceptance. [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  remains OPEN pending a licensed, source-backed independent MY2009 CEM capture.

---


## P0: загрузка J2534 в SectorV под WOW64 (2026-11-09)

- В отдельном read-only запуске SectorV в VMware GUI показал подключение
  виртуального адаптера и ошибку чтения VIN. Список ECU остался пустым.
- 32-битный снимок подтвердил загрузку зарегистрированного PE32/x86 провайдера.
  Он отличается по байтам от LAB `51c6bcb`. Прежний 64-битный снимок пропустил
  загруженную DLL. Аудитор теперь запрашивает и WOW64-модули, сохраняя
  прежнюю обезличенную схему. Семь проверок включают реальную x86 DLL в
  отдельном системном процессе и недоступный либо неполный снимок.
- В следующем read-only сеансе временная отдельная регистрация позволила
  выбрать точную LAB DLL `87b7dca`. Исправленный x64-аудитор и независимый
  x86-снимок подтвердили её загрузку. SectorV показал подключение, ошибку VIN
  и пустой список ECU. Из 11 B9FB десять завершились `no_fixture`, один
  отклонила строгая маршрутизация, RX отсутствовал. Временная запись удалена,
  значения штатной записи сверены.
- При нулевом RX операторский отчёт теперь различает отсутствие фикстуры
  и отклонение маршрута, если явные статусы полного окна J2534 покрывают
  все наблюдаемые запросы B9FB. Например, для 10 `no_fixture` и одного
  отклонения маршрута совет содержит обе проверки. Счётчики backend и
  снимок модуля остаются отдельными наблюдениями.
- Следующий шаг по [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  требует проверенной совместимой CEM-записи для XC90 V8 MY2009 и отдельной
  проверки принятия VIN и ECU в SectorV. Проверяйте автоматический VMware CI
  по точному SHA `development`.

## P0: block unreviewed INI bytes from private VMware LAB (2026-11-09)

- **Current development baseline:** `7b6fa203605bf8586e19012c22d5263ece206bf5`;
  owner-only [CI #42671554194](https://github.com/vorlocsev/virtualcar/actions/runs/42671554194)
  **FAILED before creating any job** (0 jobs, 0 artifacts; GitHub API rejected
  rerunning failed jobs with 403). Keep [Issue #290](https://github.com/vorlocsev/virtualcar/issues/290)
  open until infrastructure/admission cause is identified; no false CI success.
- **Source-backed privacy flaw:** `package_vmware_lab.py` checks disabled CEM frame
  counts and synthetic VIN, but copies **complete** source `virtualcar-p2.ini`
  and `virtualcar-default.ini` to the private ZIP. It previously could include
  an unused `B9FBFrame0`/DID payload, donor comment or extra identifiers
  even when the active replay is disabled. `BUILDINFO` claiming no private
  vehicle data does not magically remove those bytes.
- **Change:** pin SHA256 of both complete reviewed, synthetic INI files
  (including comments and inactive fields) before packaging, and independently
  reject altered copies in the ZIP verifier, even when source and archive
  checksums are both repaired. Future safe source INI changes require explicit
  review and updated pins; unrelated source code remains outside this guarantee.
- Eight focused packager checks include approved-profile acceptance plus seven
  reject cases; two verifier regressions reject rehashed source-and-ZIP
  tampering. Existing packaging and redacted collector tests continue.
- **Merge gate:** one reviewed PR into `development`, then inspect automatic
  owner-only VMware CI on **exact merged SHA** and check for a real 3-day
  private Actions LAB artifact with ZIP and SHA256. If again 0 jobs,
  report an infrastructure blocker rather than marking tests passed.
  Keep [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) open:
  real isolated SectorV GUI VIN/ECU acceptance and physical J2534 untested.
  Leave `main` and draft PR #2 untouched.

---


## P0: private VMware LAB artifact gate (2026-11-09)

- Checked current `development` baseline `5987c5bba2e49eb92d92859f53654b5d89bce374`:
  [owner-only VMware CI #42667246867](https://github.com/vorlocsev/virtualcar/actions/runs/42667246867)
  **SUCCESS**. This is offline validation, not a real SectorV GUI test.
- Previous CI built and verified a real synthetic P2 x86 LAB ZIP, then deleted it;
  no downloadable package remained for the authorized manual guest observation.
- This focused change adds **private** Actions upload only on successful owner
  `development` push and only after all existing CI steps complete. The verified
  x86 ZIP and matching external SHA256 are retained for 3 days, then deleted by
  GitHub. Package retains the synthetic P2 read-only profile and flags
  `vmware_e2e_verified=false`, `operator_gui_acceptance_verified=false`.
  No donor VIN, raw logs, security access, releases or `main` merge.
- The preexisting packaging smoke still removes its copy. A second packaging
  pass after all gates may retain the archive only when `github.sha` equals the
  actual checked-out owner-development push SHA. Persistently hosted runner
  temporary output is removed via unconditional final step. Eight CI safety
  checks cover trigger scope, gate order, exact two file paths, sidecar, failure
  cleanup and negative unauthorized retention.
- **Next gate:** check exact merged `development` SHA, successful automatic
  workflow and an actual `Artifacts` entry with a ZIP plus `.zip.sha256`.
  Only then offer the private LAB download from that run for an isolated
  human-observed SectorV GUI session. The operator report still cannot prove
  OEM identity from J2534 delivery. [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  stays open until real guest evidence; keep draft PR #2 and `main` untouched.

---


## P0: raw CAN FC telemetry attribution requires an active matching exchange (2026-11-09)

- **Last verified baseline:** `development` `26e1266bdf9c4f2fb9d42e675504c7f2b4e65259`, owner-only automatic [VMware CI #42662926844](https://github.com/vorlocsev/virtualcar/actions/runs/42662926844) **SUCCESS**, 30/30 steps, 582 Python tests (1 optional skip) and all 8 FC OVERFLOW queued-CF native checks passed.
- Source-backed evidence gap: `begin_tx_evidence` previously suppressed any CAN TX whose first data byte had FC PCI high nibble `0x3`, **even with no pending FF or on an unrelated CAN ID**. Such late/stray frames could disappear from the diagnostic `tx_received` / terminal timeline. A matching FC that belongs to a pending exchange must still be a control continuation, never a new request.
- Minimal fix: classify as FC continuation only with `pending_len>0` and exact `pending_request_id`. Make a wrong-address FC fall through once to the existing `UNHANDLED/unhandled_request/no_response` evidence, without touching the old pending transfer. Short matching, WAIT and CTS remain control frames; no ECU/ISO-TP payload changes.
- Eight synthetic native C regressions: no-pending CTS, no-pending short FC, matching CTS, matching WAIT, wrong FC from second configured ECU, wrong FC from unknown ECU, short matching FC, and late FC after CLEAR_RX with fresh SF recovery.
- **Merge gate:** one focused PR to `development`, followed by fresh automatic owner-only VMware CI **SUCCESS on exact merged SHA**. No previous green run can verify this change.
- **Still unverified:** real isolated read-only SectorV GUI guest, x86 J2534 adapter binding, CEM B9FB, VIN and ECU list in one operator session. P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) remains open. No `main` merge or release.

---


## P0: FC OVERFLOW retracts unread raw ISO-TP CF after prior grant (2026-11-09)

- Last **verified** development baseline: `4718e169886dc7b487b0b2feb132d80097259e50`, automatic [VMware #42660872820](https://github.com/vorlocsev/virtualcar/actions/runs/42660872820) **SUCCESS** (30/30; 582 Python tests, one optional skip, operator x86 preflight).
- Confirmed native implementation gap: after a CTS/BS=1 queues CF1 while FF remains queued or already delivered, a later matching FC `0x32 OVERFLOW` clears `pending_len` and records a response abort but does **not** remove that already staged unread CF1. The next `PassThruReadMsgs` can deliver a CF belonging to an aborted exchange. Existing legacy F08 explicitly preserves an already queued FF on OVERFLOW; that behavior is retained, not redefined.
- Focused fix: compact only unread CF frames bearing the current private raw ISO-TP exchange generation; keep earlier FF, unrelated FIFO, exact ordering, and peers. Emit `rx_dropped/flow_overflow` evidence for every discarded CF when telemetry is on; clear FC credits, next-us and pending exchange to prevent resurrection. Do not use backend RID for transport decisions.
- Eight deterministic read-only C host scenarios: queued FF, delivered FF, queued FF+CF1, delivered FF+queued CF1, unrelated FIFO order, circular wrap, backend-disabled path, peer-channel independence plus new SF recovery. No synthetic OEM CEM replies added.
- **Gate:** merge focused PR to `development`, then confirm fresh automatic owner-only VMware **SUCCESS** on exact merged SHA. The earlier green run is not a result for this patch.
- **Still unverified:** actual isolated read-only SectorV GUI client, x86 J2534 selection/loading, B9FB exchange and accepted VIN/ECU list for [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4). No `main` merge or release.

---


## P0: read-only PE32/x86 reference preflight for operator GUI capture (2026-11-09)

- Last **verified** baseline: `development` `753c7492502b21fed05a6eb8f61f13f0b6b47307`, automatic [owner-only VMware CI #42656561052](https://github.com/vorlocsev/virtualcar/actions/runs/42656561052) **SUCCESS** (30/30, native CLEAR_RX and Go F10 backups included). No newer GUI evidence.
- Concrete operator gap: `audit_vmware_sectorv_process.ps1` can compare a registered x86 J2534 provider against a supplied reference DLL by bytes, yet its `reference_dll_pe32` output was permanently `not_assessed_by_this_tool`; an identical but incompatible x64 or invalid reference could receive the same apparent comparison outcome as an x86 reference.
- Narrow improvement: operator-only bounded, read-only PE/COFF Machine+Magic inspection of optional reference DLL; categorize `x86_pe32_header / other_pe / invalid_pe / unverifiable / not_compared`, never execute or load it, expose no paths or hash. Align strict Python redacted triage validation and recommendation; preserve historical `not_assessed_by_this_tool` input compatibility. Invalid or other-architecture PE header must not be treated as an x86 preflight.
- Eight PowerShell synthetic header/gate checks plus eight Python categorical triage cases, spoofing rejection; 32-bit J2534 runtime, ECU payloads, CAN, SecurityAccess and build outputs unchanged.
- **Gate:** focused PR to `development`, then exact merged-SHA full automatic owner-only VMware CI **SUCCESS**. Never infer SectorV GUI VIN/ECU success from this operator preflight; [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) remains open pending a real isolated read-only Windows GUI guest run with x86 binding, CEM B9FB, VIN and ECU evidence. No `main` merge or release.

---


## CI gate: rapid Windows F10 backup filename collision (2026-11-09)

- [PR #278](https://github.com/vorlocsev/virtualcar/pull/278) merged `development` `d0f4baab8197e7f62a2ca9ac9b4a2fcad170d38c`.
- Automatic owner-only VMware [CI #42655587265](https://github.com/vorlocsev/virtualcar/actions/runs/42655587265) **FAILED**, not green: all 8 new raw-CAN ISO-TP CLEAR_RX native checks passed, but `go test ./...` failed `TestBackendTelemetryF10ToggleBackups` because 2 rapid toggles produced only one `.dev49-*.bak` backup on Windows.
- Source reason: `emulator/control/backend_config.go` names backups with `time.Now().UnixNano()`. Consecutive calls can receive the same clock value on Windows, allowing the later backup rename to replace the previous backup. This is independent of the native J2534 change.
- Narrow Go fix: cryptographically random 128-bit backup suffix, explicit existence refusal, unchanged original rollback and file permissions. Synthetic regression toggles eight times and requires all eight distinct exact-byte snapshots with no temporary leftovers.
- **Gate:** focused follow-up PR into `development`, then fresh automatic owner-only VMware full **SUCCESS** on exact merged SHA including both Go tests and all eight native J2534 tests. Do not count #42655587265 as success. SectorV GUI/P0 Issue #4 remains unverified; no `main` merge or release.

---


## P0: CLEAR_RX_BUFFER must cancel staged raw CAN ISO-TP (2026-11-09)

- Latest verified baseline before this patch: `development` `751f3053fdece867e166377d93ee8fef0450b171`, automatic owner-only [VMware #42652390551](https://github.com/vorlocsev/virtualcar/actions/runs/42652390551) **SUCCESS** (30/30).
- Source-backed gap: `PassThruIoctl(IO_CLEAR_RX_BUFFER)` cleared RX FIFO and staged D2 but retained `pending_len`, the ISO-TP FC grant, and `pending_raw_exchange`. A later CTS could emit CF1/CF2 from the discarded FF, or a previously granted transfer could stage stale CFs after the queue was cleared. Old F11 Group 3 test explicitly expected this obsolete behavior.
- Focused fix in `emulator/src/virtualcar.c`: call existing evidence cancellation before resetting all staged raw CAN FF/CF continuation and queued private metadata. Preserve peer channels, monotonically increasing exchange counter, recorded D2 behavior and unrelated J2534 APIs. Keep all ECU replies unchanged.
- Eight native host scenarios: queued FF/late CTS, already-delivered FF, BS=1 suspended CF, BS=0 fully staged RX, wrapped RX FIFO metadata, telemetry disabled, parallel peer, fresh request recovery. Update F11 legacy expectation to require no orphan CF.
- **Gate:** merge focused PR into `development`; require a fresh automatic complete owner-only VMware CI **SUCCESS** on that exact merged SHA. Previous green #42652390551 does not validate this change. No claims of real SectorV GUI or physical J2534 integration.
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) still requires a real isolated read-only SectorV GUI run observing adapter selection, B9FB, VIN and ECU list in one session. No `main` merge or release before the GUI evidence.

---


## P0: cancel last raw CAN ISO-TP exchange even after all CFs were queued (2026-11-09)

- Exact verified `development` baseline:
  `5c7c34b8f204199a431ca94e8a71e84f30f47454`,
  automatic owner-only [VMware CI #42650716877](https://github.com/vorlocsev/virtualcar/actions/runs/42650716877)
  **SUCCESS**: 573 Python tests (572 pass, one optional skip),
  eight new native strict D2 filtering cases and 30/30 steps.
- Actual source defect: raw CAN `pump_can_cf` with CTS/BS=0 can enqueue
  FF,CF1,CF2 and set `pending_len=0` immediately, **before any of
  the frames are read**. Then `emit_response` for a newer UDS request
  skips its existing `if(c->pending_len)` supersession branch and
  leaves those fully staged but unread frames mixed with the new
  reply. Prior #274 covered only cases where CF staging was still pending.
- Focused native fix: when `pending_len=0` on raw CAN, check for
  queued slots tagged with the last `pending_raw_exchange` generation,
  which remains available even after CF staging is complete. If any
  remain, drop only those old exchange's unread FF/CF, preserve all
  unrelated FIFO and peer channels, and mark the original RID
  `superseded/aborted`. If all frames have already been **delivered**,
  do not retroactively abort the prior successful response.
  This private generation does not depend on backend telemetry.
  No change to ECU payloads, J2534 ABI, SecurityAccess, CAN TX or P0
  GUI evidence classification.
- Eight deterministic C host cases: all FF/CF staged, FF already
  delivered, FF+CF1 delivered, unrelated FIFO ordering, ring-wrap,
  disabled backend logs, peer-channel independence, and prior
  fully delivered exchange remaining `responded`.
- **Gate:** focused PR merge into `development`, then new full
  owner-only VMware CI on its exact merged SHA. Prior baseline CI
  cannot validate this patch.
- P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  still requires genuine isolated read-only SectorV GUI,
  x86 J2534 adapter selection, B9FB, VIN display and ECU list.
  No `main` merge or published release before that evidence.

---

## P0: stop D2 replay on first strict-filtered frame (2026-11-09)

- Verified exact baseline `development`:
  `e01fd33d1d328d34fc8931c366d3e13f699b810c`,
  automatic owner-only [VMware CI #42649028073](https://github.com/vorlocsev/virtualcar/actions/runs/42649028073)
  **SUCCESS**: 573 Python tests (572 pass, one optional skip),
  all eight native raw ISO-TP retry tests, fixed F08 legacy test,
  and 30/30 workflow steps.
- Source-backed D2 defect: `pump_d2` previously incremented
  `d2_pos` even when `enqueue` rejected a recorded B9FB frame
  by a strict CAN data-byte filter. It could emit a later recorded
  frame after an earlier missing one, creating a noncontiguous
  D2 response in SectorV.
- Narrow native fix: if `enqueue` leaves FIFO tail unchanged,
  this is a filter rejection (full queues are already deferred).
  Stop staging the remainder and call `backend_end_if_drained`.
  The existing `filter_reject` drop cause determines terminal
  `dropped` after already-admitted queued frames are dequeued.
  No new positive OEM D2 or A3/A6/B9F0 response, no J2534 API
  changes, no car writes.
- Eight native C host regressions with synthetic three-frame
  B9FB fixture: no PASS filter, later-only PASS cannot create
  an orphan, FF-only PASS stops before frame 3, first two PASS
  but final rejected, full-ID PASS delivers all, peer channel
  unaffected, new B9FB succeeds after changing filters, and
  the same stop rule works with telemetry disabled.
- **Gate:** focused PR to `development`, then automatic
  full owner-only Windows VMware CI must complete **SUCCESS**
  on the exact resulting merged SHA before this is verified.
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  still requires an actual isolated read-only SectorV GUI
  J2534 adapter/B9FB/VIN/ECU run. Keep `main` and releases
  untouched.

---

## P0: legacy F08 Group C gate after raw ISO-TP FIFO retraction (2026-11-09)

- [PR #274](https://github.com/vorlocsev/virtualcar/pull/274)
  merged `development` `e126bf2f01393b5fc56cf21e3e78f617285a3d87`.
  A manual owner-only [VMware CI #42648412376](https://github.com/vorlocsev/virtualcar/actions/runs/42648412376)
  from `main` with trusted `source_ref=development` ran eight **new**
  `P0 ISO-TP retry` native cases successfully but **FAILED** the
  older F08 native test on `virtualcar_test.c` Group C, line 3131.
  Earlier automatic push CI for `e126bf2f` did not materialize.
- Group C asserted no `request_completed` event and expected to
  dequeue a stale FF before the next SF, which is the **old bug**.
  The new PR #274 transport removes the old queued FF and finishes
  the old request as `superseded/aborted` immediately, then leaves
  the new tester-present SF in FIFO to be read.
- Narrow **test-only** update: before reading, assert one aborted
  terminal and exactly one queued SF; then assert SF is delivered,
  total two terminal events, exactly one aborted and one responded.
  New eight synthetic tests remain unchanged. No J2534 runtime,
  CAN, D2, OEM replies or physical hardware changes.
- **Gate:** merge PR into `development` only, verify a new full
  owner-only VMware CI **SUCCESS** on the exact merged SHA or explicit
  trusted development checkout. Never call #42648412376 successful.
  If automatic push CI fails to materialize, owner may use
  `gh workflow run vmware-development-validation.yml -R vorlocsev/virtualcar --ref main -f source_ref=development`
  and verify the checked-out source SHA from job logs.
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  still requires real, isolated read-only SectorV GUI selecting the
  virtual J2534, B9FB, VIN and ECU list. No `main` merge or
  published release.

---

## P0: queued raw FF/CF after an unfinished UDS exchange is superseded (2026-11-09)

- Verified exact baseline `development`:
  `a8f72f192a34d519abf5f6e7bd699a6e8e959b4a`,
  owner-only [VMware CI #42644997776](https://github.com/vorlocsev/virtualcar/actions/runs/42644997776)
  **SUCCESS**: 573 Python tests (572 passed, 1 optional skip),
  native eight CF-filter-gap regressions and 30/30 CI steps.
  Previous [#42644267839](https://github.com/vorlocsev/virtualcar/actions/runs/42644267839)
  is **cancelled** due to a synthetic test's legacy PASS filter loop.
- Source issue: `emit_response` for raw CAN clears `pending_len` and
  marks a prior response superseded, but **leaves FF/CF frames of that
  still-pending exchange already queued** in the J2534 RX FIFO.
  A following response can be read alongside those stale old frames,
  even on unchanged CAN baud. Existing #271 only covered a
  `DATA_RATE` change; this is same-bus retry.
- New transport-private, nonzero `pending_raw_exchange` and per-slot
  `queue_raw_exchange` tags are independent of optional backend
  request IDs. On supersession of an unfinished raw CAN ISO-TP
  response, remove exactly that exchange's queued FF/CF before the
  next answer is added. Preserve unrelated FIFO, completed SF,
  peer channels, ring-wrap semantics and existing trace abort event.
  Transfer/clear the private tag through all FIFO compaction/dequeue
  paths (D2, passive, DATA_RATE). No ECU writes or positive OEM
  response changes.
- Eight native C host regressions: old queued FF discarded,
  previously delivered FF with pending CF cancelled, staged FF+CF1
  cancelled, unrelated FIFO order, wraparound queue, backend
  telemetry disabled, independent peer channel, and previously
  completed SF remaining intact.
- **Gate:** review PR, merge only into `development`; require
  a fresh full owner-only VMware Windows CI **SUCCESS** for exact
  resulting commit SHA before claiming tested.
- P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  remains open pending real operator-observed isolated read-only
  SectorV x86 J2534 adapter/B9FB/VIN/ECU evidence.
  Do not change `main` or publish release.

---

## P0: CF filter-gap host FIFO setup avoids legacy PASS deadlock (2026-11-09)

- [PR #272](https://github.com/vorlocsev/virtualcar/pull/272) merged to
  `development` `719d2507f580be38089edd4f2ce75c1941b9b525`.
  Automatic owner-only [VMware CI #42644267839](https://github.com/vorlocsev/virtualcar/actions/runs/42644267839)
  reached native C host regression, but new case 5 can hang:
  `fill_untraced_rx` loops until the FIFO is full, while the test
  still has a strict FF-only PASS filter installed. Even with
  `g_strict_j2534_filters=0`, the legacy filter path continues to
  enforce an existing PASS filter, rejecting every synthetic 0x555
  filler frame. This is a **test setup** bug, not evidence of a
  production blocking J2534 deadlock.
- Test-only correction: while the test populates its unrelated FIFO,
  clear installed J2534 filters; after filling, reinstate strict
  FF-only PASS filter *before* sending CTS. This models pressure on
  the queue while keeping CF1 rejected. No native emulator
  production source or proof rules changed.
- **Gate:** squash-merge into `development`, require new automatic
  VMware CI success for exact merged SHA, including 8 native
  CF filter-gap cases and 30/30 steps. Do not count #42644267839
  as successful if it times out/cancels.
- P0 Issue #4 still requires genuine isolated read-only SectorV
  GUI adapter/B9FB/VIN/ECU evidence. No `main` or release.

---

## P0: abort strict-filtered ISO-TP CF before any later sequence number (2026-11-09)

- Verified starting `development` is
  `426d93829dca039a61d696d7a69e2ab0a08e661c`;
  automatic owner-only [VMware CI #42642408111](https://github.com/vorlocsev/virtualcar/actions/runs/42642408111)
  **SUCCESS**, Python 573 tests (572 pass, 1 optional skip),
  native C harness and full 30/30 workflow steps.
- Source-backed bug: `pump_can_cf` under strict raw CAN byte-pattern
  filtering always increments `pending_pos` and ISO-TP Sequence Number
  even if `enqueue` rejects CF1 by PCI payload. A filter allowing
  FF and CF2 but not CF1 could emit an invalid FF, CF2 sequence.
  Prior P0 #270 only required successful FF enqueue, not continuity
  for subsequent filtered CFs.
- Minimal fix in native J2534 `virtualcar.c`: if `enqueue` leaves FIFO
  count unchanged while space is available, the CF was not admitted.
  Keep existing `filter_reject` drop evidence, clear this channel's
  pending CF, grant/credit and timestamp state, and finish backend
  trace as `dropped` after any queued FF/CF is consumed. Never
  emit CF(n+1) after a lost CF(n), even following another CTS.
  Ordinary allowed CF and FIFO backpressure behavior unchanged.
- Eight deterministic native C host checks in
  `test_raw_can_cf_filter_gap_isolation`:
  FF only/CF1 denied; late CTS silent; FF+CF2 allowlist cannot
  skip CF1; CF1 passes but CF2 denied; FIFO-full grant resumes
  with CF1 denied; independent healthy peer; fresh broad-filter
  FF/CF1/CF2 success; long F106 read (145-byte) allows CF1 and
  CF3 but not CF2 and never emits CF3.
- **Gate:** review PR, merge into `development` only, and verify new
  automatic owner-only VMware CI on the exact merged SHA before
  calling this correction tested.
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  still awaits a real isolated read-only SectorV GUI observation:
  virtual x86 J2534 binding, B9FB, VIN, ECU list. No `main`
  merge, physical J2534, new fabricated OEM replies or release.

---

## P0: isolate raw CAN ISO-TP responses across DATA_RATE retune (2026-11-09)

- Exact verified baseline `development`:
  `bb18752cb6ccf6e23d6eb0fe4ea0cdd6b627680e`,
  automatic [VMware CI #42640173812](https://github.com/vorlocsev/virtualcar/actions/runs/42640173812)
  **SUCCESS**, Python 573 tests (572 passed, one optional skipped),
  30/30 steps, native 8-case FF admission guard passed.
- Source defect: `PassThruIoctl(IO_SET_CONFIG)` already superseded
  D2/B9FB and dropped old passive CAN replay on an effective baud
  change, but retained raw CAN ISO-TP **UDS** responses staged/queued
  on the previous bus, including FF and CF after a CTS grant.
- Narrow source change: tag each successfully enqueued emulator-generated
  raw CAN ISO-TP SF/FF/CF with private `queue_raw_response_baud`.
  On effective DATA_RATE change, preserve unrelated FIFO order while
  removing old-baud tagged frames; cancel any staged CF and granted CTS.
  Track removed request IDs and emit dropped/aborted terminal backend
  evidence. Do not infer OEM VIN/ECU or change any transmitted bytes.
  Transfer the tag through D2/passive RX FIFO compactors and clear
  it on enqueue/dequeue. No real hardware, bus TX, ECU writes or PIN.
- Eight deterministic native host scenarios: queued FF + staged CF,
  fully queued FF/CF under CTS, already delivered FF + pending CF,
  unrelated untagged FIFO, queued single-frame UDS, peer channel
  independent, same-baud config no-op, and fresh recorded response
  after switching away and back. All synthetic read-only fixtures.
- **Gate:** PR into `development` only, followed by automatic
  owner-only VMware CI on the exact new merged SHA. Previous
  baseline green CI does not validate this source change.
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  remains pending true isolated read-only SectorV GUI adapter,
  B9FB/VIN and ECU display evidence; no `main` merge or release.

---

## P0: guard raw CAN ISO-TP CF staging on actual FF admission (2026-11-09)

- Verified starting `development`: `7bcdf8514113b6f094028dcf48f1bb1a5a1b75a5`,
  automatic [VMware CI #42638605320](https://github.com/vorlocsev/virtualcar/actions/runs/42638605320)
  **SUCCESS**, Python 573 (572 pass, one optional skip),
  30/30 steps; eight passive RX bus-rate tests passed.
- Source-backed transport issue: `emit_response` for raw CAN
  multi-frame UDS first enqueues ISO-TP FF with `enqueue`, but
  unconditionally populated `pending_len/pending_trace` afterwards.
  A full RX FIFO or strict J2534 filter can reject/drop FF, yet
  later Flow Control still released **orphan Consecutive Frames**.
- Narrow native fix: compare FIFO count before/after FF enqueue and
  *only* stage pending CF when FF actually entered the channel.
  Existing drop evidence (`queue_full`, `filter_reject`) remains,
  and `backend_end_if_drained` can mark a dropped request. No
  J2534 API changes, no ECU response bytes, no writes, and no
  new undocumented CEM behavior.
- Eight deterministic C-harness cases cover no strict PASS,
  matching strict BLOCK, fully occupied queue, later CTS after
  drop, one remaining FF slot + valid CTS, strict PASS FF/CF,
  full FIFO in one channel vs healthy peer, and recovery after
  installing a PASS filter. Entirely synthetic read-only lab.
- **Gate:** focused PR squash merge into `development` only,
  inspect new automatic full owner-only Windows VMware CI
  on exact resulting merge SHA. Existing baseline success does not
  validate this patch.
- P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  still needs real isolated read-only Windows SectorV GUI
  operator observation of x86 virtual J2534, CEM B9FB, VIN display
  and ECU list. Keep `main` and releases unchanged.

---

## P0: passive CAN replay RX belongs to its original bus rate (2026-11-09)

- Exact verified baseline `development`: `008deebfbef563ef7adae41dd185ee536544f7ad`;
  automatic owner-only [VMware CI #42636978059](https://github.com/vorlocsev/virtualcar/actions/runs/42636978059)
  **SUCCESS**: Python 573 (572 passed, one optional skip), 30/30 steps,
  native C blocked ReadMsgs reused channel regression passed.
- Source-backed defect: `pump_recorded_trace` and
  `maybe_passive_frame` only checked CAN baud at *enqueue* time.
  Previously queued old-bus passive RX could still be read
  **after SET_CONFIG(DATA_RATE) switched the channel**, even though
  #267 already cancelled D2/B9FB replay across bus changes.
- Narrow C fix: track private `queue_passive_baud[MAX_QUEUE]` for
  successfully enqueued optional passive recorded fixture/tick frames,
  never for ordinary RX. During *effective* baud retune, first
  supersede D2, then compact FIFO to drop only passive RX tagged
  for a different baud. Preserve ordinary RX FIFO, all other channel
  queues, unchanged-speed behavior and CAN payload bytes. Copy the
  new tag correctly through existing D2 compaction, and clear it on
  successful dequeue. No physical CAN or ECU write paths.
- Eight native source-backed regressions: stale recorded trace removed,
  interleaved untagged RX retained, same baud no-op, peer channel
  isolated, passive synthetic tick removed, ring-wrap compaction,
  filtered-out record not tagging a prior slot, and new correct-bus
  recorded replay after retune. All test fixture frames synthetic.
- **Gate:** focused PR must merge only to `development`; then
  check the new automatic owner-only full VMware CI on its exact
  merged commit SHA before claiming success. Do not count the
  previous baseline CI for this change.
- P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  still requires an actual isolated read-only SectorV GUI operator
  test proving virtual J2534 selection, B9FB delivery, VIN display
  and ECU list; no main merge, public release, or OEM acceptance claim.

---

## P0: prevent a blocking J2534 ReadMsgs crossing channel-ID reuse (2026-11-09)

- Verified exact `development` baseline: `8675734d50aa884b3be0db2ff1215ec4b7f3bb46`,
  [automatic owner-only VMware CI #42635613595](https://github.com/vorlocsev/virtualcar/actions/runs/42635613595)
  **SUCCESS**: 573 Python (572 passed, one skipped), 30/30 steps,
  and all 8 native DATA_RATE retune tests passed.
- Source-backed issue: `PassThruReadMsgs` releases the common J2534 lock
  between polling iterations and resolves `channel(id)` afresh. A
  `PassThruDisconnect` followed by `PassThruConnect` can reuse the same
  numeric ID, so an *old blocked reader* could drain the replacement
  channel's RX queue; an old timeout could also increment the replacement
  channel's telemetry.
- Narrow C fix: monotonic private `U64 session_serial` assigned on each
  successful Connect under `g_lock`; never reset by device Open/Close.
  `ReadMsgs` snapshots the initial serial, validates on every poll and
  at the timeout boundary, returns `ERR_INVALID_CHANNEL_ID` and
  `NumMsgs = 0` for a stale/inactive channel and does not touch a
  replacement's timeout count. A successful original-session read still
  returns its delivered frames; no cross-session counter reset.
- Eight deterministic native host regressions using a one-shot
  intervention during `Sleep(1)` outside the common lock: old
  timeouts, nonblocking empty, disconnect+reconnect reused ID without
  consuming new FIFO, disconnect only, Close/Open reconnect reused ID,
  other-channel reconnect, same-channel DATA_RATE change and a new
  RX on the original session. This is deterministic interleaving,
  not actual multithreaded SectorV acceptance.
- **Integration gate:** review PR, squash-merge only to `development`,
  then inspect new full owner-only VMware CI at the exact merged SHA.
- P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  still needs real isolated read-only Windows VMware SectorV GUI
  adapter selection, B9FB read, accepted displayed VIN and ECU list.
  No invented A3/A6/B9F0 positives, ECU writes, physical J2534,
  `main` merge, published binaries or release.

---

## P0: old B9FB replay must not cross SET_CONFIG DATA_RATE (2026-11-09)

- Verified starting `development` `fac2f4254d60bbe97b9219d63e01be234fa49cfd`,
  automatic owner-only [VMware CI #42634157315](https://github.com/vorlocsev/virtualcar/actions/runs/42634157315)
  **SUCCESS**, Python 573 (572 passed, one optional skipped), 30/30 steps;
  native C harness confirmed lifecycle locking.
- Found real transport-state risk in `emulator/src/virtualcar.c`:
  `PassThruIoctl(IO_SET_CONFIG)` changes `c->baud`, updates the
  passive CEM bridge, but previously retained queued and staged D2
  B9FB frames from the old bus. This could deliver an HS 500k
  response after retuning the same channel to LS 125k.
- Narrow read-only fix: on **effective final** DATA_RATE change,
  call existing same-channel `supersede_d2_exchange` before
  bridge speed synchronization. It cancels queued/staged old D2
  and logs trace terminal status; keeps non-D2 RX FIFO and parallel
  channels intact. No response bytes, J2534 API signatures,
  unvalidated CEM A3/A6/B9F0 replies or physical ECU operations added.
- Also correct `speed_changed` semantics for multi-entry SET_CONFIG:
  if final baud equals original, do not cancel D2 or generate a
  redundant bridge generation. Zero-rate entries remain
  all-or-nothing rejected before mutation.
- Eight deterministic native C regression cases cover staged D2,
  fully queued D2 plus unrelated FIFO, channel isolation, non-rate
  config, same baud, late invalid zero baud, reversible multi-entry
  rate list and fresh recorded B9FB after retuning away/back.
- **Gate:** focused PR must merge to `development`, followed by
  **new automatic VMware CI on the exact merged SHA**. The prior
  successful run does not validate this patch.
- P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  still requires an actual read-only SectorV Windows VMware GUI
  session proving adapter selection, delivered B9FB, client VIN
  display and ECU list. Do not merge `main` or publish binaries
  before real GUI proof.

---

## P0: serialize J2534 device lifecycle checks (2026-11-09)

- Exact verified starting `development`: `27ad427c7f6ebcdb07f49196b3eb06882771306a`;
  automatic [VMware CI #42632265161](https://github.com/vorlocsev/virtualcar/actions/runs/42632265161)
  **SUCCESS**, 573 Python tests (572 passed, one optional skip),
  30/30 workflow steps.
- Source defect in `emulator/src/virtualcar.c`:
  `PassThruOpen` checked `g_open` before acquiring `g_lock`,
  `PassThruClose` checked open state before lock, and
  `PassThruConnect` checked open state before locking then allocated
  a channel afterwards. Concurrent calls could reset another user's
  channel or leave an allocated channel on a closed device.
- Fix moves all `g_open` lifecycle guards into one critical section
  with Open/reset, Close/cancel and Connect/channel allocation,
  preserving null-argument and invalid device error categories.
  All existing read-only and unsupported protocol semantics remain.
- Eight deterministic host C regressions in
  `emulator/tests/virtualcar_test.c`:
  null Open, repeated Open preserving a channel, invalid-device Close,
  stale Connect after Close, another Open at lock-entry, Close before
  Connect's lock, Close before Close's lock, and recovery through
  Open/Connect/Disconnect/Close. This intercepts the host lock shim;
  it does NOT represent a real multithreaded Windows SectorV session.
- **Integration gate:** focused PR to `development`, followed by
  automatic VMware C/Python/C++/.NET CI on the exact resulting merged
  SHA. Do not call the change verified until those steps pass.
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  remains blocked on genuine isolated read-only SectorV GUI run
  with x86 DLL binding, CEM B9FB, VIN and ECU observations. No
  fabricated A3/A6/B9F0 positives, physical J2534, `main` merge
  or published release.

---

## P0: Connect mode append test must tolerate native Windows CRLF (2026-11-09)

- [PR #264](https://github.com/vorlocsev/virtualcar/pull/264) merged into
  `development` `f076da9ddcae98617f04d8b26959e2ae4f8ce6a4`;
  automatic owner-only [VMware #42631860319](https://github.com/vorlocsev/virtualcar/actions/runs/42631860319)
  **FAILED**, Python 573 tests (one skip, one failure). Seven of the eight
  new bounded Connect/SET_CONFIG cases passed.
- The sole failure is `test_bounded_j2534_connect_modes.py::test_08_only_appended_connect_modes_enter_one_operator_window`:
  Windows `Path.open("a", encoding="utf-8")` expands fixture LF into
  CRLF, and `fresh._append_lines` preserves complete raw line endings.
  The test incorrectly compared `\r\n` and `\n` as unequal text.
  Logical records, scopes and categories are unchanged.
- Narrow test-only correction strips terminal CR/LF **for this assertion**
  without weakening `fresh._append_lines` or redacted triage validation.
  Continue to assert that the new bounded window excludes old vendor
  protocol events and private identifiers.
- **Gate:** squash-merge to `development`; verify newly triggered owner
  Windows VMware CI against the exact merged SHA. Do not report #42631860319
  as successful. No physical J2534, true SectorV GUI identity proof,
  `main` merge or release. [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  remains open.

---

## P0: bounded J2534 Connect / SET_CONFIG mode evidence (2026-11-09)

- Starting verified `development`: `891b5b8f6cdb206fa51bfc1a3a68dbcc00917e2e`;
  automatic owner-only VMware [#42630511290](https://github.com/vorlocsev/virtualcar/actions/runs/42630511290)
  **SUCCESS**, 565 Python tests (564 passed, one optional skipped),
  30/30 CI steps. Earlier #42630169613 failed a test that guessed the
  CI runner's provider state; #263 corrected the test expectation.
- Source finding: `audit_j2534_connect.py` already classifies native
  BE `Connect result` by protocol, named flags, baud and return status,
  and `SET_CONFIG` by named parameter/applied-or-no-effect. The actual
  operator `Begin/Finish` summary previously kept only connect attempts
  and statuses, hiding the route information needed to diagnose
  missing SectorV B9FB requests.
- Change: include categorical `connect.mode_evidence` in the *already
  bounded* source report. Strict GUI triage validates every allowlisted
  mode/parameter/handling/count; rejects duplicates, cross-status
  conflicts, impossible line accounting and injected identifiers.
  Expose checked `j2534_connect_mode_evidence` in redacted triage.
  Historical window JSON without mode evidence remains readable.
- Eight offline synthetic regressions: standard CAN 500k, vendor
  modes/Volvo flags, SET_CONFIG applied/no-op, old report compatibility,
  private field injection, bad Connect counts/statuses, SET_CONFIG
  contradictions and exclusion of historical pre-Begin lines.
- **Integration gate:** focused PR must merge to `development`;
  verify a *new* automatic owner-only VMware CI run on the exact merged
  SHA. No device C DLL, CAN RX/TX, fixture or ECU programming changed.
- P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  still requires real, isolated read-only GUI SectorV evidence of
  virtual PE32 adapter selection, request/response B9FB, displayed
  VIN and ECU list. A Connect status is never OEM VIN/ECU proof.
  Keep `main` unchanged and do not publish builds or releases.

---

## P0: Windows CI environment-specific provider expectation (2026-11-09)

- [PR #262](https://github.com/vorlocsev/virtualcar/pull/262) merged to
  `development` `20c2bdcc65147d33a4c81ae4ea945d50cfbcee93`.
  Automatic [VMware #42630169613](https://github.com/vorlocsev/virtualcar/actions/runs/42630169613)
  **FAILED** at the Python step: 565 tests, one skipped, one failure,
  Windows-only `test_16_finish_surfaces_safe_action_without_private_log_content`.
  All 7 newly added general synthetic action tests passed.
- Reason: test asserted that Windows guest has no canonical x86 J2534
  provider, thus expected `obtain_provider_endpoint_evidence`. On the
  configured CI runner a provider exists with stable endpoints, so
  triage correctly chose `verify_j2534_provider_and_connect` for unknown
  GUI connection state. Runtime safe action output behaved correctly.
- Narrow follow-up accepts either correctly prioritized category based on
  actual Windows provider availability; still asserts redacted fixed
  instruction, console output, no private paths and no VIN/ECU acceptance.
  Production source remains unchanged.
- **Gate:** merge test-only PR to `development` and verify fresh automatic
  Windows VMware CI on the exact merged SHA. Never count #42630169613
  as a passing run.
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) remains
  unresolved without true operator-observed isolated read-only SectorV
  GUI selection, B9FB/VIN and ECU list. No `main` merge or release.

---

## P0: actionable read-only next action after GUI Finish (2026-11-09)

- Exact verified baseline `development`: `4bc5d364f4e2b8e82b55cf01e1c63d926764e4a8`;
  owner-only automatic [VMware #42628637308](https://github.com/vorlocsev/virtualcar/actions/runs/42628637308)
  **SUCCESS**, 557 Python (556 passed, one optional skip), 30/30 CI steps.
- Real bottleneck: `audit_sectorv_ui_window_triage.py` already selects
  `first_next_gate`, but the operator `Finish` PowerShell helper only
  printed a generic success-to-save message. The real next evidence check
  remained buried behind a machine code in `p0-triage.redacted.json`.
- Focused improvement: map each of the **12** known gate codes to a
  hard-coded Russian, read-only `first_next_action_ru` in the triage
  output. The PowerShell wrapper reads only the just-written **redacted**
  JSON and displays the safe next action after `Finish`. No
  raw source files, VIN, paths, hashes, channel, PID, or logs are
  interpolated. Suggestions never claim OEM ECU/VIN acceptance.
- Eight groups: 7 synthetic gate-action/priority/privacy checks and one
  Windows-only PowerShell `Finish` integration check. Existing GUI
  provenance, next-gate logic, output exclusivity, optional module
  evidence and C/J2534 behavior remain unchanged.
- **Integration gate:** focused PR to `development`; automatic VMware
  validation must pass on the exact new merged commit SHA. The previous
  green CI does not attest this change.
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) remains
  open until real isolated read-only SectorV GUI observation in the
  operator's Windows guest confirms DLL binding, B9FB/VIN and ECU
  display. No `main` merge, physical adapter use or release.

---

## P0: prevent D2 generation merging across channel reuse (2026-11-09)

- Starting exact verified `development` `12b408737dfcf2a8c485e03e248efeed4d1fd01a`,
  [automatic VMware #42627094581](https://github.com/vorlocsev/virtualcar/actions/runs/42627094581)
  **SUCCESS**, 549 Python tests (548 passed, one skipped), 30/30 CI steps.
- Source-reviewed C `PassThruDisconnect` emits a 4-byte
  `PassThruDisconnect channel (BE)` followed by a bare
  `PassThruDisconnect`; a later Connect may reuse the same 1-based
  channel and reset D2 generation to 1 without calling Open/Close.
  The current `_native_d2_delivery_tags` grouping uses PID/device
  session/channel/generation, so the two channel lifetimes could
  incorrectly concatenate into one complete 13-frame B9FB series.
- Focused fix: maintain per-channel lifetime epoch for each PID/device
  session, increment as soon as a valid disconnect-channel metadata
  record appears, even if final bare event is truncated. A bare
  unscoped disconnect or malformed channel metadata conservatively
  splits all generations. Parallel channels and different PIDs remain
  independent. These epochs remain private; no raw identifiers in
  redacted output. Native C emitter, J2534 TX/RX and fixtures unchanged.
- Eight new offline synthetic regressions: same-channel reconnect
  generation reset, unrelated channel disconnect, parallel channels,
  metadata-only partial disconnect, malformed channel metadata, missing
  metadata, unrelated PID, and Open/Close device boundary.
- **Gate:** submit focused PR to `development`, then verify automatic
  owner-only VMware CI on the exact merged SHA. A green previous CI
  does not validate this new change.
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) still
  awaits a genuine isolated read-only SectorV GUI attempt in the user's
  Windows VMware guest, with actual adapter selection, B9FB, VIN and
  ECU observations. Do not claim OEM ECU acceptance, physical adapter
  testing, `main` merge or a release.

---

## P0: bounded Begin/Finish D2 generation evidence (2026-11-09)

- Starting exact verified `development`: `e87b70a585f87ef315183976543d55a38886bf7f`;
  owner-only automatic [VMware #42625017295](https://github.com/vorlocsev/virtualcar/actions/runs/42625017295)
  **SUCCESS**, 541 Python tests (540 passed, one optional skipped), 30/30 workflow steps.
- The D2 generation auditor added via #259 had categorical generation/frame evidence
  only in full-file `audit_j2534_discovery.py` output. The actual operator
  `Begin` / `Finish` pipeline omitted it from its bounded
  `p0-window.redacted.json` and derived `p0-triage.redacted.json`.
- Focused integration: `audit_sectorv_fresh_window.summarize` now carries
  `native_d2_delivery_tags` directly from the already-bounded J2534 lines
  into `discovery`. The strict GUI-triage parser validates exact allowed
  fields and conservation of record/group counts, prohibits unsupported OEM
  or client acceptance claims, and emits a small separate
  `native_d2_generation_evidence` category. Old v2 window JSON without
  the field remains readable but does not imply those checks happened.
- Eight synthetic groups cover valid full B9FB in the bounded report,
  missing/duplicate markers, old window compatibility, injected private
  fields, spoofed provenance, inconsistent/impossible counts, historical
  prefix exclusion, and full `collector begin -> append -> finish` privacy.
- **Gate:** merge a focused PR to `development`, inspect the automatically
  triggered full VMware CI for the exact resulting commit SHA, and fix any
  actual failures. No read/write J2534 behavior, fixtures or OEM data changed.
  P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) still needs
  genuine, isolated, read-only SectorV GUI operator observation of the virtual
  x86 provider, B9FB, VIN display and ECU list; synthetic test counts are not
  that proof. No merge to `main`, public release or physical J2534 test.

---

## P0: native emitted D2 frame-generation evidence (2026-11-09)

- Starting exact verified baseline: `development`
  `789fe871e9150e1e3874c70a5e4248244681c8db`, automatic owner-only
  [VMware CI #42622822763](https://github.com/vorlocsev/virtualcar/actions/runs/42622822763)
  **SUCCESS**, Python 533 (532 passed, one optional skipped), 30/30 steps.
- Native C `PassThruReadMsgs` already emits `P2 D2 delivered
  channel/generation/frame/rx-us/delivery-us (BE)` for queued, delivered
  emulator D2 frames. Existing transaction reports classified transport
  without exposing these generation/frame provenance checks.
- Focused `audit_j2534_discovery.py` enhancement appends a categorical
  `native_d2_delivery_tags` section: exact fresh preceding J2534 RX context
  and delivery, same channel and CAN, valid generation/frame number,
  group sequence 1..N, and known 13-frame B9FB `8F…4F` **control bytes only**.
  No raw PID, VIN, generation, CAN ID, payload, timestamps or input path
  is exported. No C emulator TX/RX/fixture alteration.
- Eight synthetic checks cover valid 13-frame group, missing/duplicate or
  reordered frames, malformed/orphan tags, mismatched routes/statuses,
  PID isolation, generation/channel/reconnect boundaries and redaction.
- **Integration gate:** PR must merge to `development`; verify the new
  automatic exact-merged-SHA VMware CI before claiming the tests passed.
  Native queue metadata does NOT independently verify SectorV GUI parsing,
  physical ECU, genuine XC90 V8 MY2009 identity or cross-log timing.
  [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) stays open
  for an actual read-only operator-observed isolated Windows guest run.
  No `main` merge, published binaries or real J2534 tests.

---

## P0: OBD test must accept noncanonical TX label rejection (2026-11-09)

- Prior [PR #257](https://github.com/vorlocsev/virtualcar/pull/257)
  merged as `0a487a23b2b4e00443c8a4892262a53bd58123fe`.
  Automatic [VMware CI #42622499271](https://github.com/vorlocsev/virtualcar/actions/runs/42622499271)
  **FAILED**, Python 533 tests, one error, at the *next* unconditional
  `records(fake + reply())[0]` assertion of the same OBD regression.
- Source finding: `Client said TX (app request)` is not a canonical native
  TX record. It interrupts the adjacent TX metadata and is rejected with
  `interrupted_native_tx_context` and `native_tx_without_fresh_context`.
  The correct outcome is **zero** transactions, not a delivered/unverified
  synthetic transaction.
- Test-only follow-up asserts empty transactions and exact redacted parse
  error counts, without modifying the C J2534 emulator, Python analyzer or
  read-only policy. Verify the complete Python suite and downstream x86/x64,
  Go and .NET gates on the **exact new merged development SHA**.
- P0 Issue #4 still needs real isolated VMware SectorV GUI evidence to
  verify DLL loading, B9FB, VIN and ECU list; no such claim is made here.
  `main` and releases remain untouched.

---

## P0: CI compatibility fix for strict native TX provenance (2026-11-09)

- Previous P0 source fix merged via [PR #256](https://github.com/vorlocsev/virtualcar/pull/256)
  to `development` `358ccec3448515977ac7f0e4bc26c65ae43c150e`.
  Its exact-SHA [automatic VMware #42622057648](https://github.com/vorlocsev/virtualcar/actions/runs/42622057648)
  **FAILED** in the Python suite: 533 tests, 1 error in
  `test_audit_obd_observation.py::test_06_event_markers_privacy_malformed_and_no_filter_guess`.
  All 8 new scoped native TX regressions themselves passed.
- Root cause: the old test accessed `records(damaged)[0]` for a malformed
  `TX context`; the new fail-closed guard correctly rejects its orphaned
  TX, yielding *zero* transactions and a parse error. This was a stale test
  assertion, not an ECU transport failure.
- Narrow follow-up adjusts the OBD test to verify no `delivered` events,
  an empty transaction list for that malformed native context, and exact
  `malformed_context` / `native_tx_without_fresh_context` counters.
  No source behavior is weakened, and no profile or DLL is changed.
- **Integration gate:** focused regression PR must merge into
  `development`; automatic owner-only VMware must then complete
  successfully on the **exact new merged SHA** before this stage is green.
  Next functional blocker remains [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):
  genuine read-only SectorV GUI/registered x86 DLL/VIN/ECU evidence from
  isolated user-operated VMware. No `main` merge or releases.

---

## P0: preserve native TX context adjacency and strict native RX metadata (2026-11-09)

- Starting exact baseline: `development` `da88bbf110b2df447a8af9ca0b1e8e894c54090b`,
  [VMware CI #42620401203](https://github.com/vorlocsev/virtualcar/actions/runs/42620401203)
  **SUCCESS**, 525 Python tests, all 30 steps.
- Source-level defect in `emulator/tools/audit_j2534_discovery.py`:
  native `TX context channel/protocol/flags/baud/time-us (BE)` remained
  available across unrelated lines. A later orphan `TX (app request)`
  could be assigned a stale J2534 channel/baud and counted as a GUI-origin
  D2 B9FB request. That does not establish actual client behavior.
- Focused fix: expire TX context on interposed same-PID text, recognize
  malformed native TX metadata as an attribution failure, require new TX
  context after native scoped records have begun, and validate both TX/RX
  20-byte native metadata format strictly. Preserve historical context-free
  logs with unknown routing; keep periodic TX separate.
- Eight synthetic regressions: valid scoped B9FB, interruption,
  malformed TX context, orphaned request cannot supersede an active
  request, fresh-context recovery, context-free compatibility,
  concurrent-channel isolation, and strict source/PID privacy.
- **CI gate:** verify focused PR merges to `development` and only then
  inspect the newly triggered automatic VMware run on the exact resulting
  merged SHA. A source edit/queued CI is never a passed test.
- **Still blocked on real evidence:** one isolated, human-observed,
  read-only SectorV Windows VMware GUI run with fresh J2534/backend
  windows and UI observations. No A3/A6/B9F0 fabricated positives,
  OEM VIN/ECU success claim, physical device test, `main` merge or release.
  Continue [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4).

---

## P0: native RX context must immediately precede delivered frame (2026-11-09)

- Verified baseline: `development` `d3069b83e326db0b04f11068110afbad248d832d`,
  exact-SHA [automatic VMware #42619097319](https://github.com/vorlocsev/virtualcar/actions/runs/42619097319)
  **SUCCESS**, 517 Python tests, 30/30 CI steps. This remains synthetic/offline
  validation, not real SectorV GUI or MY2009 VIN acceptance.
- Source finding: native `PassThruReadMsgs` emits a 20-byte `RX context`
  and the delivered frame in adjacent text-log records. The evidence
  analyzer previously retained old `rxctx` across an unrelated same-PID
  line and could apply stale channel/protocol/baud/RxStatus to a later
  orphaned native RX, falsely promoting D2 to `delivered`.
- Narrow change: once a native RX context has been seen for this PID/session,
  each native delivery needs a fresh immediately adjacent valid context.
  Intervening or malformed metadata is counted but cannot be attributed.
  Context-free historical logs remain backward-compatible, with unknown
  metadata; unrelated PID lines do not interrupt this PID's context.
- Eight synthetic Python groups verify correct 13-frame transport, same-PID
  interruption, malformed metadata, one-time use, recovery with new context,
  legacy records, parallel channel isolation and privacy/PID isolation.
- **Integration gate:** PR merge to `development` and automatic owner-only
  VMware CI success on the exact merged SHA are required before calling the
  change verified. [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  still requires a *genuine* read-only SectorV GUI session in the user's
  isolated Windows guest to observe DLL binding, B9FB, VIN and ECU list.
  No emulated ECU positives, `main` merge, new binaries or release.

---

## P0: stage Module constrained to active operator window (2026-11-09)

- Verified starting baseline: `development` `395d3901954a380db64920a0af11ef6680ead5db`,
  exact-SHA [automatic VMware #42615432355](https://github.com/vorlocsev/virtualcar/actions/runs/42615432355)
  **SUCCESS**, 510 Python tests, 30/30 workflow steps. No genuine SectorV GUI run.
- Focused safety correction in `emulator/tools/invoke_sectorv_operator.ps1`:
  `Module` now requires the actual private `Begin` manifest to exist, and
  refuses invocation after either `Finish` report is present. A pre-created
  folder or a belated process/module observation cannot be presented as
  evidence belonging to an active two-phase GUI collection window.
  Existing exclusive snapshot writes remain unchanged.
- Seven additional Windows-only synthetic/integration regression groups
  cover missing baseline, two completed/partial report states, a valid active
  read-only module snapshot + redacted finish, repeated snapshot refusal, and
  explicit hardware-isolation flags. They do not launch SectorV or send CAN.
- **Integration gate:** confirm PR is merged into `development`, then inspect
  exact merged SHA automatic owner-only VMware CI before claiming these new
  tests verified. User's actual isolated Windows guest still needs one genuine
  read-only SectorV GUI session for J2534 DLL binding, B9FB, VIN and ECU list.
  [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) remains OPEN.
  No fabricated A3/A6/B9F0, main merge, release or physical J2534 testing.

---

## CURRENT P0: guided guest operator collection (2026-11-09)

- **Starting verified baseline:** `development` `8816fff7ca2de24e6e0f819c8b6370fbeae8f656`,
  [automatic VMware CI #42613201275](https://github.com/vorlocsev/virtualcar/actions/runs/42613201275) **SUCCESS**,
  502 Python tests, 30/30 workflow steps. The run did **not** launch real SectorV GUI.
- The existing read-only P0 operator collector required two long Python commands with six
  GUI categories; this is an error-prone human gate before genuine evidence can be gathered.
- New `emulator/tools/invoke_sectorv_operator.ps1` wraps `Begin`, optional passive `Module`,
  and `Finish`. Default Windows log paths and explicit prompts minimize typing;
  unknown is preserved when not observed. The switch `-SingleRunConfirmed` is optional
  and never treated as independent proof. Python tools and private manifest remain
  the source of truth; the wrapper cannot start SectorV, load J2534, send CAN, or
  record VIN/payload. It is bundled in the closed-allowlist local VMware LAB ZIP.
- Eight Windows-only synthetic integration regressions check complete begin/finish,
  missing isolation flags, replay, incomplete choices, path replacement, invalid GUI
  states, unknown/unpaired default and private error redaction. The Windows CI must
  run these on the exact merged `development` SHA before claiming success.
- **Next P0 gate:** one genuinely operator-observed, isolated, read-only SectorV GUI
  session on the user's Windows VMware guest using the latest matching tested x86 DLL.
  [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) remains OPEN;
  J2534 delivered is not accepted VIN/ECUs. No invented CEM A3/A6/B9F0,
  `main` merge or binary release.

---


## P0: reject contradictory SectorV GUI triage counters (2026-11-09)

- Starting verified `development`: `819a356eafcb1514c323b6f1a1a206b8f9d7a5eb`,
  exact-SHA owner-only [VMware CI #42611032516](https://github.com/vorlocsev/virtualcar/actions/runs/42611032516)
  **SUCCESS**, all 30 workflow steps. This is test/packaging evidence, NOT real SectorV GUI acceptance.
- A bounded redacted report could previously satisfy individual J2534/coverage counter bounds
  while violating cross-category totals: one TX counted as both D2 and P3, overlapping
  known CAN/500k and unknown metadata, service statuses conflicting with discovery totals,
  or the same backend request attributed to multiple trusted probes.
- Focused `audit_sectorv_ui_window_triage.py` correction rejects these impossible
  aggregates before generating a GUI decision. It does not change TX/RX, CEM answers,
  VIN, J2534 DLL code or the stored private logs. Eight synthetic checks include
  contradictory aggregate cases, a valid mixed D2/P3/unattributed report, and CLI
  rejection with no unredacted output. The source change is not a VMware GUI trial.
- **Next integration gate:** verify this focused PR is merged to `development`,
  then obtain the automatic owner-only VMware CI result for its **exact merged SHA**
  before claiming the new checks passed.
- [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4) remains OPEN until
  a real isolated read-only SectorV GUI session in the user's Windows VMware guest
  supplies genuine fresh log/UI evidence for DLL loading, CEM B9FB, VIN and ECUs.
  Do not infer OEM acceptance from synthetic reports, invent A3/A6/B9F0,
  change `main`, merge draft PR #2, or publish a binary release.

---


## P0: harden B9 classic CAN receive evidence (2026-11-09)

- **Verified starting baseline:** `development`
  `7e30fdbee46c04a726e2e344aa880ccdca6f7fe5`,
  exact-SHA [VMware CI #42587631278](https://github.com/vorlocsev/virtualcar/actions/runs/42587631278)
  **SUCCESS**, 485 Python tests, 30/30 workflow steps.
- **Source-level evidence gap:** `emulator/tools/audit_j2534_discovery.py`
  could report B9 D2 `delivered` after a **one-byte 0x4F** terminal or
  other truncated/oversized CAN RX, because it validated D2 sequence
  headers without the C emulator's eight-byte frame requirement.
  It could also credit contradictory RX protocol, baud or J2534
  TX/START_OF_MESSAGE indication as ECU response evidence.
- **Focused guard:** for D2 B9 on classic CAN, reject any RX payload
  length other than exactly 8 as
  `partial_rx/d2_classic_can_rx_size_invalid`; conflicting
  protocol/baud and TX/START_OF_MESSAGE flags are counted as
  off-route instead of contributing to B9 frames. Explicit D2
  request metadata declaring non-CAN transport is unverified.
  Legacy logs with unknown metadata remain unknown rather than
  silently inventing bus settings. A prior correct sequence cannot
  override an invalid-length frame.
- Eight synthetic Python discovery tests and one bounded
  `audit_sectorv_fresh_window` propagation test cover short and
  oversized payloads, protocol/baud mismatches, J2534 indications,
  wrong request transport, independent channels and privacy.
  **This change still needs successful exact-merged-SHA owner-only
  VMware CI before declaring it verified.**
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  remains blocked on a **genuine** isolated SectorV GUI run in the
  user's guest Windows VMware: registered/loaded x86 J2534 DLL,
  actual B9FB RX, VIN display and ECU list. Neither the synthetic
  test nor read-only byte checks prove OEM XC90 V8 MY2009 acceptance.
  No `main` merge, release, physical J2534, PIN, SecurityAccess,
  ECU writes or fabricated CEM A3/A6/B9F0 responses.

---

## P0: prevent false complete 13-frame D2 text-audit evidence (2026-11-09)

- Verified starting `development`: `dc0a1f32b8270229860f6f39eb50187dd3b351a1`,
  owner-only [VMware CI #42586353215](https://github.com/vorlocsev/virtualcar/actions/runs/42586353215)
  **SUCCESS**: 477 Python tests, 30/30 workflow steps.
- The standalone `audit_j2534_discovery.py` accepted **any**
  `0x48`–`0x4F` terminal as delivered even on a 13-frame
  `0x08`-series D2 trace. Native C's `validate_d2_fixture`
  already rejects the published 13-frame example unless its final
  marker is `0x4F`. The audit now makes the same conservative
  check for the **13th frame**; a shortened final marker is
  `partial_rx/d2_13frame_final_marker_mismatch`, never
  `delivered`. Shorter exchanges and `0x10`-series exchanges
  remain compatible. No RX bytes are changed and no OEM content is
  inferred.
- Eight new synthetic Python test groups cover valid vs wrong
  final byte, several invalid terminals, target/opcode provenance,
  periodic-origin D2, unaffected `0x10` series, shorter replies,
  missing terminal and independent channels/redaction. The
  operator guide documents that a correct `0x4F` checks
  transport framing only, not XC90 V8 MY2009 identity.
- **Check exact squash-merged SHA and automatic owner-only VMware
  CI before claiming this PR verified.** Remains [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):
  real GUI on the user's isolated VMware Windows guest has
  **not** confirmed loaded J2534 DLL, actual B9FB, VIN or ECU list.
  Do not fabricate missing CEM A3/A6/B9F0, publish releases or
  merge `main`.

---

## CURRENT P0: periodic text-log provenance and SectorV report parity (2026-11-09)

- **Verified baseline** before this change: `development`
  `6b3771c50bceab46574add4cc7aacc2105027768`;
  exact-SHA [VMware #42584831833](https://github.com/vorlocsev/virtualcar/actions/runs/42584831833)
  **SUCCESS**, 467 Python tests and 30/30 workflow steps.
- Source-level gap: native `pump_periodic` now generates backend
  request IDs, but the J2534 text audit only recognized
  `TX (app request)`, not `J2534 periodic TX (read-only simulator)`.
  The bounded GUI evidence chain therefore undercounted B9FB/A3/A6
  executed via periodic schedules relative to backend probe totals.
- Focused fix: native J2534 text log now emits a **20-byte periodic
  channel/protocol/flags/baud/time context**, distinct from direct GUI
  writes. `audit_j2534_discovery.py` requires a valid immediately adjacent
  context and labels each transaction `request_origin=direct_write` or
  `periodic_scheduler`; no missing-context guessing, oversized classic
  CAN, ISO15765 D2 crossover, CAN Flow Control synthetic request, or
  private data reproduction. The bounded fresh-window summary counts
  both sources while retaining
  `cross_log_transaction_attribution=not_established` and
  `client_vehicle_identity_accepted=not_verified`.
  Eight Python synthetic discovery checks, two pipeline checks and
  native C marker guard were added.
- **This focused PR needs exact merged SHA owner-only VMware CI**
  before declaring it verified. Preserve
  [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):
  genuine SectorV GUI in user's isolated Windows VMware guest has not
  yet been observed reading B9FB, accepting VIN or listing actual ECUs.
  No fabricated CEM response, physical J2534 validation, PIN/coding,
  new binary release or `main` merge.

---

## CURRENT P0 CHANGE: periodic D2 request evidence needs exact-SHA CI (2026-11-09)

- Source finding: `emulator/src/virtualcar.c` `pump_periodic`
  called `process_request` without assigning a backend request ID,
  while ordinary `PassThruWriteMsgs` did assign one. Periodic read-only
  B9FB/A3/A6 could therefore create unattributed responses and no
  `tx_received`/`probe_classified`/`request_completed` evidence.
- The focused change shares a `begin_tx_evidence` helper across
  immediate and periodic sends, preserves periodic log provenance as
  scheduler-generated (not a fresh user `PassThruWriteMsgs` call),
  and allows the passive P2 observer to see each valid periodic tick.
  Raw CAN ISO-TP Flow Control 0x30 remains an extension of a prior
  response with **no new** diagnostic request ID. Explicit opt-out
  preserves read-only transport behavior without backend JSONL.
- Eight synthetic native C test groups cover recorded B9FB RX,
  unconfigured B9FB silence, unsupported A3 and A6 with no invented
  positives, tester-present, flow-control trace isolation,
  stopped schedule and telemetry-disabled behavior.
- Confirm new merged `development` SHA and owner-only
  `vmware-development-validation.yml` conclusion before declaring
  this change verified. Prior checkpoint
  `4434d175c4b196fb4c7391fa6741438ef62075d0`,
  [VMware #42583626791](https://github.com/vorlocsev/virtualcar/actions/runs/42583626791)
  was SUCCESS with 459/459 Python, 29/29 workflow steps.
- [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  is still blocked on a **real** isolated SectorV GUI in the user's
  VMware guest with actual DLL, B9FB, VIN and ECU-list observation.
  Synthetic CI does not prove client acceptance. Do not change `main`,
  publish binaries, program ECUs or invent CEM A3/A6/B9F0 responses.

---

## CURRENT P0 CHANGE: isolate A3/A6 from stale B9 discovery frames

- This branch fixes the real `emulator/src/virtualcar.c` D2 branch gap:
  recognized CEM A3/A6 probes now supersede any earlier staged/queued
  B9FB/B9F0/B9FC response on the **same** CAN J2534 channel, exactly as
  subsequent B9 reads already did. The shared `supersede_d2_exchange`
  routine retains unrelated RX FIFO and cannot affect other channels.
  It never fabricates positive A3/A6 responses.
- Eight additional **synthetic native tests** cover staged and fully
  queued B9FB, an already delivered first frame, other-channel and
  wrong-CAN-ID isolation, unrelated FIFO, and later B9FB retry.
- **Verify the exact `development` merge SHA and owner-only VMware CI**
  before considering this stage completed. Prior checked baseline
  `b9aad7a0538e0cad55fa989b45dcea19dab04059` had
  [VMware SUCCESS #42582221352](https://github.com/vorlocsev/virtualcar/actions/runs/42582221352)
  (459 Python tests, 29/29 workflow steps).
- Remaining [P0 Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):
  real SectorV GUI still has not been observed using the user's isolated
  VMware guest. Use the reviewed LAB operator procedure and collect the
  bounded CEM request/RX, DLL binding, VIN display and ECU-list categories.
  Do not assert a vehicle accepted a VIN from offline synthetic checks,
  publish releases or merge `main`.

---

## VERIFIED: VMware LAB contains complete SectorV operator evidence tools (2026-11-09)

- **Most recent code PR:** [#241](https://github.com/vorlocsev/virtualcar/pull/241) **MERGED** to `development` at exact SHA
  `d9705104191f40609db2b01e822da7d23fb9e2cf`.
  Owner-only [VMware CI #42581817204](https://github.com/vorlocsev/virtualcar/actions/runs/42581817204)
  **SUCCESS**, **459/459 Python tests**, **29/29 workflow steps**,
  including 10 new packaging/import/root-boundary regressions and
  Windows PowerShell redacted report execution from an extracted ZIP.
- **Concrete P0 operator blocker removed:** `emulator/tools/package_vmware_lab.py`
  had omitted the actual two-phase `SectorV` GUI evidence collector,
  triage, passive module snapshot and its Python/static-PE dependencies.
  All are now in the **closed, local** VMware LAB ZIP allowlist with
  `README_SECTORV_FRESH_WINDOW_RU.md`. Static `BUILDINFO.json` flags
  `two_phase_operator_collector_included=true`, but
  `operator_gui_acceptance_verified=false` and
  `vmware_e2e_verified=false`; the synthetic P2 no-CEM-fixture profile
  is unchanged.
- **Package path fix:** `audit_sectorv_fresh_window.py` recognizes
  both checkout `repo/emulator/tools` and extracted `LAB/tools` layouts.
  Its Python collector and `audit_vmware_sectorv_process.ps1` forbid
  output inside the actual source/LAB subtree but allow independent private
  folders elsewhere, rather than accidentally blocking an entire Windows
  parent drive. Tested from a real *synthetically populated* unpacked ZIP,
  not by launching the genuine SectorV client.
- **Remaining P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):**
  the user/operator must run one **actual** isolated, read-only SectorV
  GUI session on the Windows VMware guest and capture registered DLL
  loaded-module category, bounded B9FB TX/RX, VIN display and ECU list
  using the bundled two-phase tools. The CI runner does not establish
  real GUI client acceptance, OEM XC90 V8 MY2009 identity or physical
  J2534 behavior. Do not fabricate A3/A6/B9F0 responses, publish a
  release, or merge `main`.

---

## VERIFIED: J2534 filter CAN IDs bounded to 29 bits (2026-11-09)

- **Newest native code:** [PR #239](https://github.com/vorlocsev/virtualcar/pull/239) merged into `development`, exact SHA
  `6d0189747853b152b5116d085444bac3bc40661f`.
  [Owner-only VMware CI #42579904134](https://github.com/vorlocsev/virtualcar/actions/runs/42579904134)
  **SUCCESS**, 449/449 Python tests, 29/29 workflow steps,
  native C `PASS J2534 filters: physical CAN ID bounds, full-width masks and ISO FC`.
- **Defect corrected:** `emulator/src/virtualcar.c`
  `PassThruStartMsgFilter` accepted 30/32-bit physical CAN IDs in
  filter `pattern` and supplied `flow` despite earlier TX/periodic
  checks enforcing the 29-bit wire maximum. These values are now
  rejected before allocating a filter or writing filter evidence,
  without restricting the legitimate `0xFFFFFFFF` bit **mask**.
  Eight native regression groups cover strict/relaxed CAN, ISO15765 FC,
  29-bit limits, valid UDS F190, filter-slot/id isolation.
- **Still P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):**
  read-only SectorV GUI acceptance on the user's **actual** VMware
  guest remains unverified. The automatic CI runner is not the user's
  interactive client session. Run the existing
  [two-phase operator guide](emulator/README_SECTORV_FRESH_WINDOW_RU.md)
  to collect bounded J2534/backend + module snapshot and actual six
  GUI categories. Do not invent real MY2009 XC90 V8 CEM B9FB, VIN or
  ECU identity, merge to `main` or publish releases.

---

## VERIFIED: P0 operator log-path identity across begin/finish (2026-11-09)

- **Latest code commit `development`:** `43138d2ecf408fc32ebd214f37586697bdcea450`,
  [PR #237](https://github.com/vorlocsev/virtualcar/pull/237) **MERGED**,
  exact-SHA owner-only
  [VMware CI #42578608256](https://github.com/vorlocsev/virtualcar/actions/runs/42578608256)
  **SUCCESS**, **449/449 Python tests**, **29/29 workflow steps**.
- **Real bug fixed:** the two-phase `audit_sectorv_operator_session.py`
  previously checked historical log *content* but not the *source path*
  across `begin` and `finish`. Alternate empty logs or identically
  prefixed clones could create a valid-looking but misattributed session
  report. The collector now stores private canonical-path SHA256 bindings
  for both log sources inside its private manifest, verifies them before
  reading windows, rejects forged/swapped source paths, and never exports
  path tokens or raw paths to either redacted report. Existing canonical
  path aliases remain valid. Eight additional synthetic regression
  cases passed. Old pre-fix collector private manifests must not be
  resumed; start a new `begin` for the actual GUI run.
- **P0 still unresolved [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):**
  perform one **real SectorV GUI read-only session** in the user's own
  isolated Windows VMware guest using the
  [operator guide](emulator/README_SECTORV_FRESH_WINDOW_RU.md),
  a passive loaded-DLL snapshot while client GUI is open, then finish
  with the six actually observed GUI categories. Current self-hosted
  VMware CI tests code in a runner service context, not real GUI acceptance.
  No true XC90 V8 MY2009 VIN, ECU list, OEM B9FB or physical adapter
  validation evidenced. Do not fabricate missing A3/A6/B9F0 replies,
  touch `main` or publish a release.

---

## VERIFIED: one-run SectorV GUI operator collection (2026-11-09)

- **Latest code commit:** `168dbe77ec472ecd3cae7d6310876c0548d46b28`,
  [PR #235](https://github.com/vorlocsev/virtualcar/pull/235) **MERGED**
  to `development`. Owner-only exact-SHA
  [VMware #42576837517](https://github.com/vorlocsev/virtualcar/actions/runs/42576837517)
  **SUCCESS**: **441/441 Python tests**, **29/29 CI steps**, new
  10/10 operator-collector safety checks, native C J2534 regression,
  x86/x64 builds, .NET and IPC checks.
- **New code:** `emulator/tools/audit_sectorv_operator_session.py` is a
  Python two-phase **operator-only** collector. `begin` exclusively creates
  a local private baseline of the J2534/backend logs and Registry32 provider.
  **After** a separate, genuine read-only GUI run, `finish` requires explicit
  operator assertions for isolated VM, disconnected physical J2534,
  plus six allowlisted, manually observed GUI categories; an optional
  separately captured redacted DLL module snapshot is accepted.
  Existing bounded-prefix, schema/provenance, redaction and GUI triage
  validators are reused. Two new redacted reports result; raw logs, hashes,
  VIN and source paths are never exported. The collector never starts
  SectorV, changes the system or creates ECU traffic. See
  [operator guide](emulator/README_SECTORV_FRESH_WINDOW_RU.md).
- **P0 still unresolved:** [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  requires a **real authorized SectorV GUI session on the user's own
  Windows VMware guest**, not a service-session CI runner. During it,
  verify the observed selected J2534 DLL, B9FB read-only request and RX
  categories, and GUI VIN and ECU-list observations. No real GUI evidence
  has yet been collected. Do not claim successful XC90 V8 MY2009 OEM VIN,
  ECU identity, VIDA compatibility or physical adapter behavior from
  synthetic CI. No new releases or `main` merge.

---

## VERIFIED: periodic J2534 transport guard and three-source SectorV triage (2026-11-09)

- **Latest native change:** [PR #233](https://github.com/vorlocsev/virtualcar/pull/233),
  squash merged as `da5155ee2550738267ea548678fecaedd8a3fdaa`.
  Exact-SHA owner-only
  [VMware #42574500120](https://github.com/vorlocsev/virtualcar/actions/runs/42574500120)
  **SUCCESS**, **431/431 Python tests**, **29/29 workflow steps** and
  the new native C `PASS J2534 periodic TX: shared protocol, CAN DLC/ID,
  ISO and valid repeat` check. The actual `emulator/src/virtualcar.c`
  now shares side-effect-free `validate_tx_message` across immediate
  `PassThruWriteMsgs` and `PassThruStartPeriodicMsg`, closing the
  previous bypass for protocol mismatch, >8-byte classic CAN,
  30/32-bit CAN IDs and strict ISO15765 extended-address requests.
  Invalid schedules create no periodic slot or ID. Ordinary valid
  tester-present repeating RX remains tested. This is offline only.
- **Earlier GUI diagnostic feature:** [PR #232](https://github.com/vorlocsev/virtualcar/pull/232)
  merged as `65677f363de7906d6b39f8f58764c129cd826dd6`;
  exact-SHA [VMware #42573617336](https://github.com/vorlocsev/virtualcar/actions/runs/42573617336)
  **SUCCESS**, **431/431 Python tests** and **29/29 CI steps**.
  `emulator/tools/audit_sectorv_ui_window_triage.py` accepts an
  **optional third redacted operator module snapshot** in addition
  to the bounded J2534/backend summary and curated GUI states.
  Strict schema and private-data checks do not promote DLL snapshot
  or operator assertions into OEM VIN/ECU acceptance.
- **Unresolved [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):**
  a genuine SectorV GUI session on the **user's actual isolated
  VMware Windows guest** is still unperformed; the CI runner is a
  different, non-interactive observation scope. The user should
  use [operator instructions](emulator/README_SECTORV_FRESH_WINDOW_RU.md)
  for one read-only run, registered x86 DLL snapshot while GUI open,
  bounded log window, curated GUI status and optionally three-source
  triage. Do not invent CEM replies, publish binaries or claim
  real VIN/ECU success. No modification to `main`.

---

## ACTIVE: P0 genuine SectorV GUI J2534 binding gate (2026-11-09)

- **Latest feature `development` commit:**
  `b3d85ad4c5c665ddaa0aa737d805baa220591c87` (merged
  [PR #230](https://github.com/vorlocsev/virtualcar/pull/230)).
  Its owner-only, exact-SHA
  [VMware CI #42572280068](https://github.com/vorlocsev/virtualcar/actions/runs/42572280068)
  **SUCCESS**: **423/423 Python tests**, **29/29 workflow steps**,
  PowerShell **9/9 existing + 8/8 new** synthetic process-binding /
  local DLL-comparison tests, native C J2534 and x86/x64/.NET/Host checks.
- **New real operator tool, not a GUI test:** run
  `emulator/tools/audit_vmware_sectorv_process.ps1 -OperatorSession`
  **inside the target guest while genuine SectorV is running**.
  It passively lists name-matched process modules and optionally compares
  the registered Registry32 J2534 DLL with an operator-provided **reference**
  using `-ReferenceDll`; never assumes that reference was CI-built.
  Optional `-OutputFile` exclusively creates a new redacted JSON outside
  source tree. Exact byte equivalence is point-in-time only and does not
  prove genuine SectorV identity, a loaded DLL's actual calls, or VIN/ECU
  acceptance. See
  [VM guest instructions](emulator/README_SECTORV_FRESH_WINDOW_RU.md).
- **P0 blocker remains open [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):**
  CI-runner's Registry32 provider is x86 and has all required named exports,
  but again reported `binary_comparison=different_bytes`,
  `executable_sections=different_bytes` and
  `client_not_observed_in_runner_context` in #42572280068. This is
  **not evidence of a faulty DLL nor the user's GUI guest state**.
  Next concrete step: one permitted, isolated genuine SectorV GUI run
  on the Windows guest, snapshot its loaded registered DLL while open,
  then collect bounded redacted J2534 + backend and operator GUI categories.
  No physical J2534, VIN/coding/PIN/security, made-up CEM fixtures or release.

---

## PRIOR VERIFIED: P0 native J2534 + B9FB transport boundary (2026-11-09)

- **Latest code commit on `development`:**
  `f59fd7a4b5edd40af2fab856a485382882787c22`,
  [PR #228](https://github.com/vorlocsev/virtualcar/pull/228) **MERGED**.
  Exact-SHA [VMware CI #42570483619](https://github.com/vorlocsev/virtualcar/actions/runs/42570483619)
  **SUCCESS**, 29/29 workflow steps, **423/423 Python tests**,
  new native C eight-group D2 retry/supersession checks, x86/x64,
  .NET and synthetic IPC/Host checks. When a recognized CB xx B9
  F0/FB/FC read arrives, the same-channel old staged/queued D2 response
  is cancelled **before** fixture lookup, even if the next target/opcode
  has no recorded reply. Other CAN RX and channels remain unaffected.
  No fabricated positive CEM response or real GUI identity validation.
- **Earlier B9FB validation:** the native `validate_d2_fixture` and Python
  `import_p2_trace.validate_response` now require the terminal `4F`
  for the *published 13-frame, 08-series D2 example*, matching the
  existing Go `p2audit` check. Earlier permissive `48..4E` endings
  could be misclassified as complete transport. Other lengths and
  10-series subforms retain generic validation; this rule is NOT a
  general OEM B9FB schema. New synthetic tests reject corrupted import
  before writing INI and never export VIN or private capture content.
  This change is [PR #226](https://github.com/vorlocsev/virtualcar/pull/226),
  merged as `747261169c443c1e69928ffc2ad0baa34d3319c5`, verified by
  [VMware CI #42569321824](https://github.com/vorlocsev/virtualcar/actions/runs/42569321824)
  **SUCCESS** (423 Python tests, 29/29 workflow steps).
- **Preceding native transport changes, already verified:**
  [PR #225](https://github.com/vorlocsev/virtualcar/pull/225)
  `3cf3a69e200d977ce8b3603f7ed8037e4bd50ba5`
  [VMware #42568202704](https://github.com/vorlocsev/virtualcar/actions/runs/42568202704)
  **SUCCESS** (419 Python, 29/29 steps): J2534 TX CAN ID must fit 29 bits.
  [PR #222](https://github.com/vorlocsev/virtualcar/pull/222)
  added CAN/ISO15765 ProtocolID and classic CAN DLC write guards;
  [PRs #223–224](https://github.com/vorlocsev/virtualcar/pull/224)
  repaired old synthetic tests under the new guards; verified
  [VMware #42567553908](https://github.com/vorlocsev/virtualcar/actions/runs/42567553908)
  on `f50876de93757845bddd8d5be2c2ba13142bb249`, **SUCCESS**.
  [PR #221](https://github.com/vorlocsev/virtualcar/pull/221)
  rejects zero CAN speed on Connect/SET_CONFIG atomically.
  [PR #220](https://github.com/vorlocsev/virtualcar/pull/220)
  verifies synthetic baseline → bounded J2534 window → redacted GUI triage.
- **Unresolved highest-priority [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):**
  run **one truly isolated and authorized SectorV GUI session on the
  user's Windows VMware guest**, with the selected virtual J2534
  provider and no physical adapter. Use
  [fresh-window operator guide](emulator/README_SECTORV_FRESH_WINDOW_RU.md)
  to capture redacted connection, B9FB 0x40/0x50 transport and
  the GUI's actual VIN and ECU-list categories. Runner's synthetic
  Windows CI does not load SectorV GUI, verify original XC90 V8 MY2009
  B9FB or establish client acceptance. Prioritize *actual observed*
  driver loading/transaction and GUI evidence instead of speculative
  fake A3/A6/B9F0/E3 replies.
- Do not publish binaries, merge `main`, copy raw VIN/INI/log/DLL or
  claim physical J2534/VIDA/SectorV identity acceptance.
  The dated VIDA SQL GetScript work below is a historical,
  independently still-unverified research track.

---

## HISTORICAL: VIDA GetScript any-schema catalog visibility (2026-11-07)

- [PR #166](https://github.com/vorlocsev/virtualcar/pull/166)
  **MERGED** as `21d36b93e49dfb5254177b401b449a0c9493505f`.
  Exact-feature owner-only
  [VMware #42400692068](https://github.com/vorlocsev/virtualcar/actions/runs/42400692068)
  **SUCCESS** with source SHA
  `7d7c03334948e1280746b3a8988bb0175979843e`,
  Python **324**, native x86/x64 CTest **8/8**
  each, C# Host **17/17**, no artifacts.
  Its ASCII shape utility is synthetic-only and
  does not modify actual CEM or J2534 behavior.
- [Draft PR #169](https://github.com/vorlocsev/virtualcar/pull/169)
  carries the all-schema GetScript SQL catalog visibility
  fix with six new source safety checks (expected
  Python **330**, feature VMware unverified).
  Manual trusted source selection was added through
  merged CI-only [PR #170](https://github.com/vorlocsev/virtualcar/pull/170)
  on `main` and [PR #171](https://github.com/vorlocsev/virtualcar/pull/171)
  on `development`. This CI selector is NOT
  a successful feature test; run exact-SHA
  `vmware-development-validation.yml` manually
  before promoting draft.
- **Current unverified source branch**
  `fix/vida-getscript-nondbo-visibility` extends the
  existing read-only Windows catalog tool
  `emulator/scripts/Inspect-VidaGetScriptSchema.ps1`:
  `GetScript` name visibility is now counted
  **across all SQL-visible schemas** while the five
  parameter signatures remain explicitly
  `dbo.GetScript`-only.
  Reports categorical singleton, non-dbo and
  multi-schema ambiguity, never actual schema names.
  A zero count means absent **or hidden from the
  current principal**, not proven missing.
- Six new static source-safety checks extend 8
  catalog tests to 14, expected full Python **330**
  (previous 324 exact-feature verified), but the
  new branch has **NOT YET PASSED** exact-SHA
  Windows VMware/PowerShell or live SQL catalog.
  No SQL call, procedure body, XML, connection
  string, original DLL or VIN is committed.
  Source note:
  [VIDA SQL catalog boundary](docs/research/vida-2015a-getscript-sql-catalog-gate.md).
- Main P0 blocker remains **authorized SQL
  catalog metadata of actual installed 2014D-derived
  offline VIDA 2015A**, selected
  `GetScript(ReadVin=4)` XML, then continuous
  CarCom/J2534/identity/ECU read-only session.
  [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  is open. No manufactured CEM A3/E3/A6,
  VIN, PIN/security access, ECU programming
  or Virtual Car binary releases.
- [Draft PR #143](https://github.com/vorlocsev/virtualcar/pull/143)
  remains independently blocked on its own exact
  source Windows VMware evidence.

---

## HISTORICAL: Original Util.DLL IsValidVIN shape (2026-11-07)

- [PR #163](https://github.com/vorlocsev/virtualcar/pull/163)
  **MERGED** on `development` as
  `70f67039776b3e1ae2ef54d456ed0571ccdde959`.
  Owner-only manual [VMware #42398799888](https://github.com/vorlocsev/virtualcar/actions/runs/42398799888)
  **SUCCESS** on exact feature
  `77ee751f5283b111b7ad9698e7a6303ae23fbf21`,
  Python **316**, CTest Windows x86/x64 **8/8** each,
  C# Host **17/17**, no artifacts. Post-merge
  [#42399043914](https://github.com/vorlocsev/virtualcar/actions/runs/42399043914)
  **SUCCESS** on exact squash SHA.
  JBoss startup log analyzer and source note are merged.
- Important new original owner-provided `Util.DLL`
  was found in Drive folder (previous filename search
  missed it). SHA-256
  `a0ef808188bab12de429fcb4467a9ceadfbfc3747cfb68580664495550ce263d`.
  Static MethodDef `0x06000278`
  `VinValidator.IsValidVIN` requires nonnull,
  `.Length==17` (UTF-16 code units),
  last six decimal digits via `IsValidChassisNbr`
  -> `IsNumeric` with `Regex.Match("\\D")`,
  and one of four two-letter prefixes:
  `YV`, `PN`, `LV`, `LY`. No whole-VIN
  charset/checkdigit validation in this method.
  The `VehicleResolverService.ResolveVin` caller
  was verified independently.
  **9/9 original-source static checks PASS**.
- [Draft PR #166](https://github.com/vorlocsev/virtualcar/pull/166)
  carries the source note and synthetic-only utility.
  Trusted owner-only manual VMware source selector
  was merged via [CI PR #167](https://github.com/vorlocsev/virtualcar/pull/167)
  into main and [CI PR #168](https://github.com/vorlocsev/virtualcar/pull/168)
  into development. Neither of those baseline runs
  validates the **exact PR #166 feature SHA**.
  Run `vmware-development-validation.yml` with
  `source_ref=research/vida-original-vinvalidator-ascii-shape-gate`
  from main, inspect the source commit and Python test count,
  then and only then promote the Draft.
- New standalone **synthetic ASCII-only** shape
  reference `emulator/tools/vida_vin_shape_ascii.py`
  is NOT wired into emulator, VIDA, CEM or J2534.
  Its eight synthetic regression groups pass locally
  **8/8**. Full Python expected **324** after
  previously Windows-verified 316; exact feature
  Windows VMware has **not** been run yet.
  No real VIN, script XML, SQL or proprietary DLL
  committed. See
  [updated resolver note](docs/research/vida-vin-validator-resolver-profile-il.md).
- Primary P0 remains unresolved: selected
  `DiagSwdlRepository.GetScript(ReadVin=4)`
  script XML and a continuous authorized
  2014D-derived offline 2015A J2534/CarCom
  client run for XC90 V8 MY2009. A string
  matching these weak shape rules is **not**
  VIDA vehicle identity/profile acceptance.
  [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  remains OPEN. Do not synthesize A3/E3/A6,
  use PIN/SecurityAccess or programming, or
  publish Virtual Car builds.

---

## HISTORICAL: VIDA JBoss WSL/SQL server startup evidence (2026-11-07)

- Source of truth `development` at the start of this task:
  `b85c73baca72207cb0bdb9182665a6651090e17c`,
  [PR #162](https://github.com/vorlocsev/virtualcar/pull/162)
  **MERGED**, docs-only VIN resolver profile evidence.
  The latest verified post-merge VMware is
  [#42396946803](https://github.com/vorlocsev/virtualcar/actions/runs/42396946803)
  on earlier PR #159 merge SHA
  `0541e8282b481da450f30329421eb13023b12994`.
  No exact Windows CI for this new source branch yet.
- Owner's *private* `server.log` 2026-10-29 is a
  **JBoss/WildFly web server log**, not a .NET VIDA
  `ReadVin`/J2534 log. Bounded local inspection:
  **two** sessions, each reporting VIDA web deployment
  and startup, SQL JDBC product, accessserver/BaseData
  initialization, CarCom datasource binding, VIDA2014D
  installed-base label, and **WSL self-integrity failure**
  during `PreLoginAction`. Zero literal `GetScript`,
  `ReadVin`, `DiagSwdlRepository`, `J2534` in this
  file, which is **not** proof those operations never ran.
  WSL is a separate login/provider problem unless
  real client linkage is established.
- [Draft PR #163](https://github.com/vorlocsev/virtualcar/pull/163)
  adds the bounded JBoss startup source-observer and synthetic
  regressions. Trusted owner-only VMware source selector was
  merged via [CI PR #164](https://github.com/vorlocsev/virtualcar/pull/164)
  on `main` and [CI PR #165](https://github.com/vorlocsev/virtualcar/pull/165)
  on `development`. These CI selectors do **not** prove
  the new feature SHA passed. Manually run the existing
  workflow with `source_ref=feature/vida-jboss-startup-provenance-audit`
  before merging this Draft PR.
- New offline private-log categorizer
  `emulator/tools/audit_vida_server_startup.py`:
  two-session boundary counts, strict whitelist,
  no raw log/user/path/VIN export, exclusive output.
  Eight new synthetic Python regressions **8/8 local
  PASS**, expected full Python suite **316**.
  Actual user-supplied server log was inspected
  **only locally**; no original logs committed.
  Windows VMware **NOT YET VERIFIED** on this new
  branch; don't merge before exact feature SHA checks.
  [Full research note](docs/research/vida-jboss-server-startup-wsl-sql-evidence.md).
- Primary P0 still unresolved: actual authorized
  offline VIDA 2014D-derived 2015A `GetScript(ReadVin=4)`
  stored-procedure metadata, selected XML and one
  continuous diagnostic-client CarCom/J2534/identity
  session for XC90 V8 MY2009. Keep
  [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  open. No CEM A3/A6/B9F0 fabricated response,
  SecurityAccess, PIN, ECU programming, physical
  adapter test or Virtual Car release.
- [PR #143](https://github.com/vorlocsev/virtualcar/pull/143)
  remains Draft pending separate exact-feature VMware.

---

## HISTORICAL: validated XML graph and VIN resolver profile boundaries (2026-11-07)

- [PR #159](https://github.com/vorlocsev/virtualcar/pull/159)
  **MERGED** as `0541e8282b481da450f30329421eb13023b12994`.
  Exact-feature owner-only
  [VMware #42396681284](https://github.com/vorlocsev/virtualcar/actions/runs/42396681284)
  **SUCCESS** with source SHA
  `6774f270cd7b920bb888087c68c1cb5f1d39abb7`:
  Python **308**, native x86 and x64 CTest **8/8** each,
  C# Host **17/17**, no artifacts. Exact-merge
  [post-merge VMware #42396946803](https://github.com/vorlocsev/virtualcar/actions/runs/42396946803)
  **SUCCESS**. The new safe `audit_vida_readvin_xml_graph.py`
  currently knows only **synthetic XML**, not an original
  ReadVin script. Runtime identity flags stay false.
- New original static analysis of
  `BizServices.VehicleResolver.DLL`, pinned SHA
  `31d107b0ca13ae22a2c2f3893c76d38550ac3ce160648d07888866ddafe46720`,
  **8/8 source-only local checks PASS**. A `ResolveVin`
  path calls `VinValidator.IsValidVIN`; other
  overload/override paths consult SQL and construct
  model/year/engine/transmission/vehicle structures.
  `ProfileFromVin` then calls `CreateVehicleProfile`
  with possible `VehicleProfile.Empty` fallback;
  `profileFromComponents` uses composite-vehicle,
  engine and gearbox attributes. **NOT proof this whole
  pipeline executed** in one VIDA session, nor that
  the validator's internal rules or target MY2009
  profile have been verified. Source note:
  [resolver IL audit](docs/research/vida-vin-validator-resolver-profile-il.md).
- Additional owner-supplied `server.log` (1116 lines,
  Oct 2026 JBoss/WildFly/Undertow hosting) contains no
  literal `GetScript`, `ReadVin`, `DiagSwdlRepository`
  or `J2534` event. This is **not** proof VIDA
  never fetched a script; it is a different log source.
- Authorized original `DiagSwdlRepository` SQL rows
  and actual `GetScript(ReadVin=4)` XML are **not available**
  in inspected Drive attachments. Need a separate,
  consented local SQL/private read-only VIDA session to
  test selected XML → CarCom → J2534 → returned
  identity type → VIN resolver → non-empty vehicle
  profile → *live* alive ECU inventory.
- Open P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  remains **UNRESOLVED**. [Draft PR #143](https://github.com/vorlocsev/virtualcar/pull/143)
  is still pending exact-feature Windows verification.
  No fabricated CEM A3/E3/A6, SecurityAccess/PIN, ECU
  programming, raw VIN/SQL/XML export or Virtual Car release.

---

## HISTORICAL: original VIDA reflective XML identity graph (2026-11-07)

- [PR #158](https://github.com/vorlocsev/virtualcar/pull/158)
  **MERGED** as `4a290fc31f9807de20e005c7b00a009bf245e9a8`;
  docs-only original-source ReadVinComponent → CarCom → D2
  route boundary, **no emulator code changes**. Its
  post-merge Windows run was not observed as of this audit;
  the last code-bearing verified SHA remains PR #155.
- New local source-only original IL evidence **8/8 PASS**:
  `Script.Parse` reads structural `nodes/node` and
  `handlers/eventhandler`. `EventHandlerCall.Parse` uses
  `node`, `method`, `disabled`, `parameter`.
  `ScriptNode.GetMethods` discovers methods via reflection;
  `ScriptNode.CallMethodCallback` resolves target and
  invokes `System.Reflection.MethodBase.Invoke`.
  `ScriptEngine.GetOutput` resolves the special
  `Output` node. This makes a dynamic XML-directed
  `AddVIN`/`SetX40Serial` call possible, **not
  proven executed**. Original DLLs were not copied.
- [Draft PR #159](https://github.com/vorlocsev/virtualcar/pull/159)
  implements an offline, privacy-safe XML graph inspector.
  Owner-only VMware feature ref allowlist was added through
  merged CI-only [PR #160](https://github.com/vorlocsev/virtualcar/pull/160)
  and [PR #161](https://github.com/vorlocsev/virtualcar/pull/161).
  The **PR #159 exact source SHA** requires manual VM validation
  and a subsequent post-merge run before promotion; do not
  confuse development baseline with feature verification.
- New source-bounded privacy-safe
  `emulator/tools/audit_vida_readvin_xml_graph.py`
  accepts one **authorized local UTF-8 script XML**;
  reports only categorical identity-method event edges,
  count/disabled states and safe booleans. No original
  XML, VIN, script/node IDs, private paths or payloads
  are emitted. DTD/ENTITY, UTF-16, symlinks,
  duplicate node IDs and write inside Git are rejected.
- Eight synthetic `test_audit_vida_readvin_xml_graph.py`
  regression groups **8/8 local PASS**, expected
  complete Python suite **308** after previous
  Windows-verified 300. **New branch Windows VMware
  is NOT YET VERIFIED**. Exact SHA manual feature
  source must pass before merge. No hardware/SQL/VIDA
  execution.
- The actual selected
  `DiagSwdlRepository.GetScript(ReadVin=4)` XML,
  callback path, client-accepted VIN/X40 and
  XC90 V8 MY2009 alive ECU inventory remain **unknown**.
  P0 [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4)
  stays open. Do not synthesize A3/E3/A6, use
  SecurityAccess/PIN, write ECU or publish Virtual Car
  releases. [Full source audit](docs/research/vida-readvin-reflection-xml-graph-audit.md).

---

## HISTORICAL: VIDA ReadVinComponent to CarCom / D2 route (2026-11-07)

- [PR #155](https://github.com/vorlocsev/virtualcar/pull/155)
  **MERGED** on `development` at
  `cddb73072de75e3dad4020b32cc23f8c83feefd5`.
  Trusted owner-only [VMware #42393664033](https://github.com/vorlocsev/virtualcar/actions/runs/42393664033)
  **SUCCESS** with Source commit
  `73c4f4f2d1436c57fa64871e0e04ea58915550ce`
  (Python **300**, native x86/x64 CTest **8/8** each,
  C# Host **17/17**; no generated release).
  Post-merge [VMware #42393944365](https://github.com/vorlocsev/virtualcar/actions/runs/42393944365)
  **SUCCESS** on exact merged SHA. The private-log VIDA
  auditor now prevents cross-log-session `ReadVin`
  pairing and tracks literal VIDA2014D/2015A labels
  as **provenance only**, not incompatible engines.
- New original-source-only research: the owner's
  offline VIDA 2014D-derived 2015A
  `BizServices.Scripting.ReadVinComponent.Execute`
  configures VehComm, adds a diagnostic parameter,
  calls SetupTester and executes a service. It does
  **not directly call** VehicleIdentityOutput.AddVIN
  or SetX40Serial. The actual selected XML and
  later identity-output script component remain unknown.
- `VehCommBase.setupVehComm` offers independent
  ECU-variant/type/address construction, and the
  service pipeline runs CarCom request handler,
  `DiagnosticVehCommService.execute`, candidate
  ECU configurations, response set and
  `VehicleService.ParseResponse`.
  `VehCom2.J2534.DiagConnection.Send_D2onCan`
  has an explicit ReadVin-check branch and separate
  HS/MS bitrate and retry sources. These are **original
  static call edges**, not measured MY2009 route values
  or positive ECU replies. See
  [source audit](docs/research/vida-readvin-component-carcom-d2-source-audit.md).
- **8/8 offline original source topology checks PASS**
  on three exact SHA-256 pinned assemblies. None of
  these are Windows VMware/physical/SQL/VIDA
  execution tests; no original proprietary binary
  or VIN/ECU data was copied.
- Primary next P0 gate: original **selected**
  `GetScript(ReadVin=4)` XML in an authorized
  offline VIDA 2015A session, effective
  `ReadVinComponent` properties, CarCom route
  and same-run J2534/accepted VIN/ECU evidence.
  Existing [Draft PR #143](https://github.com/vorlocsev/virtualcar/pull/143)
  remains unmerged pending its own verified Windows
  feature SHA; no fake E3/A6, PIN/security access,
  writes, driver installs or published Virtual Car builds.

---

## HISTORICAL: correct 2014D log attribution and session-aware VIDA audit (2026-11-07)

- **User build-context correction (2026-11-07): VIDA 2015A is
  a modified / relabeled offline VIDA 2014D build family**, not an
  independently incompatible diagnostic platform. The earlier claim
  that a `VIDA2014D` log marker excludes the 2015A-labeled
  installation was **incorrect**. The same supplied `VIDA.log`
  literally declares **VIDA2014D** four times across four sessions
  (Sep 25–26, 2026), zero `VIDA2015A` markers and no
  `SP: GetScript` line. These are **source metadata**, not a
  reason to discard the log for 2015A-labeled VIDA research.
  Static original DLL hashes and observed runtime SQL/XML
  are still required for exact behavioral/patch identity.
- **Original ReadVin SQL caller-branch check, offline 8/8 PASS**:
  SHA-pinned original `BizServices.ScriptRepository.DLL` and
  `AppServices.Scripting.DLL` show type-4 ReadVin -> five-arg
  `GetScript` -> `GetOneScriptFromDb`; `GetFromDb` branches on
  profile null versus `CommaSeparate(profile.Profiles)`,
  script-ID empty/nonempty, and ECU-type sentinel -1.
  No SQL rows can raise `ScriptMissingException`, a lookup
  failure distinct from ECU transport/no-VIN; a result
  array returns its first XML, not proof of VIN acceptance.
  See [SQL caller branch note](docs/research/vida-2015a-getscript-sql-catalog-gate.md).
  No SQL, VIDA instance or physical adapter was executed.
- One Sep 26 VIDA2014D SQL failure names **ImageRepository**
  via VehicleImageProvider.GetImage; **not GetScript** or
  DiagSwdlRepository. One J2534 driver **load attempt**
  is logged, without evidence of successful connection.
- `VidaMonitor.log` on Oct 29, 2026 separately detects
  DiagSwdlRepository twice and records VIDA started twice.
  `db_attach_log.txt` separately reports attached databases
  and several orphaned-user relinks. **Dates/sessions are not
  correlated**; no proof this repaired the Sep 26 SQL failure
  or that ReadVin executed.
- [Source provenance note](docs/research/vida-supplied-logs-2014d-session-provenance.md)
  and [pending feature branch](https://github.com/vorlocsev/virtualcar/tree/fix/vida-session-release-provenance-gate)
  extend existing VIDA text auditor with release/session
  boundaries and source-specific error/loading counters.
  Versions in counters are **literal reported release labels**,
  NOT proof of different engines or incompatible protocols.
  Eight synthetic regression groups (#17–24), expected
  Python total **300**; feature Windows VM and physical
  hardware **NOT YET VERIFIED**. Do not merge until exact
  feature-SHA trusted owner-only VMware validation.
- [PR #151](https://github.com/vorlocsev/virtualcar/pull/151)
  was merged as `6ab7e20d4e0ef2ae9334551c7bcf629e86c18413`,
  exact-feature [VMware #42389575016](https://github.com/vorlocsev/virtualcar/actions/runs/42389575016)
  **SUCCESS** (Python **292**, CTest x86/x64 **8/8** each,
  C# Host **17/17**) and post-merge
  [#42389868361](https://github.com/vorlocsev/virtualcar/actions/runs/42389868361)
  **SUCCESS**. [Docs PR #154](https://github.com/vorlocsev/virtualcar/pull/154)
  was merged as `88043c4f0f8927bfae6e22d6c0f3609a5018ef44`
  without a dedicated post-merge Windows run.
- Still missing: **authorized active VIDA2015A** effective config,
  read-only `GetScript(ReadVin=4)` SQL/catalog evidence,
  actual selected XML, and a continuous client/J2534 CEM
  session with accepted VIN and separately confirmed alive ECU.
  Do not synthesize CEM A3/E3/A6, SecurityAccess, PIN, ECU
  programming or publish Virtual Car builds.
- [Draft PR #143](https://github.com/vorlocsev/virtualcar/pull/143)
  native unimplemented marker audit is still awaiting its
  own exact-SHA VMware verification.

---

## HISTORICAL: VIDA 2015A VIN versus X40 and ECU-state evidence (2026-11-07)

- [PR #151](https://github.com/vorlocsev/virtualcar/pull/151)
  **MERGED** as `6ab7e20d4e0ef2ae9334551c7bcf629e86c18413`.
  Exact-source [manual VMware #42389575016](https://github.com/vorlocsev/virtualcar/actions/runs/42389575016)
  **SUCCESS** on `4c4ee7470e398cac78611d7cce4004d8b6aa8518`.
  Post-merge [#42389868361](https://github.com/vorlocsev/virtualcar/actions/runs/42389868361)
  **SUCCESS** on the merge SHA. Manual: **292 Python** passed,
  native CTest x86/x64 **8/8** each, C# Host **17/17**, no artifacts.
  `ReadVin` / explicit `EMPTYPROFILE` triplets now have
  separate categorical evidence in the log auditor; this
  **does not** prove the identity script content or accepted VIN.
- Direct original VIDA2015A static IL follow-up, source-only
  **8/8 checks PASS**:
  `BizServices.Scripting.VehicleIdentityOutput.AddVIN` stores an
  identity string; `SetX40Serial` sets `IsX40` and *overwrites
  the same field*. `AddVIN` does **not** clear `IsX40`.
  `AppServices.VehicleAccess.IdentifyVehicle` consumes
  `GetIdentity`, `get_IsX40`, returns a `VehicleIdentity`
  with type flag `not IsX40`, and has a `VinException` path
  for null identity. Non-null identity is CR/LF-trimmed.
  These are original **static branches and mock test code**, not
  a physical accepted VIN, VIN checksum validation or proof of
  which ReadVin XML branch runs.
- Distinct original ScriptOutputConverter paths are
  `GetAliveEcus`, `GetNotAliveEcus` and
  `GetNotPresentEcus` (MecuReadout not-in-config);
  the not-alive path can consult a **default CarCom ECU**.
  Database expectation is not a positive observed ECU.
  See [original-source audit](docs/research/vida-2015a-identity-vin-x40-ecu-states-il.md).
- Next P0 research gate remains the **actual original VIDA2015A**
  `DiagSwdlRepository.GetScript(ReadVin=4)` selection,
  first returned XML, actual selected VIN/X40 output type and
  separately observed alive/not-alive/not-in-config ECU states,
  plus one authorized read-only VIDA+DiCE/J2534 trace.
  **These outcomes are not yet observed.**
- [PR #143](https://github.com/vorlocsev/virtualcar/pull/143)
  A3/A6 native unimplemented marker audit remains **DRAFT**,
  without exact-source Windows feature validation; do not
  merge or claim its 16 additional tests verified.
- Do not publish Virtual Car builds or upload original DLLs,
  VINs, XML scripts, raw logs, SQL, donor INI, device IDs,
  protected requests, SecurityAccess, PINs or ECU responses.
  No replay, DiCE hardware, real MY2009 VIN, ECU, or vehicle
  acceptance has been confirmed.

---

## HISTORICAL: VIDA 2015A ReadVin SQL and public 2014D fallback evidence (2026-11-07)

- [PR #148](https://github.com/vorlocsev/virtualcar/pull/148)
  **MERGED** as `a3052a0bfa27233a3a296ff127a3e55079151879`.
  Exact-feature [owner-only VMware #42387634616](https://github.com/vorlocsev/virtualcar/actions/runs/42387634616)
  **SUCCESS** on `c715acfa88af5532ea917414195f913fdcd2f244`,
  with **284 Python**, native 8/8 x86 and 8/8 x64, C# Host 17/17 and
  no artifacts. Post-merge
  [#42387878814](https://github.com/vorlocsev/virtualcar/actions/runs/42387878814)
  **SUCCESS** on the exact merge SHA. The SQL catalog helper is
  **not** live-VIDA-2015A-tested; the actual GetScript procedure
  signature and returned XML remain unknown.
- Original 2015A `BizServices.ScriptRepository.DLL` static IL
  inspection now confirms `GetOneScriptFromDb` chooses the
  first `GetFromDb` XML if nonempty (otherwise null), with
  a separate possible `ScriptMissingException` path, and
  `GetZippedScriptXml` performs SQL binary -> ZIP -> XML.
  **8/8 offline source-only checks PASS**; no original DLL is committed.
- New external evidence: published **VIDA2014D**, **2003 S40**
  [read-only unsuccessful trace](https://www.matthewsvolvosite.com/forums/viewtopic.php?start=10&t=102268)
  shows `ReadVin` / `EMPTYPROFILE` GetScript-Fetched-Running,
  P3 `22F114`, then D2 `B9FB` 0x40 and 0x50 across different
  channel/protocol/baud settings with J2534 read errors.
  This is NOT a successful MY2009 XC90 VIN read, script XML,
  accepted ECU, required normal-mode sequence or universal routing.
- [PR #151](https://github.com/vorlocsev/virtualcar/pull/151)
  **DRAFT / FEATURE-SHA NOT YET VALIDATED**:
  metadata-only `ReadVin` script-selection counters and explicit
  `EMPTYPROFILE` with eight synthetic regressions. Expected full
  Python **292**, not yet claimed. Owner-only manual VMware source
  selector was added via CI-only PRs #152/#153; do not confuse
  baseline run with validation of feature PR #151.
- Older [PR #143](https://github.com/vorlocsev/virtualcar/pull/143)
  (A3/A6 native unimplemented marker analysis) is independently
  **DRAFT**; do not merge until verified exact feature Windows SHA.
- Primary P0 blocker remains authorized original **VIDA2015A**
  `GetScript(ReadVin=4, EMPTYPROFILE)` SQL metadata + selected XML
  and a continuous read-only VIDA/DiCE/J2534 client session. Never
  invent A3/E3, PIN, VIN acceptance, ECU inventory or publish
  Virtual Car binaries. No new DiCE/physical adapter test exists.

---

## HISTORICAL: P0 CEM discovery evidence acquisition after B9FB audits (2026-11-07)

**Development checkpoint:** `ba84518c7ee47b2a2d9834c57bc98a73494c3487`
(merged [PR #139](https://github.com/vorlocsev/virtualcar/pull/139)).
Exact feature [VMware #42381421766](https://github.com/vorlocsev/virtualcar/actions/runs/42381421766)
**SUCCESS** on source `31be7b60c6ae5bd10df3b6b23ca7b52ca1618be6`.
Automatic [post-merge #42381987918](https://github.com/vorlocsev/virtualcar/actions/runs/42381987918)
**SUCCESS** on exact merge SHA. Both: Python **276** passed,
Windows native C++ x86/x64 **8/8 CTest** each, C# Host **17/17**,
M5D2eB accepted read/crash/cancel/crash/recovery PASS on x86/x64,
zero uploaded artifacts. Legacy C/Go/.NET gates also passed.

PR #132 added conservative SectorV↔J2534 report boundaries; PR #136
separated B9FB CEM target **40/50/unknown**; PR #139 now separates
`CAN`/`ISO15765`/`other`/`unknown` channel metadata. Target-50
B9FB delivery is still **transport-only**, not a proven client VIN/ECU
acceptance. Do **not** synthesize A3/E3 or normal-mode acceptance.

**Unblocked next work:** Issue [#4](https://github.com/vorlocsev/virtualcar/issues/4)
needs an authorized continuous **read-only** SectorV client + J2534
same-run capture, or a verified client code path tied to the exact
SectorV build. Use existing local source-aware tools, NOT a new
synthetic reply:
1. Record separately the diagnostic client/version, selected fictional or
   authorized model and client-side outcome (B9FB matcher, Hardware CEM
   A3 target 50/40, warning, reachable ECU count); redact at source.
2. Preserve locally the original J2534 transport channel, CAN/ISO15765,
   11/29-bit flags, HS/LS baud, connection and filter status, TX/RX
   timing and read timeout. Never commit raw logs, VIN/INI, ECU dumps,
   protected A3 operands, personal/device IDs or credentials.
3. Run `audit_j2534_discovery.py`, `audit_sectorv_gate.py`, then
   `audit_p2_discovery_boundary.py` on local redacted JSON reports;
   the `--same-run-reviewed` flag is a **manual provenance assertion**,
   never proof of per-transaction matching. Instructions:
   [boundary audit](docs/research/p2-sectorv-j2534-boundary-audit.md).
4. In a real MY2009 V8 session, require independent proof of SectorV
   client VIN acceptance and separate ECU enumeration before any
   new positive read-only fixture. Old MY2005 LAB saw B9FB 13/13
   but A3 no RX, 0 reachable ECUs: not MY2009 acceptance.
5. If no authorized capture exists, mark the acceptance predicate
   **unknown** and do not add invented hardware/identity data.

Dvinholm remains the primary product. Virtual Car stays private and
read-only, with no J2534 driver install, PIN/security access, writes
or published builds. A passing synthetic VM test is **not** a real
DiCE, adapter or SectorV interoperability test.

---

## HISTORICAL checkpoint: B9FB provenance before PR #139 (2026-11-07)

- Private, **read-only** Virtual Car laboratory. Never publish a release,
  register a driver, claim XC90 V8 MY2009 ECU recognition, guess A3/E3
  SecurityAccess, write flash or add fabricated OEM response bytes.
- [PR #132](https://github.com/vorlocsev/virtualcar/pull/132) established
  privacy-safe J2534-versus-SectorV evidence boundaries; post-merge Windows
  [VMware #42378820296](https://github.com/vorlocsev/virtualcar/actions/runs/42378820296)
  **SUCCESS**, Python **260**, native CTest **8/8** per architecture,
  C# Host **17/17**.
- [PR #136](https://github.com/vorlocsev/virtualcar/pull/136) fixed late-P2
  B9FB target **0x40 / 0x50 / unknown** separation, merged as
  `a6855672784953112d384d62b9494162cf66d122`.
  Exact feature [VMware #42380164553](https://github.com/vorlocsev/virtualcar/actions/runs/42380164553)
  **SUCCESS** on `9420807c57ad539746c6f108c3e368406dab5231`:
  Python **268**, native Windows x86/x64 **8/8 CTest**, C# Host **17/17**.
  Automatic post-merge
  [VMware #42380456268](https://github.com/vorlocsev/virtualcar/actions/runs/42380456268)
  **SUCCESS** on the precise merged code commit.
- [PR #139](https://github.com/vorlocsev/virtualcar/pull/139)
  **DRAFT / NOT YET FEATURE-VERIFIED**: adds source `protocol_categories`
  to each J2534 stage and prevents a target-50 `delivered` response with
  solely ISO15765/unknown metadata from skipping source-protocol review.
  Includes eight synthetic test groups (total expected Python **276**);
  do not merge until an **owner-only Windows VMware** run validates exact
  feature HEAD, followed by a post-merge run. No emulator/J2534 DLL
  implementation changed.
- Workflow owner-only feature allowlist was mirrored to `main` and
  `development` via CI-only PRs #140/#141. A baseline CI success
  does **NOT** verify PR #139.
- Issue [#4](https://github.com/vorlocsev/virtualcar/issues/4) remains
  **unresolved**: SectorV MY2005 LAB matched B9FB frames but had no
  accepted A3 Hardware RX, no reachable ECUs; do not generalize to XC90
  V8 MY2009. Full authorized matched client/J2534 acquisition is still
  missing, as is the normal-mode predicate.
- When resuming, check exact GitHub refs, Actions/PR status and real
  logs **before** changing code or claiming completion. Keep any
  captured VIN/INI/CAN or private client material off GitHub.

---

## HISTORICAL checkpoint: M5D-2eB verified (2026-11-07)

Virtual Car remains a PRIVATE synthetic/read-only lab separate from Dvinholm.
No releases, adapter installation, firmware writes, SecurityAccess or genuine ECU
positive responses are authorized. Dvinholm remains the primary product.

### Confirmed live development state

- `development` merge HEAD at this checkpoint:
  `f1c1b7b4a349d89ba81a52fb643ac69de2281055`.
- M5D-2eB isolated Ledger cancellation, expiry and Host-owner race tests
  merged via [PR #125](https://github.com/vorlocsev/virtualcar/pull/125).
  [Manual VMware #42373748380](https://github.com/vorlocsev/virtualcar/actions/runs/42373748380)
  validated exact feature SHA `6eb2b69d205ae1bcc06126e655d98dbc34127b2c`.
- M5D-2eB live Windows C++/C# test merged via
  [PR #128](https://github.com/vorlocsev/virtualcar/pull/128).
  It tests two owned C# Host crashes separated by a cooperative cancel on
  one retained native session and then a **fourth** clean synthetic F187 Host.
  [Feature VMware #42375232666](https://github.com/vorlocsev/virtualcar/actions/runs/42375232666)
  validated exact source `b084c695141c38280e2d4e7bf671449481d8fdcc`:
  x86 and x64 native 8/8 CTest each, new cross-process test PASS on each
  architecture, C# Host 17/17, Python 252, Go/C and managed checks PASS.
- [Post-merge VMware #42375477826](https://github.com/vorlocsev/virtualcar/actions/runs/42375477826)
  completed SUCCESS on exact development SHA
  `f1c1b7b4a349d89ba81a52fb643ac69de2281055`.
  Both x86/x64 Host crash/cancel/crash and final recovery tests actually PASS,
  CTest 8/8 per arch, Python 252, C# 17/17. **Zero uploaded artifacts**.
- Owner-only validation runs on Windows self-hosted VM. Manual feature
  selection is allowlisted on main; workflow files are synchronized with
  development. The fail-closed C++ J2534 DLL is **not linked** to the
  synthetic local Host read path.

### Next unblocked priority

Return to [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4):
read-only XC90 V8 MY2009 CEM identification, specifically verified
SectorV client normal-mode predicate and the A3/A6/B9F0 route/response
evidence. The available MY2005 LAB SectorV example matched B9FB 13/13 but
then saw no hardware A3 RX and zero reachable modules. It does NOT verify
MY2009 compatibility, authorize A3/E3 replies or establish normal-mode
acceptance. No real MY2009 full discovery capture is present in the
repository. Keep B9FB replay and READ128 unchanged.

Best next engineering increment is **evidence-bound**: audit an
anonymized, single continuous client/J2534 trace with actual client
outcome to decide whether transport, identity parsing or subsequent
ECU discovery fails. Require verified provenance before adding any
positive vehicle response. Follow AGENTS.md: focused PR, 6-8 checks,
exact SHA VMware validation when a Windows component changes.

---

## HISTORICAL checkpoint (archived): M4B-2, before M5A integration

Dvinholm remains PRIMARY. Virtual Car is a PRIVATE, read-only development
lab, not a released or registered J2534 driver. Never publish Virtual Car
builds or enable programming/security-access behavior.

### Latest verified development state

- Current development HEAD: `e1d9dc01c1c5a4cf1ecea0cec3d9bb9d097e6299` (latest two commits only refresh handoff/progress documentation).
- [VMware Windows runner validation #42313066763](https://github.com/vorlocsev/virtualcar/actions/runs/42313066763):
  **SUCCESS** on code source commit `c4d436b0aae2262bce440b4b60c7b734accc895c` selected from `development`.
- Python: **252 tests passed**.
- Legacy C host protocol regression: PASS.
- Clang/LLD produced `VirtualCarJ2534.dll` for Windows x86.
- PE validation: **PE32/i386, exactly 14 undecorated J2534 exports**.
- Native x86 legacy DLL route regression and privacy-safe evidence audit: PASS.
- Go tests + vet: PASS.
- Native C++20 x86 and x64 configure/build/CTest: PASS.
- .NET 10 Core, SQLite Storage and Scenario Compiler checks: PASS.
- **M4B-2 actual legacy C DLL vs independently generated C++20 RX parity: 8/8 PASS.**
- No artifacts uploaded, no release/package publication or driver registration.

### Exact proof boundary

The M4B-2 test dynamically loaded the independently built legacy x86 C DLL
and compared its J2534 messages with the separate C++20 ISO-TP RX module on
eight explicitly synthetic F187/F189 scenarios. Compared protocol/status/
flags/size/extra-index and every payload byte; only volatile timestamps were
excluded. This does NOT prove a functional replacement C++ J2534 DLL,
physical CAN/DiCE behavior, VIDA/SectorV/VDASH acceptance, a real XC90 V8
MY2009 identity, or Dvinholm end-to-end operation.

### M5A status: current feature branch requires one fresh VMware run

- [PR #85](https://github.com/vorlocsev/virtualcar/pull/85) remains Draft,
  base `development`, head
  `42df2953cb8287eb81a1e94052020b353a80eb03`.
- It contains the C# .NET 10 one-client Windows Named Pipe preflight:
  current-user-only pipe, 256-bit launch secret, versioned 28-byte frame
  header, 256-byte payload cap, session/generation binding, bounded I/O,
  and only HELLO/KEEPALIVE/GOODBYE. No CAN/ECU commands.
- Nine Windows integration groups are present, including idle accept
  deadline and listener re-arm. An earlier VMware run #42307844300 passed
  9/9 on the older source head recorded in PR #85. The latest head has since
  received CI compatibility fixes in `virtualcar_test.c`, `build-cross.sh`
  and `virtualcar.c`; the current M5A head has NOT yet been validated by
  the VMware workflow.
- The successful run #42313066763 used `source_ref=development`; M5A was
  correctly skipped because `VirtualCar.Service.Checks` is not in
  `development`.
- PR CI runs #42313398352, #42313398144 and #42313398379 on the latest
  M5A head failed before runner assignment (runner_id=0, no executed steps
  or logs). Do not classify these as code-test failures; the current head
  still needs a real run on the private VMware runner.
- [PR #87](https://github.com/vorlocsev/virtualcar/pull/87) is the stacked
  M5B C++20 named-pipe client; [PR #88](https://github.com/vorlocsev/virtualcar/pull/88)
  adds manual M5B VMware validation. Both remain Draft and depend on M5A.
  Do not merge them independently or mark M5 complete.

### Next action

Dispatch the existing owner-only VMware workflow from `main` while selecting
the current M5A source branch:

```powershell
$repo = 'vorlocsev/virtualcar'
gh workflow run vmware-development-validation.yml --ref main `
    -f source_ref=feature/m5a-secure-local-ipc-preflight -R $repo
```

Watch the resulting run and confirm the M5A step reports **9/9** alongside
the Python, native DLL, C/C++, Go and .NET gates. Only then review PR #85.
Do not merge development to main or publish Virtual Car.

Cross-chat trigger: **virtual car**.

---

## АКТУАЛЬНЫЙ ПЛАН: Dvinholm-first Virtual Car Lab (с 2026-11-06)

**Главный продукт: Dvinholm** (WinUI 3, .NET 10, целевой x64). **Virtual Car только лабораторный стенд** с независимыми J2534 x86/x64 адаптерами, Go Core и SQLite, а не самостоятельный продукт для пользователя. Старые записи ниже сохраняются как исторические контрольные точки, НЕ как текущая очередь работ.

**Начинай новое продолжение с этих документов, проверив live GitHub:**
- [Current STATUS](docs/project/STATUS.md)
- [Roadmap](docs/project/ROADMAP.md)
- [Next actionable task](docs/project/NEXT_CHAT.md)
- [SQLite developer usage](docs/project/LABDB-LOCAL-USAGE.md)
- [Master Issue #60](https://github.com/vorlocsev/virtualcar/issues/60)
- [Stage60 PR #61](https://github.com/vorlocsev/virtualcar/pull/61)
- [Dvinholm architecture PR #703](https://github.com/vorlocsev/dvinholm/pull/703)
- [Dvinholm x64 PR #702](https://github.com/vorlocsev/dvinholm/pull/702)

**Последний подтверждённый завершённый этап:** PR #59 Go Labcore + SQLite schema merged в `development`; CI #577 success. **Этап 60**: Python SQLite repository, сохранение состояния между чатами и десять тестов в PR #61. Проверить CI текущего HEAD; статус PR/merge записать в STATUS/NEXT_CHAT, НЕ выдумывать успех. Дальше этап 61: полноценный Go SQLite driver/repository, миграции/backup, 8 тестов. Никаких релизов Virtual Car и выдуманных ответов CEM.

**Короткий запрос для нового чата:** «Продолжи Dvinholm-first Virtual Car по корневому NEXT_CHAT.md ветки development и docs/project/STATUS.md, сверяй PR/CI и выполни следующий P0 этап. Не публикуй Virtual Car».

---

## Checkpoint 2026-11-06: Stage 47 VIDA identity-script and ECU resolution boundaries, PR #55 merged

- **development squash commit:** `40c2b3f58d7c1c652866ef3b70883b60c2565831`. [PR #55](https://github.com/vorlocsev/virtualcar/pull/55) merged. Research doc, one read-only categorical evidence tool, eight synthetic Python tests ONLY; no J2534/C emulator changes, no original binaries, VIN, D2 fixtures, main, Dvinholm or releases.
- **Original VIDA 2015A DLL IL static analysis:** exact user-provided source `ai/VirtualCar/Distributions/VIDA/jboss/standalone/deployments/VidaEar.ear/VidaWeb.war/Diagnostics`. Five SHA-256-identified assemblies: `AppServices.VehicleAccess.DLL` SHA `3bcaac2ce2dbe0b986a1c8588bbe3d75fe579bb41bb1eada759ccdb7214545a0`, `AppServices.Scripting.DLL` `c5f092eddceac8b9eb583fb9a54536d482402a64797bd3597fd0cc6b387f3b7f`, `BizServices.Scripting.DLL` `d93b61b7b7524942649fd534303735dd4390af6ffee848b82e91c8e47eb5e028`, `BizServices.VehicleResolver.DLL` `31d107b0ca13ae22a2c2f3893c76d38550ac3ce160648d07888866ddafe46720`, `BizServices.CarCom.VehicleServices.DLL` `1735d8ac20d63a20afe13742ea5156cce5a5328392bd3e44d9ec3cd8ae0dbd07`.
- **Verified IL path**: `RunScriptService.RunIdentifyVehicleScript` (0x06000071) gets engine without selected ECU context (constant 4), invokes `RunScript`, returns `VehicleIdentityOutput`. `VehicleAccess.IdentifyVehicle` (0x060000ED) consumes `GetIdentity` and throws `VinException` if null/empty; otherwise creates `VehicleIdentity` with `IsIdentityVin = !IsX40`. `VehicleIdentity..ctor` (0x06000104) `TrimEnd` strips trailing CR/LF, confirmed by original NUnit `VehicleIdentityWithCrLfTest` (0x060000B5).
- `VehicleIdentityOutput.AddVIN/SetX40Serial/GetIdentity` (0x0600037D..7F) store and retrieve the identity, not validate it. **Distinct** `VehicleResolverService.ResolveVin` (0x06000015/17) calls `VinValidator.IsValidVIN` and SQL stored procedure; `ProfileFromVin` uses separate resolve/create profile and empty fallback. The inspected `IdentifyVehicle` method **does not directly call ResolveVin**. `VehicleAccess.PerformEcuIdentification` (0x060000E7) uses separate ECU identification scripts. `MecuReadoutOutput.AddVehicleInfoParam` (0x060002F5) stores parameter name/display value; does not define OEM B9FB schema.
- **Static original DLL check**: 8/8 verified IL invariants (local `/mnt/data/vida_stage47_identity_il_audit.py`, output `/mnt/data/VIDA_stage47_identity_IL_evidence.json`, report `/mnt/data/VIDA_stage47_identity_chain_report_RU.md`). No source DLL binaries/identity data committed. New repo `emulator/tools/audit_vida_identity_boundary.py`: privacy-safe, strict categorical single-run summary, never claims valid profile from transport. `emulator/tests/test_audit_vida_identity_boundary.py`: eight synthetic tests; doc `docs/research/vida-identity-ecu-boundary-il.md`.
- [Windows x86 CI #42212462927](https://github.com/vorlocsev/virtualcar/actions/runs/42212462927): `build` and `native-routes` **success**, **212/212 Python tests**, C/J2534 and Go pass, native checks **22/22 legacy, 46/46 strict, 19/19 strict_queue** + eight native route groups. [VMware LAB package #42212462898](https://github.com/vorlocsev/virtualcar/actions/runs/42212462898): package success, prerelease step skipped, **no guest testing**.
- **Stage48 next**: find actual **SQL/XML identify-vehicle script** supplied via `BizServices.ScriptRepository.IScriptProvider.GetScript` for `getScriptEngineNoEcuContext(4,...)`, likely in `DiagSwdlRepository_Data.MDF` in user's Drive. Need evidence of exact opcode calls B9FB/B9F0 and how script maps data to `VehicleIdentityOutput.AddVIN`. Until verified, **DO NOT claim B9FB directly feeds IdentifyVehicle**. Real SectorV normal-mode predicate still unknown; Issue #4 open.

## Checkpoint 2026-11-06: Stage 46 original VIDA IL B9FB matcher, PR #54 merged

- **development squash commit:** `edb1484b4606a2e671efd9ad42f3e89407e27331`. [PR #54](https://github.com/vorlocsev/virtualcar/pull/54) merged. Only research documentation and eight **synthetic importer tests** added. Emulator C/J2534 code, ECU response payloads, main, Dvinholm and Virtual Car releases not changed.
- Source verified by offline static IL inspection of the user's **original VIDA 2015A .NET DLL files** from `ai/VirtualCar/Distributions/VIDA/jboss/standalone/deployments/VidaEar.ear/VidaWeb.war/Diagnostics`. No DLL, original test-response payload, real VIN or private ECU IDs committed.
- `BizServices.DroResultFileProducer.DLL` SHA256 `99ab19223e14a06cf633e28a3017f2ed41fd52a2e34c3010f9f925a67fd8a307`: `TestWithB9FB` MethodDef `0x0600004E` is a **DRO report-production unit test**, NOT proof of real VIDA/ECU detection. `getRequestType` `0x06000056`: `B9FB -> D2_VEHICLE_INFORMATION enum 17`. `AddParsedResponse` `0x06000057` routes 17 to **generic `addD2Parameters`** and XML; no confirmed OEM B9FB 88-byte universal schema.
- `VehCom2.DLL` SHA256 `3a08f5ff5819396e676eac8751fdb57475e8f76e20488926259993674ec97e82`: `D2ResponseInterpreter.IsPositiveResponse` MethodDef `0x060001CB` confirms `J2534.Data[6] == requestService + 0x40`, and for `requestService=0xB9` additional `Data[7] == requestedOffset`. `D2onCanApplicationDICE.ReadReply` `0x060001C2` rejects a wrong ECU address at `Data[5]`; `ParseMultipleCanFrame` `0x060001C3` checks D2 frame types, intermediate sequence counter and final.
- Static offline IL checks: **8/8 passed**, reported only locally in `VIDA_B9FB_transport_match_RU.md` and privacy-safe evidence JSON. [CI #42210093324](https://github.com/vorlocsev/virtualcar/actions/runs/42210093324): build and native-routes **success**; **204/204 Python tests**, native **22/22 legacy, 46/46 strict, 19/19 strict_queue**, and 8 native routes pass. [VMware package #42210093348](https://github.com/vorlocsev/virtualcar/actions/runs/42210093348): package success, publication skipped, **NOT** guest-client testing.
- New `emulator/tests/test_vida_b9fb_match_contract.py` eight groups explicitly cover positive 13-frame/single-frame reply, wrong B9 block offset F0/FC, wrong positive service, wrong CEM target, missing final/wrong sequence/early final, mixed CAN IDs, preserved negative B9 as negative. All response bytes are invented synthetic zeros after `50 F9 FB`.
- Research doc: `docs/research/p2-vida-b9fb-matcher-il.md`. **No proof** of VIDA/SectorV vehicle acceptance, XC90 V8 MY2009 truth, B9FB checksum, normal-mode predicate or valid A3/E3 positive. Keep Issue #4 open; next focus read-only ECU identification/VIN acceptance path in `BizServices.Scripting.DLL` and `VehicleResolver`, with exact IL owner/source constraints, not speculation or firmware writes.

## Checkpoint 2026-11-06: Stage 45 SectorV client gate evidence boundaries, PR #53 merged

- **development squash commit:** `cd6d7b693f04eea82e70fb7248e20481f92085a1`. [PR #53](https://github.com/vorlocsev/virtualcar/pull/53) merged squash. Only a read-only audit script, eight Python tests and research documentation changed; **J2534 DLL, ECU responses, CEM B9FB/A3/A6/B9F0 fixtures, main, Dvinholm and published releases unchanged**.
- Revisited [Issue #4](https://github.com/vorlocsev/virtualcar/issues/4), [PR #30](https://github.com/vorlocsev/virtualcar/pull/30) and `docs/research/p2-public-capture-followup.md`. The **separate MY2005 LAB** SectorV 1.1.0 client run has B9FB matcher **13 observed / 13 matched / 0 ignored**, then CEM Hardware A3 target50/40 without matching RX and client-reported ~5000/5001 ms timeouts, 24 configured ECU / zero reachable and a normal-mode warning. **This is not an XC90 V8 MY2009 run or an exact client normal-mode acceptance predicate**.
- Previous notes mentioned a proposed `E3 02` positive prefix or 2500-ms acceptance window. Neither has a reproducible verified, same-version SectorV parser method or successful full client trace in the sources currently available. D2 `A3` is listed as Security Access Mode, therefore **no fabricated positive E3, security access simulation, bypass or inferred authorization has been implemented**.
- Added `emulator/tools/audit_sectorv_gate.py`: accepts only tightly allowlisted, human-reviewed one-run **anonymized event JSON** for client-side B9FB matcher, hardware A3, normal-mode warning and ECU count. Rejects mixed run scope, private fields/raw operands, suspicious client versions, duplicates or malformed counts. Output is privacy-safe and **always** reports normal-mode predicate, expected E3 bytes, A3 authorization, B9FB vehicle identity and ECU acceptance as **unknown**, with `replay_approved=false`.
- Added `emulator/tests/test_audit_sectorv_gate.py`: **8 synthetic regression tests**. Research doc `docs/research/sectorv-normal-mode-gate-evidence.md` describes workflow and evidence requirements.
- [CI Windows x86 #42142055385](https://github.com/vorlocsev/virtualcar/actions/runs/42142055385): build/native-routes **completed success**; **196/196 Python tests passed**, Windows x86 DLL/PE exports and C/Go passed, native checks **22/22 legacy + 46/46 strict + 19/19 strict_queue** plus 8 route groups. [VMware package #42142055249](https://github.com/vorlocsev/virtualcar/actions/runs/42142055249): build/package **completed success**, prerelease step skipped; **not** a guest-VMware client run.
- **Next priority / blocker:** exact SectorV client normal-mode predicate and expected CEM response require either a verified 1.1.0 executable with identified parser callsite/execution or one continuous successful read-only SectorV + J2534 capture from a compatible P2 XC90 V8 MY2009, including client outcome. Earlier SectorV.zip and SectorV.DMP were mentioned in past conversations, but no executable is mounted in the current analysis environment. Do not invent method names/response bytes from historical assistant speculation; keep Issue #4 open. Do not publish Virtual Car releases.

## Checkpoint 2026-11-06: Stage 44 privacy-safe CEM B9FB structure audit, PR #52 merged

- **development merge SHA:** `fb6ae9b210443d4a58fef91cfa2d4982ca32eb05`. [PR #52](https://github.com/vorlocsev/virtualcar/pull/52) merged squash. **Source code of emulator/DLL, B9FB replay, ECU response payloads, main, Dvinholm and releases not changed.**
- Added `emulator/tools/audit_p2_b9fb_shape.py`: a **read-only**, privacy-safe analysis of a SINGLE captured-style D2 B9FB response. Reuses `import_p2_trace.validate_response` for D2 transport, then checks whether a block matches the structure of **one** published 88-byte sample (6 binary prefix bytes, 8 CRLF ASCII fields with documented widths), with VIN-shaped field at offset 11. Does **not** treat 0x57 as a verified length definition, generalize model number or checksum, or print VIN/chassis, private paths/PIDs/hosts, frames or hashes.
- Adds `emulator/tests/test_audit_p2_b9fb_shape.py`: **eight synthetic regression groups**, covering exact layout, disagreement of numeric candidates, invalid VIN shape, malformed D2 sequence, negative reply, unknown layout, mixed CAN IDs/target and privacy/multiple sessions/no overwrite. Multiple response sessions now require explicit CLI `--session-index`; no silent longest-session selection.
- [Emulator Windows x86 CI #42115803068](https://github.com/vorlocsev/virtualcar/actions/runs/42115803068): `build` and `native-routes` both **completed success**. Python unittest discover **188 tests passed**, including Stage44 eight groups; existing C/J2534, Windows DLL/exports, Go and native filter checks also passed. [VMware LAB package CI #42115803028](https://github.com/vorlocsev/virtualcar/actions/runs/42115803028): **build/package completed success**, NOT a guest run or client acceptance; prerelease step skipped.
- Research memo: `docs/research/p2-b9fb-identity-shape-audit.md`. Historical MY2005 SectorV client matcher 13/13 B9FB then Hardware/A3 no-RX ~5 s timeouts remains **separate** from XC90 V8 MY2009. A complete genuine client acceptance predicate for normal-mode/identity is **not** known. Read-only audit output always `vehicle_identity_verified=false`, `client_result=client_result_unknown`, `normal_mode_result=unknown`, `checksum_status=unknown`, `replay_approved=false`. A matched sample structure never constitutes a compatible CEM profile.
- **Next highest-priority Issue #4:** obtain one version-bound, read-only full client trace for XC90 V8 MY2009 with B9FB/A3/A6/B9F0, complete channel/baud/flags/CLEAR_RX, exact client parser outcome (acceptance/rejection), and hash/provenance. Without such capture, continue source-only safety tests and published-code study; do NOT invent E3/A3, vehicle configuration, VIN or CEM hardware IDs; no automatic Virtual Car release.

## Checkpoint 2026-11-06: Stage 43 ISO15765 extended-address guard and atomic RX pair, PR #51 merged

- **development squash commit:** `7f6b208d73f6eec2368b6c96c12b1ac30d473899`. [PR #51](https://github.com/vorlocsev/virtualcar/pull/51) merged into development; `main`, Dvinholm, P2 CEM data fixtures, and published Virtual Car releases remain unchanged.
- In **opt-in strict J2534 mode only** (`[Diagnostics] StrictJ2534Filters=1`, default `0`), unsupported `ISO15765_ADDR_TYPE=0x80` / five-byte addressing cannot silently fall through the standard UDS path: flagged ISO15765 filter returns `ERR_NOT_SUPPORTED (1)` before FilterID allocation and flagged ISO15765 TX returns `ERR_NOT_SUPPORTED (1)` with processed `NumMsgs` count; unflagged five-byte filter lengths still return `ERR_INVALID_MSG (10)`. This is an **explicit lack of support**, not an implementation of extended ISO15765 addressing.
- With `EmitIsoRxStart=1`, strict synthetic multi-frame reassembled response `START_OF_MESSAGE` + payload is now queued as an atomic two-slot unit: at 62/64 it fits, at 63/64 or 64/64 neither half enqueues, with queue_full/drop telemetry. Legacy mode and non-segmented responses retain prior behavior.
- **Eight new C host Stage43 groups passed**: explicit flags, five-byte guard, no TX-to-ECU fallthrough, standard single-frame unchanged, FIFO 62/63/64, recovery, independent channels. [Emulator Windows x86 CI #42111999646](https://github.com/vorlocsev/virtualcar/actions/runs/42111999646): build and native-routes both `completed success`; **native legacy 22/22, native strict 46/46, native strict_queue 19/19**, plus eight existing route groups. [VMware package CI #42111999666](https://github.com/vorlocsev/virtualcar/actions/runs/42111999666) completed success: package generation, **NOT VMware guest execution**; prerelease publication step skipped.
- Initial PR CI #42111711059 failed while compiling the *test harness* because PowerShell Add-Type treats an unused C# variable as an error. Fixed in the same PR at head `7b6a0466`; all checks passed on the corrected head. Do not attribute this initial test harness compile error to the DLL.
- **Evidence boundary:** real 5-byte ISO15765 transport, physical CAN CTS/STmin, authentic XC90 V8 MY2009 CEM discovery/normal mode, client SectorV/VDASH/VIDA acceptance, physical DiCE, and VMware guest runs remain unverified. No new OEM positive CEM response or donor VIN introduced.
- **Next:** return to Issue #4 evidence-bound P2 CEM normal-mode/identification gate, or a separate, tightly scoped native regression for concurrent ECU RX/FIFO telemetry if a specific reproducible defect is observed. Do not publish Virtual Car builds automatically.

## Checkpoint 2026-11-05: Stage 42 multi-ECU FC routing, PR #50 merged

- **development merge SHA:** `38756a7aa42e03f7efecb86e092fba840e6d25d9`. [PR #50](https://github.com/vorlocsev/virtualcar/pull/50) merged squash into development, based on previous Stage41 strict J2534 implementation. Source changes: `emulator/src/virtualcar.c`, host C tests, native J2534 PowerShell tests, strict-mode Russian documentation.
- **Only opt-in strict mode** (`[Diagnostics] StrictJ2534Filters=1`) changed. Default `legacy=0` unchanged, including prior P2 D2 B9FB read-only replay and no fabricated CEM A3/A6 response.
- Strict ISO15765 now rejects ambiguous existing FC filter RX/FlowControl CAN IDs or overlapping RX masks with **ERR_NOT_UNIQUE (0x18)** without consuming a FilterID. Filters remain independent per J2534 channel. For **synthetic reassembled** ISO15765 responses longer than seven UDS bytes, an exact 4-byte CAN ID mask and matching physical ECU FlowControl ID are required; functional `0x7DF` uses the responding ECU's physical request ID. Partial/wildcard masks can still authorize synthetic single-frame responses but not multiframe responses.
- [Emulator Windows x86 CI #42110198577](https://github.com/vorlocsev/virtualcar/actions/runs/42110198577): **build + native-routes completed success**. Eight explicit C host Stage42 groups passed, 22/22 native legacy checks, 46/46 native strict checks, including independent ECM `7E8→7E0` and CEM `72E→726` RX, duplicate FilterID rejection, wrong FC route blocking, functional dual-ECU fanout. Existing Python/Go, PE32 and J2534 export tests passed. [VMware LAB package CI #42110198413](https://github.com/vorlocsev/virtualcar/actions/runs/42110198413) **package build completed success only**; no VMware guest test.
- **Proof boundary:** this is a virtual preassembled UDS routing/FC authorization model, not physical CAN CTS/STmin/BS emission; no genuine DiCE or automotive bus behavior, VIDA/VDASH/SectorV acceptance, or XC90 V8 MY2009 identification is proven. No donor VIN, private captures or ECU dumps committed. `main`, Dvinholm and published Virtual Car releases not changed by this PR.
- **Next priority:** Issue #4 evidence-bound P2 MY2009 CEM normal-mode and identification, exact accepted client response predicate or one version-bound real read-only trace; do not synthesize CEM responses without evidence. Secondary transport work: test strict ISO 15765 addressing flags, masked single frames, queue overflow with concurrent ECU responses and actual synthetic FC state transition in laboratory only. No automatic Virtual Car release.

## Checkpoint 2026-11-05: Stage 41 StrictJ2534Filters, PR #49 merged

- **development merge commit:** `7a290d4f74d8a251fa0de0f82852ffed509f544a`. [PR #49](https://github.com/vorlocsev/virtualcar/pull/49) merged squash. `main`, Dvinholm and published Virtual Car releases not changed.
- Introduced optional `[Diagnostics] StrictJ2534Filters=1`, **default 0**. Existing legacy CAN/ISO15765 RX and P2 B9FB fixture behavior are preserved when disabled.
- In strict mode: CAN accepts PASS/BLOCK with ID + optional payload matching and rejects FC with `ERR_NO_FLOW_CONTROL`; ISO15765 accepts only `FLOW_CONTROL_FILTER`, requires a correctly formed `FlowControlMsg`, blocks RX without a matching FC filter, and suppresses START_OF_MESSAGE for rejected responses. CLEAR_MSG_FILTERS, full FilterID and disconnect/reconnect semantics retained.
- **Native Windows x86 verification:** [Emulator CI #42108537380](https://github.com/vorlocsev/virtualcar/actions/runs/42108537380), `build` and `native-routes` both **completed success**. Native filter contract: **22/22 legacy**, **27/27 strict**, including synthetic 20-byte VIN response delivered as a 24-byte `PASSTHRU_MSG` on ISO15765 only with a valid Flow Control filter; no donor VIN printed. Route checks 8/8; host C/J2534, Python, Go, PE32 validation also passed. [VMware LAB CI #42108537553](https://github.com/vorlocsev/virtualcar/actions/runs/42108537553) build/package **success**, **not** a guest VMware test.
- Scope limitation: ISO-TP UDS responses are preassembled inside the synthetic ECU; no actual hardware CAN Flow Control CTS/STmin/BS transmission, extended ISO15765 5-byte addressing, or real DiCE transport is implemented. This does **not** establish authentic XC90 V8 MY2009 ECU discovery or VIDA/SectorV/VDASH acceptance. Real P2 CEM A3/A6/B9F0 replies remain unimplemented without verified captures.
- New documentation: `emulator/README_STRICT_J2534_FILTERS_RU.md`; native tests in `emulator/tools/verify_native_filter_contract.ps1`.
- **Next priority:** evidence-bound read-only Issue #4 CEM P2 MY2009 normal-mode/identification predicate; in parallel extend native strict isolation with payload filtering / multiple ECU response IDs and test FC handling in the **actual application transport** before claiming full ISO-TP Flow Control compatibility. No automatic Virtual Car release.

## Checkpoint 2026-11-05: P3 raw CAN / ISO15765 RX format, PR #47 merged

- **development HEAD после PR #47:** `626a65aa0be0e7405adc763ce28fc34e860f5b20`. [PR #47](https://github.com/vorlocsev/virtualcar/pull/47) merged squash from `fix/p3-f114-transport-format-evidence-20261105` into development. `main`, Dvinholm, выпущенные Virtual Car сборки не менялись.
- В `emulator/tools/audit_j2534_discovery.py` подтверждённый кодовый пробел закрыт: сырые ISO-TP SF/FF на канале `ISO15765` распознаются как `unverified/p3_can_pci_on_iso15765_channel`; уже собранный `62 F1 14` без PCI на `CAN` как `unverified/p3_uds_without_pci_on_can_channel`. Это свидетельствует о несоответствии формата данных и метаданных, **не доказывает дефект ECU**. В P3 дополнительно проверяются противоречивые RX protocol/baud, TX indication и некорректный START_OF_MESSAGE.
- Добавлены **8 синтетических тестовых групп** `emulator/tests/test_audit_p3_mode_boundary.py`: корректные одиночные/многокадровые ответы, SF/FF в неправильном режиме, явно конфликтующие RX-метаданные, индикации J2534, настоящий неверный CF, повтор `F114` (PR #46) и приватность.
- [Emulator Windows x86 CI #41977369404](https://github.com/vorlocsev/virtualcar/actions/runs/41977369404) **completed success**: C/J2534 native code, Python tests, Go, Windows x86 DLL/GUI, native-routes. [VMware LAB package CI #41977369479](https://github.com/vorlocsev/virtualcar/actions/runs/41977369479) **completed success**: сборка и упаковка, не гостевой VMware run. Новых релизов нет.
- **Issue #4 остаётся OPEN**. Причина старого `partial_rx/invalid_iso_tp_framing` в исходном SectorV клиенте ещё не доказана; последние подтверждённые пользовательские VDASH native-данные не содержат повторной пары `22 F1 14`. Следующий критерий: version-bound один реальный read-only LAB capture двух идентичных запросов с контекстом protocol/channel/RxStatus/ExtraDataIndex/CLEAR_RX, сравнить с настоящей DLL. Без исходной трассы нельзя утверждать успешную CEM идентификацию и нельзя придумывать ответы A3/A6/B9F0.


## Checkpoint 2026-11-05: F114 retry attribution, PR #46 merged

- **development HEAD после PR #46:** `d3f50c814a245ec0534265ea178ec6eb6f384ce2`. [PR #46](https://github.com/vorlocsev/virtualcar/pull/46) merged squash; branch `fix/p3-f114-retry-attribution-20261105` была основана на `development`.
- Изменён только `emulator/tools/audit_j2534_discovery.py` и добавлен `emulator/tests/test_audit_f114_retry.py`. Если `22 F1 14` повторён на том же канале до терминального ответа первого запроса, следующий транспортно корректный ответ `62 F1 14` помечается `unverified / identical_f114_retry_unattributable` вместо необоснованного `delivered`. Явные CLEAR_RX, завершённый первый ответ, иной канал/DID и реальные ISO-TP ошибки сохраняют отдельный статус.
- Восемь синтетических групп тестирования: повтор ISO15765, прерванный raw CAN, сброс RX, другой канал, завершённый предыдущий запрос, иной DID, неверный CF, NRC 0x78 + privacy. В исходниках нет VIN, секретов и донорских данных.
- **CI HEAD PR #46:** [Virtual Car Emulator Windows x86 #41976097550](https://github.com/vorlocsev/virtualcar/actions/runs/41976097550) **success** (C J2534, Python regression, Go, Windows x86, native-routes); [VMware LAB package #41976097418](https://github.com/vorlocsev/virtualcar/actions/runs/41976097418) **success** (package build only, НЕ реальный запуск в гостевой VMware).
- **Ограничение:** корневая причина ранее наблюдавшегося `partial_rx / invalid_iso_tp_framing` не установлена. Нельзя доказывать по логическому request_id, что второй идентичный запрос получил именно свой ответ. В текущем этапе не выполнялись SectorV/VDASH, виртуальная машина или физический J2534, не менялись `virtualcar.c`, INI, DLL и ECU-ответы. Не выпускать Virtual Car build как release автоматически.
- **Следующее действие, Issue #4:** при наличии исходного локального обезличенного LAB-снимка с двумя `22 F1 14` провести дифференциальную проверку `CAN` raw ISO-TP и `ISO15765` собранного UDS, включая RX flags/ExtraDataIndex/канал/очистки/время. Без такого снимка продолжать только синтетические тесты и исследование доказательных P2 CEM сообщений, без фиктивных ответов.

## Текущая рабочая ветка: VDASH offline evidence (02.11.2026)

- По присланному пользователем `docs/research/VDASH_RESEARCH_HANDOFF.md` подготовлен отдельный этап `feature/vdash-offline-evidence` от development **`ee9e2cd66d2da9ea2087605f6ea06fc4ecd2ca83`**. PR/HEAD/CI сверять live; VDASH handoff требует оставить PR для review без автоматического merge. Main/Dvinholm/опубликованный prerelease не менять.
- PR #38 research уже merged: `ee9e2cd`; [Emulator #41393643625](https://github.com/vorlocsev/virtualcar/actions/runs/41393643625) и [cross-build #41393643578](https://github.com/vorlocsev/virtualcar/actions/runs/41393643578) success. Его docs-only source HEAD не запускал CI по path filters.
- `docs/research/VDASH_PROTOCOL_EVIDENCE.md` разделяет Handoff/static 2.5.115.79, reported runtime 2.0, SectorV и donor claims. Proprietary binary/IL report и исходный VDASH run в этом этапе не перепроверены; методам GetVin/GetConfig и HTTP Data не назначен CAN смысл. RxStart size4/index0 и VIN size24/index24 подтверждены текущим source/synthetic test, не историческим запуском VDASH.
- Existing discovery audit получил opt-in `--include-obd`: узкие 09 02/49 02 01 и 18DB33F1:3E80, отдельные start indications, source-order/repeat evidence, strict transport boundaries, metadata-only JSON и client_result_unknown. Восемь synthetic групп; локально 164 Python tests OK, 1 expected native-DLL integration skip. Без флага прежняя область/схема; DLL/профили/RX не меняются. Реальных VDASH/VMware/физических запусков нет.
- Следующий материал для объяснения пустого ECU list: связанный полный actual-client read-only trace от Open до UI outcome либо подтверждённый parser/executor predicate той же версии. Свидетельства разных клиентов/версий не объединять; новых положительных CEM fixtures нет. Уточнена прежняя формулировка: ECM7A A6 вне A6 allowlist, но B9F0 target7A распознаётся после поддерживаемого преобразования формата.

## Предыдущий checkpoint: публичное исследование после PR #36 (02.11.2026)

- База этапа `0db3f413bb1d2ae8d626b490d2d30859b3227890`: PR #34–36 уже merged, [Emulator #41392530265](https://github.com/vorlocsev/virtualcar/actions/runs/41392530265) и [cross-build #41392530215](https://github.com/vorlocsev/virtualcar/actions/runs/41392530215) success. Ветка `docs/p2-readonly-provenance-followup`; актуальный PR/merge/CI сверять по GitHub.
- В `docs/research/p2-public-capture-followup.md` добавлены авторские Jagrullar ECM AE11/B9F0/A6 выдержки с происхождением, ограниченной последовательностью и восемью проверками. Они не показывают CEM startup, normal-mode predicate или MY2009 compatibility. Перепечатка Swedespeed не второй capture; оригинальный permalink не найден. HTML форума недоступен (403), SHA отсутствует и не выдуман.
- Четыре официальные HTML страницы VIDA 321US04 сохранены/хешированы, manifest 63→67. Новое условие оценки эталона: VIDA может использовать прежний readout; требовать свежую запись TX/RX и подтверждение нового чтения. Это методика сравнения, не условие SectorV. Поддержка forum text проверена: 0 transactions означает неподдерживаемый формат/CEM scope, не RX=0.
- Следующий шаг Issue #4 ограничен опубликованным полным P2 сеансом или точным predicate SectorV. Повторный широкий поиск одноимённых проектов/неизменённый VMware scan не заменяет доказательство. Новый VDASH handoff описывает отдельный набор ранее сообщённых результатов; он не доказывает SectorV gate и не меняет пользовательский приоритет публичного исследования. Эмулятор/fixtures не изменены; main/Dvinholm/prerelease не трогать.

## Предыдущий checkpoint: VMware LAB preflight packaging (02.11.2026, PR #36)

- **PR #36** [include J2534 preflight in VMware LAB](https://github.com/vorlocsev/virtualcar/pull/36) merged squash into `development` at **`45df9b053987258521aa8a8778e1663add1d3be6`**. Exact PR HEAD `e6987437417a75539bdcd10c4e0ced21c5bd0648`: [VMware LAB package CI #41380338340](https://github.com/vorlocsev/virtualcar/actions/runs/41380338340) **completed success**, [Windows x86 native DLL CI #41380338485](https://github.com/vorlocsev/virtualcar/actions/runs/41380338485) **completed success**.
- Closed-allowlist VMware ZIP now includes `tools/audit_j2534_connect.py` and `README_P3TOOL_J2534_PREFLIGHT_RU.md`. Package test group #1 explicitly verifies these entries; 8 original group checks including SHA-256 and synthetic/no-CEM-fixture remain. `emulator/README_VMWARE_LAB_RU.md` has exact PowerShell command. This corrects an overlooked packaging hole in PR #35; no behavioral changes to DLL/ECUs in PR #36.
- After extracting **new CI artifact only**, run `py -3 .\\tools\\audit_j2534_connect.py "$env:TEMP\\SectorVVirtualCar.log" --output "$env:USERPROFILE\\Desktop\\j2534-connect-audit.json"` from archive root. Use a new filename if existing. Review JSON before sharing; do not share raw text log. Earlier vmware-lab-2026-11-01 prerelease remains unchanged, without these files and telemetry. No physical-J2534/VMware guest validation.
- **Next:** Issue #4 authentic P2 MY2009 read-only CEM identification/normal-mode evidence; a fresh VMware connect report from verified new DLL may help separate adapter protocol failures from missing ECU fixture. Do not alias undocumented P3Tool vendor modes blindly. `main`, Dvinholm, draft PRs #2/#12/#15 unchanged. Post-merge development CI separately verify.

## Актуальный checkpoint: P3Tool J2534 preflight (02.11.2026, PR #35)

- **PR #35** [P3Tool J2534 read-only preflight](https://github.com/vorlocsev/virtualcar/pull/35) merged squash into `development` at **`96e78ec5873821e1868ccf2802ebc8a32980fa18`**. Exact PR HEAD `fc3f0f64916f85a38a00efc565f8967390ff28ec`; [VMware LAB package CI #41380046765](https://github.com/vorlocsev/virtualcar/actions/runs/41380046765) **completed success**; [Windows x86 emulator / native DLL routes CI #41380046733](https://github.com/vorlocsev/virtualcar/actions/runs/41380046733) **completed success**. Post-merge development CI separately verify.
- Source: user-uploaded `3.zip/P3Tool/p3tool.exe`, verified SHA-256 `908bbbf4a14fbde97404fe8a95bbca8c988e43a3545237daec3842048d235719`. IL static report indicates P3Tool 0.13.7.0 calls `PassThruConnect` equivalents for standard 5/6, provider-specific 0x8004/0x8005/0x10000001, numeric flag `0x20000000` on 125k. This **does not** establish which path a connected client will use, or any P2 OEM compatibility.
- DLL now logs exact `J2534 Connect result protocol/flags/baud/status (BE)` for successful/failed attempts and `J2534 SET_CONFIG channel/parameter/value/applied (BE)` to distinguish `DATA_RATE` actually applied from accepted-but-ignored `LOOP_BACK`, `BIT_SAMPLE_POINT`, `ISO15765_BS`, `ISO15765_STMIN`, `J1962_PINS`. Unknown SetConfig param and value redacted; no new CAN RX, protocol alias, J2534 return-code change, CEM positive response, PIN or EEPROM handling.
- Added `emulator/tools/audit_j2534_connect.py` (allowlisted aggregate JSON, no VIN/frames/PID/path/host) with eight Python groups, eight native C groups, and [Russian VMware instructions](emulator/README_P3TOOL_J2534_PREFLIGHT_RU.md). Published `vmware-lab-2026-11-01` prerelease unchanged and does not contain PR #35. Physical adapter and new VMware guest test **not performed**.
- **Next:** Issue #4 real P2 read-only identification/normal-mode evidence with exact accepted client response, or perform fresh controlled VMware connect preflight with new CI DLL. Do not map P3Tool P3 protocol IDs to P2 ECU identity without evidence. `main`, Dvinholm and draft PRs #2/#12/#15 unchanged. No release published for this PR.

## Актуальный checkpoint: Volvo P2 Informer CAN observer-only (02.11.2026, PR #34)

- **PR #34** [source-bound Volvo P2 Informer probes](https://github.com/vorlocsev/virtualcar/pull/34) merged squash into `development` at **`251f6b2349266a023dac5222311019e17da3f9e9`**. Exact PR HEAD **`f30e277c8eb85cd5c1e3555b486e71b1f35bf435`**: [Emulator Windows x86, native route regressions #41375922257](https://github.com/vorlocsev/virtualcar/actions/runs/41375922257) **completed success**, [VMware LAB package CI #41375922284](https://github.com/vorlocsev/virtualcar/actions/runs/41375922284) **completed success**. First red builds were fixed before merge (different TCM padding and expected legacy P3 0x726 F190 attribution).
- Public source reviewed: [drpioneer/Volvo-P2-informer `main@9cd3a6f603915e074ac28c73eccec6b7473e8297`](https://github.com/drpioneer/Volvo-P2-informer/tree/9cd3a6f603915e074ac28c73eccec6b7473e8297), source says XC90 **2.5T MY2011**, *not* OEM B8444S MY2009 proof. Independent observer recognizes exact read-only TX shape `03 22 F1 90 00 00 00 00` on P2 LS 125k / CAN 0x000FFFFE, and five module-family request selector groups (ECM/TCM/DEM HS 500k; REM/CCM LS 125k). Six allowlisted `P2INF_*` tokens supplement existing 20 D2/P3 labels in backend JSONL, with strict baud/protocol, raw payload length/selector guards and Python spoof rejection. **No CAN RX changes, B9FB fixtures, CEM positive replies, ECU route claims, or real vehicle identity**. Details `docs/research/p2-informer-observer.md`.
- Eight native C test groups and eight Python tests ensure metadata-only classification, wrong transport/baud, 11-bit/P3 noninterference, no invented RX, privacy, legacy D2 probe coverage. Native routes verified in PR CI. No VMware guest test performed for PR #34; published `vmware-lab-2026-11-01` prerelease remains unchanged and does **not** contain PR #34 changes. No new release published.
- **Issue #4 remains OPEN.** Higher-priority unresolved need: proven complete P2 read-only CEM MY2009 identification/normal-mode preparation, exact accepted response predicate or suitable complete real trace. Do not turn P2 Informer 2.5T request observations into positive A3/A6/B9F0/B9FB data. `main`, Dvinholm and draft PRs #2/#12/#15 unchanged. Post-merge development HEAD CI check separately after this docs update.

## Актуальный checkpoint: опубликованный VIDA prefix и offline parser (02.11.2026)

- База этапа — development `b12a4d84b07a9ff6051fa649478fed2da60198c7`, PR #32 merged; CI [Emulator/native x86 #41361756276](https://github.com/vorlocsev/virtualcar/actions/runs/41361756276) и [cross-build #41361756233](https://github.com/vorlocsev/virtualcar/actions/runs/41361756233) success. Ветка нового этапа: `fix/audit-vida-j2534-format`; её PR/merge SHA и CI сверять по GitHub.
- В боковой FUNK3_S80 найден подлинный опубликованный VIDA2013A J2534 log (610158 bytes, SHA в manifest). Соседний файл подписан S80 2007, но автомобиль каждого файла независимо не установлен; не назначать ему S60 MY2009 из README. Prefix 1–2040 содержит только 181 UDS 22 и 10 TesterPresent; с 2041 начинается RoutineControl, эта часть не используется как обычное обнаружение. CEM F114: 0x726→0x72E, ISO15765/500k/11-bit, 258 UDS bytes/384ms; это собранное сообщение, не один CAN frame и не совместимая MY2009 fixture. Предикат SectorV normal-mode всё ещё неизвестен.
- Исправлен доказанный пробел offline text audit: раньше VIDA comma-byte/call/thread format давал 0 transactions. Теперь выбранный prefix даёт 14 CEM reads: delivered=11, negative_response=3, parse_errors=0. Восемь synthetic групп; 140 Python tests OK, 1 expected host native-DLL skip. Точный MY2005 PR30 suffix 91852 bytes: все 37 transactions/counts/parse_errors равны базе. DLL/профили/RX не меняются; нового VMware run нет.
- В manifest 63 уникальных public files. Полностью проверены 17 P2 CSV (1338607 rows; выбранных diagnostic IDs=0 до фильтра) и восемь .trc неизвестной Volvo 2013 (1262578 rows; IDs=0). Timestamps/baud/Dir для неподтверждённых форматов не выдумывались. Подробности — `docs/research/p2-vida-published-prefix.md`.
- Следующая задача Issue #4: достоверный полный P2 read-only scan с provenance/route и наблюдаемым переходом клиента через normal-mode preparation либо опубликованное точное условие клиента. Не добавлять предполагаемые E3/E6/258-byte UDS replies и не повторять прежний VMware scan без нового evidence. Main/Dvinholm/prerelease не менять; raw/VIN остаются вне Git.

## Предыдущий checkpoint: дополнительный поиск публичных P2 captures (02.11.2026)

- Кодовая база — development `625b09a366a6ae2a5d39fb854f4e69f5b9384008`, PR #31 merged. CI [Emulator/native x86 #41359332645](https://github.com/vorlocsev/virtualcar/actions/runs/41359332645) и [cross-build #41359332653](https://github.com/vorlocsev/virtualcar/actions/runs/41359332653) success. Этот следующий этап меняет только research docs и handoff; актуальный docs HEAD/CI сверять по GitHub.
- По уточнению пользователя продолжать именно поиск опубликованных данных. Исходник/успешный сеанс у пользователя повторно не запрашивать без новой причины. Проверены новые public candidates, добавлены 20 SHA-256 (36 всего); см. `docs/research/p2-public-capture-followup.md`. Блог XC90 MY2009 содержит адреса/пассивные выдержки, не полный scan. CANLogger big.logdata: 41 761 корректный SLCAN-подобный record, 27 IDs, проверяемых D2/P3 diagnostic IDs=0; baud/direction/timestamps не угаданы. Нового подтверждённого CEM response нет.
- В уже существующем приватном main client log PR30 подтверждено: один VIN read target50 получил matched=13/observed=13/ignored=0. Затем Hardware-session target50/500k и target40/125k: observed=0, elapsed=5000/5001 ms, Hardware TimeoutException. A3 TX 7/8 согласуются по порядку/маршрутам; A3 TX13 повторяет operands, но его точный accepted-response predicate не известен. Не считать ранний Hardware exception доказательством причины отдельного UI normal-mode warning. Client wall clock и backend QPC не склеивались; PIN-операции не используются как эталон.
- Следующая задача Issue #4: подходящий опубликованный успешный read-only P2 scan с route/connect metadata и наблюдаемым переходом клиента через Hardware/normal-mode preparation. Кодовые изменения допустимы при конкретном дефекте либо подтверждённой совместимой записи; не добавлять предполагаемый E3/E6 и не повторять прежний VMware scan без нового evidence. Raw files/VIN/приватные operands остаются вне Git. Main/Dvinholm/prerelease не меняются.

## Предыдущий checkpoint: offline A6/E6 validator (02.11.2026)

- База этого этапа — development `c993844cafb24fa73d07a9da5fd3dbd036d08f46`; итоговые PR/merge SHA и CI сверять по GitHub. Ветка этапа: `fix/audit-d2-a6-single-frame`. Новый код меняет только Python evidence audit; исходник DLL, ECU responses и профили остаются прежними.
- Полный single-frame E6 теперь сопоставляется с формой `CD target A6 identifier 01`: известный CEM CAN ID candidate, target/identifier echo, declared length, data-record byte и предоставленный channel/protocol/baud context. В JSON не выводятся identifier/value. Значения ignition/identity/normal-mode не интерпретируются; delivered означает только transport. Другие requests, E3 и multipart/negative A6 не становятся delivered. См. ограничения в `emulator/README_DEV31_EVIDENCE_RU.md`.
- Восемь новых synthetic test groups. Локально 132 Python tests OK, один expected host-C integration skip; C suite и native x86 проверяются CI. Старая база не проходила новую регрессию. Для нормализованной опубликованной S80 MY2002 request/reply выдержки теперь RX=1/delivered; неизвестные channel/protocol/baud/window не заполняются.
- Точный суффикс прежнего MY2005 VMware run PR #30 повторно разобран offline: все 37 распознанных transactions/counters/parse_errors совпали до/после; raw source и старый prefix не изменены. Два A6 всё ещё без RX; новый SectorV/VMware scan не выполнялся.
- Следующая задача Issue #4 — доказать конкретное условие SectorV normal-mode preparation по подлинному успешному read-only CEM сеансу либо исходному описанию условия клиента. В исследованных публикациях нет сопоставимой непрерывной записи P2; положительные CEM responses по предположению не добавлять. MY2005 local tests разрешены пользователем, но не доказывают MY2009 compatibility. Не повторять неизменённый VMware scan как замену отсутствующему evidence.

## Предыдущий checkpoint: P2 research и PR #29/#30 (02.11.2026)

- **Кодовая база development после PR #30:** `c44af9972bad1b469f8d3387198ee99e9fa6f555`. Текущий HEAD и post-merge Actions сверять по GitHub; обновление этого handoff меняет только документацию.
- **PR #29** объединён squash: `ccc475167eedf857106a114d6f287404e9a163d1`. Текстовый аудитор распознаёт полные prefixed D2 A3/A6, не публикуя параметры; восемь новых групп. **PR #30** объединён squash: `c44af9972bad1b469f8d3387198ee99e9fa6f555`. Общая проверка формы в DLL принимает CA–CF/known CEM target/полную declared length; malformed frames не получают эту метку. Только `unimplemented_probe/no_response`, без новых ECU RX.
- CI объединённого HEAD PR #30 `55510cb6ffc11ded9bda66c3075aebdd6d7bc8b0`: [Emulator x86 + native-routes #41357702051](https://github.com/vorlocsev/virtualcar/actions/runs/41357702051) и [VMware LAB #41357701994](https://github.com/vorlocsev/virtualcar/actions/runs/41357701994) success. Локально combined Python suite: 124 tests OK, 1 expected skip; C MSVC x86 host suite выполнен отдельно и прошёл. C source blob `ec93441396f80998e4ecb322044f49c1477b422d` совпадает с испытанным в VMware PR #30 source.
- **Отдельный MY2005 read-only run PR #30 выполнен:** SectorV 1.1.0/VMware20,1; загруженная DLL из CI #41329015042 подтверждена по пути модуля и SHA-256. Два сохранённых log offsets и SHA исходных префиксов выделяют ровно этот run: 46 TX из одного процесса / 8 внутренних connection sessions, invalid=0; delivered=3, no_fixture=23, unsupported=20, conflicts=0. Это один UI run, не восемь независимых тестов.
- Оба CD/50/A6 теперь CEM/unimplemented/no-RX, текст независимо фиксирует read timeout. Первый A6 запрашивает 1A04 перед сообщением о неопределённом положении зажигания; после закрытия сообщения следует A3. Второй A6 в конце запрашивает D0D1, назначение не установлено. B9FB50: три доставки по 13 кадров, dequeued=39; B9FB40: пять no_fixture. UI: 12,5 V, 24 модуля, на связи 0; «CEM не подтвердил подготовку обычного режима». ECU identity и MY2009 compatibility не подтверждены; DTC=0 без связи не означает отсутствие ошибок. Подробности: `emulator/README_DEV31_EVIDENCE_RU.md`.
- **PR #28** research объединён: `fa3c12982e6f219de07e52648738f59f8125692b`. Отчёт `docs/research/p2-readonly-discovery-evidence.md` содержит восемь проверок, source table, ограниченную chronology и 16 проверенных SHA-256. S80 MY2002 VIDA даёт отдельные read-only примеры; полного подходящего непрерывного P2 scan среди проверенных источников нет. Jan Jansen — V50/P1 с предположением об E6; ссылающийся на него код не является независимым capture. Нельзя добавлять по этим примерам MY2009 CEM responses.
- **Следующая точная задача Issue #4:** offline A6/E6 RX validator пока не поддерживается. Нормализованная опубликованная S80 A6/1A04 request/reply выдержка распознаёт TX, но даёт rx_frames=0/off_route_rx=1/unverified; воспроизводимый пример есть в research report. Допустим отдельный связанный PR с 6–8 группами проверки target/identifier/length/route и CI, без E3/Security Access и без изменений ответа DLL. Этот пробел аудитора не объясняет настоящий RX=0 VMware-сеанса. Доказательство normal-mode gate всё ещё требует успешного сравнимого сеанса CEM или точного условия клиента.
- Пользователь разрешил локальные read-only тесты с MY2005. Это не разрешение на programming/reset/security и не MY2009 evidence. После run SectorV закрыт, прежняя J2534 registration восстановлена. Приватные профили/VIN/raw logs остаются вне Git. Main, Dvinholm и опубликованный VMware prerelease не менялись.

## Архив checkpoint: PR #25 и MY2005 read-only run (01.11.2026)

- **PR #25** `fix/p3-f114-missing-cem-evidence` объединён squash в `development`: merge SHA `c7660645e8f1a666201c2fb27f0c9fcc6148fa40`. Exact-HEAD PR checks и post-merge checks успешны: Emulator Windows x86 #41323997651/#41324993934 (включая настоящий x86 DLL verifier), VMware package #41323997656, cross-build #41324993954. PR workflow publication step **skipped**; опубликованный VMware prerelease не менялся.
- При точном ISO15765 запросе `22 F1 14` к P3 IDs `0x726` или `0x18DA50F1`, если текущий профиль не содержит соответствующего ECU, backend фиксирует маршрут CEM и `unimplemented_probe/no_response`; RX не генерируется. Настроенный ECU и произвольные/искажённые запросы сохраняют прежнюю обработку. Это profile-specific evidence, не вывод о MY2009 CEM.
- Сверена обезличенная MY2005 SectorV 1.1.0 сессия, выполненная до PR #25: 11 запросов / 7 сессий / invalid=0; B9FB target 0x40: 5 `no_fixture`, target 0x50: 2 `delivered`; A3: 2 `unimplemented_probe`; P3 F114: 2 прежних `unhandled_request`; конфликтов=0, RX dequeued=26. Клиент не подтвердил normal mode, reachable ECU=0, ECU identity не подтверждена. `delivered` означает только J2534 transport.
- Локально подготовлен отдельный артефакт из CI run #41324993934, commit `c766064`, SHA-256 `f24fca7144bf8415b16e3ed2ccb9a86cabf539b72622b7dc8a0ae12322c6c2aa`. Тестовый MY2005 профиль остаётся только локально: 13 кадров сохранены для target 0x50 B9FB, target 0x40 пуст, остальные P2 response fixtures выключены, passive traces/CAN выключены, telemetry включена. Приватный профиль, VIN, кадры и JSONL в GitHub не копировать.
- **Post-PR #25 VMware run завершён:** SectorV 1.1.0 подключился к выделенной виртуальной J2534 регистрации с локальным MY2005 профилем (12,5 V), выполнил полный read-only scan 24 блоков и отключён. Клиент сообщил `CEM did not confirm normal-mode preparation`; доступных ECU=0, DTC=0, identity не подтверждена. Программирование и reset не запускались.
- Обезличенный backend suffix после сохранённого префикса: 46 запросов / 8 сессий / invalid=0; `delivered`=3, `no_fixture`=23, `unsupported`=20, `unverified`=0. `delivered` — только J2534 RX delivery. B9FB target `0x40`: 5 `no_fixture`; target `0x50`: 3 транспортные доставки. Все шесть прежних route-only конфликтов не повторились в этой сессии; это не переписывает историческое evidence.
- P3 F114: отдельный 11-bit CAN запрос к `0x726` остался `UNHANDLED`; exact ISO15765 запросы к `0x726` и `0x18DA50F1` получили маршрут `CEM` с `unimplemented_probe/no_response`, без RX. Это подтверждает telemetry-классификацию PR #25 на MY2005 профиле, не поведение MY2009 CEM.
- Приватный профиль, VIN, raw J2534/backend logs и payload не включены в GitHub. После теста SectorV закрыт, J2534 registration возвращена к предыдущей PR22 DLL; `main`, Dvinholm и опубликованный VMware prerelease не менялись.
- **Следующий блокер Issue #4:** для улучшения B9FB/MY2009 discovery нужен подлинный совместимый MY2009 CEM capture/fixture с provenance и маршрутом. Не переносить MY2005 target `0x50` fixture на `0x40`, не добавлять synthetic positive replies и не заявлять MY2009 identity по этому запуску. Подтверждённое изменение PR #25 остаётся в `development`; следующий кодовый этап должен опираться на новый аутентичный capture или конкретный дефект в исходниках, а не на недостающие ответы.

## 1. Задача и границы

- Проект: **Virtual Car**, автономный Windows **x86** эмулятор Volvo P2 через J2534 PassThru DLL + Go-приложение управления. Цель: обнаружение виртуального **XC90 V8 MY2009** и чтение VIN/идентификаций ECU через диагностический клиент в VMware.
- В рамках текущего этапа только **read-only лабораторная диагностика**. Никаких программирований ECU, изменения конфигураций, Security Access, иммобилайзера или поддельных положительных ответов.
- **Dvinholm** — другой проект и другой репозиторий, его не трогать. В Virtual Car пользовательские логи могут содержать имена SectorV/VDASH: это имена тестовых клиентов, не названия Dvinholm.

## 2. Где исходники и как читать историю

| Путь в development | Содержимое |
| --- | --- |
| `emulator/src/virtualcar.c` | Основной пользовательский исходник настоящей J2534 DLL **v0.3.6.6**, обновлённый в dev28 |
| `emulator/src/p2core/` | Наблюдатель CEM/D2, маршрутизатор HS/LS и мост с J2534 |
| `emulator/control/` | Go Control.exe; `p2audit/` предупреждает об отсутствующих P3 CEM маршрутах |
| `emulator/tools/import_p2_trace.py` | Строго ограниченный импорт D2 B9F0/B9FB/B9FC, с проверкой последовательности |
| `emulator/tools/analyze_can_csv.py` | dev30: read-only статистика SavvyCAN CSV, **без** подготовки CAN-replay |
| `emulator/tests/` | C/J2534 и Python протокольные регрессии |
| `proxy/`, `cmd/oneclick/` | **Отдельный J2534 прокси/трассировщик dev26**, не заменяет эмулятор |
| `docs/ROADMAP.md`, `docs/research/` | План и результаты исследования ранних P2 CAN, не подтверждённые для MY2009 |
| `AGENTS.md`, `docs/CHAT_GITHUB_WORKFLOW_RU.md` | Требования к PR, проверкам, безопасности и кратким отчётам |

Источником истины является код GitHub `development`, а не прежние ZIP-архивы dev23–dev30 и не рассказ предыдущего чата.

## Текущая точка: импорт D2 и проверенный VMware сеанс (01.11.2026)

- Исправление импортера: новый output без перезаписи исходного log/profile, существующих файлов и их aliases; точное однокадровое F9/opcode либо 7F B9 эхо согласовано с DLL. Восемь новых групп, локально 14 тестов. Статус задачного PR/CI проверять по GitHub. См. `emulator/README_IMPORT_SAFETY_RU.md`.
- Среда локальных native тестов подтверждена как VMware (VMware20,1). Native x86 регрессия прошла восемь групп; опубликованная старая DLL отклоняется negative control.
- Read-only SectorV 1.1.0 проверен через новую виртуальную регистрацию: подключение/12,5 В подтверждены, VIN не получен. Только эта попытка: 13 запросов / 6 сеансов / invalid=0, B9FB no_fixture=10, P3 F114 unsupported=2, wrong-baud=1, RX=0, conflicts=0. Сеанс отключён; старый префикс backend сохранён.
- Локально найдена частная MY2005 fixture target 50 B9FB, 13 кадров. Отдельный native READ128 replay сравнил все кадры побайтно: queued/dequeued=13, drops/conflicts=0, delivered — только транспорт. Original private INI и основной backend не изменены. Содержимое фикстуры/VIN/логи в GitHub не переносить. Совместимость с MY2009 не подтверждена; активный профиль не переключать автоматически.
- Следующая задача Issue #4: получить подлинную совместимую CEM запись целевого MY2009 с происхождением/маршрутом. Не повторять synthetic упаковку или тесты как замену отсутствующим данным, не придумывать положительные ответы. Main, Dvinholm и опубликованный prerelease не менять.

## Следующий этап: native x86 route regression (01.11.2026)

- Новый локальный backend audit: 13 запросов / 6 сеансов / invalid=0, B9FB no_fixture=10, P3 F114 unsupported=2, strict wrong-baud unsupported=1; conflicts=0, unattributed=0. Старые шесть silent ECM запросов не наблюдались: это не полная VMware-проверка исправления PR #22.
- Добавлены `emulator/tools/verify_native_routes.ps1` и `verify_native_routes.py`: восемь групп на настоящей x86 DLL через LoadLibrary/stdcall, отдельный synthetic профиль и отдельные журналы, без регистрации адаптера. Native Windows CI запускается после cross-build; статус финального PR/HEAD проверять в GitHub.
- Локально DLL PR #22 проходит; опубликованная исходная DLL отклоняется по старому route conflict в negative control. В отчёте identity/client acceptance остаются false. Подробности и команды: `emulator/README_NATIVE_ROUTE_CHECK_RU.md`.
- Следующая практическая задача Issue #4: выполнить обе команды native regression в гостевой Windows, затем отдельно проверить диагностический клиент. Для продвижения по B9FB всё ещё нужны подлинные совместимые фикстуры; не добавлять положительные CEM ответы.

## VMware backend audit: PR #22 (01.11.2026)

- Проверенный код: [PR #22](https://github.com/vorlocsev/virtualcar/pull/22), code HEAD `d4cd882263565fd7fb40e3e89a9d6e20acc7f3c9`, база `ad333635d37fffea651733745af5f1ce3f35d2ba`. Состояние интеграции и финальный SHA документационного обновления сверять по GitHub. На code HEAD [Emulator CI #41309278841](https://github.com/vorlocsev/virtualcar/actions/runs/41309278841) и [VMware packager #41309278839](https://github.com/vorlocsev/virtualcar/actions/runs/41309278839) **success**; публикация prerelease **skipped**. CI финального HEAD проверять отдельно.
- Исправлены противоречивые маршруты физического silent completion (ECM/CEM → ECU_OTHER), дополнительного D2_Node и functional fanout. Ответы на шине не добавлены. Аудитор выводит `observed_routes` и `evidence_conflicts`; исторические конфликты остаются unverified. Восемь групп C/Python регрессий, в том числе настоящая цепочка C-emitter → Python-auditor; локально полный MSVC x86 host suite и 44 Python-проверки.
- Исходный приватный backend JSONL найден локально и повторно проанализирован: **38 запросов / 14 сеансов / invalid=0**, no_fixture=20, unsupported=6, unverified=12. Все шесть inconsistent_route_or_channel — **только route**, ECM/ECU_OTHER. Для каждого подтверждена цепочка TX UNKNOWN → route_selected ECM → terminal ECU_OTHER/no_response; channel/protocol/baud не расходятся. Сервис этих запросов не маркирован. Шесть explicit_no_response также остаются без известного сервиса; это не доказательство A3/A6/B9FB.
- 20 B9FB без фикстуры соответствуют пустым CEM D2 fixtures опубликованного synthetic профиля; ещё два target 50 на 250 kbit/s отклонены strict routing. Четыре P3 0x726/F114 остаются unsupported при профиле только с ECM. Никакие CEM ответы/узлы автоматически не добавлять.
- **Следующая задача: Issue #4**, новый read-only VMware сеанс с CI сборкой PR #22: проверить отсутствие новых конфликтов меток. Для B9FB отдельно нужны подлинные совместимые fixtures; отсутствие конфликта не означает успешную идентификацию. Полный пользовательский журнал, профиль, payload и исходные request/session ID в GitHub не публиковать. Новый обезличенный аудит остаётся локально в workspace `.cache/backend-audit-route-details.json`.
- Main, Dvinholm, draft PR #2/#12/#15 и опубликованный VMware prerelease/tag/assets не менять. Новая DLL в VMware и физический J2534 после исправления **не проверены**.

## VMware LAB prerelease 2026-11-01 (PR #21, verified)

- **PR #21** `feature/vmware-readonly-release-package → development` merged squash at `f2eb76e8f19731239d93dec229d2eed487c5ca27`. Exact PR head `f59d7ce5f9c8ec3c7a2c4e4648f997a52e2dc2bf`, [Emulator CI #41305708695](https://github.com/vorlocsev/virtualcar/actions/runs/41305708695) **success**, [VMware packager CI #41305708832](https://github.com/vorlocsev/virtualcar/actions/runs/41305708832) **success**.
- Explicit, separate `vmware-release/2026-11-01` branch at `f2eb76e` triggered [read-only VMware release CI #41305885489](https://github.com/vorlocsev/virtualcar/actions/runs/41305885489), **success** with C/J2534, Python, Go/vet, Windows PE32 DLL/GUI, ZIP+SHA256 validation, and GitHub prerelease publication. **Published release:** https://github.com/vorlocsev/virtualcar/releases/tag/vmware-lab-2026-11-01 (prerelease, private repo), tag `vmware-lab-2026-11-01`, asset `VirtualCar-VMware-LAB-vmware-lab-2026.11.01-Windows-x86.zip`. Verified asset SHA256 `30ac68fa60bd6dcf1f548e1d403327c276b91137184fb90ba21231f541f9aef5`.
- VMware ZIP includes Win32 J2534 DLL + Control GUI, install/uninstall PowerShell scripts, strict **synthetic P2 read-only** profile `ECUCount=1` with `BackendTelemetryEnabled=1`, zero active CEM D2 B9 fixtures, known A3/A6 missing-implementation status, metadata analyzer and Russian instructions. It has build information and SHA256 manifests; approved allowlist prevents private donor INIs/raw logs/ECU dumps. Eight Python packager checks added. No new positive ECU answers; no Stable/main changes.
- **Validation boundary:** VM guest use with SectorV/VDASH, client acceptance of VIN, and real physical J2534 still NOT VERIFIED; Issue #4 remains OPEN. Next: run read-only discovery with this **exact prerelease** and analyze only redacted `backend-audit.json`. Never assume delivered RX proves ECU identity.
- Release was explicitly requested by user. Do not automatically republish / overwrite the tag. Draft PR #2 (`development → main`), #12 and #15 remain separate and unmerged.

## Явная маршрутизация CEM A3/A6 без фиктивных ответов (01.11.2026, PR #20)

- **PR #20** `fix/issue4-a3-a6-silent-cem-routing → development` объединён squash-коммитом `fc2eb08ffae12bc6e127d31dc23aaeeedafb2f30`. PR HEAD `ac5bbd64f7f4412174ad1909c66ccccbd43e129d`, [Emulator Windows x86 CI #41304616832](https://github.com/vorlocsev/virtualcar/actions/runs/41304616832) **success** (J2534/C, PE32 DLL/exports, Python, Go/vet, Windows x86 GUI и артефакт).
- D2 CAN `0x000FFFFE` для target `0x40/0x50`, A3/A6 и префиксов `CB/CF/CA` теперь проходит известный маршрут `CEM` и выдаёт мета-событие `unimplemented_probe/no_response` при **полностью прежнем отсутствии ответа на шине**. Это неподдерживаемый в Virtual Car ответ, не утверждение о возможностях реального OEM CEM. Нет синтетических ответов E3/E6, зажигания, VIN и идентификационных данных. Неизвестные CAN ID остаются `UNHANDLED`; B9F0/B9FB/B9FC и их записанные фикстуры не изменены.
- Backend auditor отличает `unsupported/unimplemented_probe` от `no_fixture/missing_profile` и неизвестных `unhandled_request`. Девять C host-маршрутных сценариев, семь Python регрессий #30–#36, включая отсутствие RX, разделение B9, конфликт маршрутов, противоречивые терминалы и неразглашение частных полей.
- **Issue #4 остаётся OPEN** до настоящей read-only сессии SectorV/VDASH в VMware с текущей DLL и анализа обезличенного `backend-audit.json`. Нет положительных OEM A3/A6/B9F0 для XC90 V8 MY2009, верификации принятия VIN и физического J2534. Post-merge CI на новом SHA `development` проверять отдельно. Draft PR #12/#15 и #2 не объединять; `main`, релизы Virtual Car и Dvinholm не трогать.

## Матрица CEM probes и точное P3 DID (01.11.2026, PR #19)

- **PR #19** `feature/issue4-cem-probe-coverage → development` объединён squash-коммитом `ca16ca04cc74ed5bacc0a296003bcd6b09d69248`. PR HEAD `3bc6dcc788b01a47412514b0e9426368854be5cd`, [Windows x86 emulator CI #41304043679](https://github.com/vorlocsev/virtualcar/actions/runs/41304043679) **success** (J2534/C regressions, DLL x86/exports, Python fixtures/audit, Go/vet, x86 GUI, artifact).
- `emulator/tools/audit_backend_evidence.py` теперь формирует `coverage` для **всех известных 20 форм** D2 CEM 40/50 A3/A6/B9F0/B9FB/B9FC и P3 0x726/0x18DA50F1 F114/F1B0/F1A3/F106/F190: `observed_requests`, `status_counts`, `attributed_requests`, `unattributed_requests`. **Не наблюдалось** не значит `unsupported`, `no_fixture` или таймаут. Конфликтные/запоздалые метки не приписываются известному probe. Восемь Python регрессий #22–#29.
- `emulator/src/virtualcar.c` больше не помечает составной J2534 ISO15765 `22 F1xx F1yy` как одиночный `22F1xx`: для классификации требуется ровно три UDS-байта. Существующий raw CAN single-frame без изменений. Новые C host-проверки составного, избыточного и короткого ISO15765 payload. **Сами J2534 ответы и CEM фикстуры не изменены**.
- **Главный блокер Issue #4:** нужен реальный read-only `backend-audit.json` из VMware с актуальной DLL и клиентом. Положительные CEM A3/A6/B9F0 XC90 V8 MY2009, VIN принятие клиентом, физический J2534 пока не доказаны. Без настоящего capture не добавлять synthetic positive. Post-merge CI на новом `development` SHA проверить отдельно. Draft PR #12/#15 и gate #2 не сливать; `main` и Virtual Car releases не трогать.

## Проверка целостности backend evidence (01.11.2026, PR #18)

- **PR #18** `fix/issue4-backend-event-integrity → development` объединён squash-коммитом `5307106c2a78d342c4206cd673fa47668ffe7777`. Аудитор `emulator/tools/audit_backend_evidence.py` теперь отмечает `unverified` при `rx_dequeued` без предшествующего `rx_queued`, при невручённых кадрах на момент `responded`, повторном/переставленном TX, запоздалой классификации запроса, нарушении порядка QPC ticks или частоты, либо `no_response` вместе с RX. `rx_dropped` может относиться к неудачной постановке в очередь, поэтому не трактуется как dequeue. Доработаны 8 регрессий (#14–#21), текущие старые тесты адаптированы к достоверной очереди. Исходные J2534 ответы не менялись.
- PR HEAD `e28cc511aebcb4978853d07b6b0c66f380cf914d`, [Emulator Windows x86 CI #41303547651](https://github.com/vorlocsev/virtualcar/actions/runs/41303547651) **success**: DLL, x86 exports, Python, Go/vet, GUI и артефакт. Post-merge CI проверять отдельно на актуальном development SHA.
- **Блокер Issue #4 прежний:** нет реального сеанса read-only VMware/диагностического клиента с текущей DLL; никакого доказанного положительного CEM A3/A6/B9F0 или ECU identification XC90 MY2009. Следующий этап: изучить только реальный обезличенный `backend-audit.json`, снять наблюдаемые пробелы по сервисам/каналам/ответам. Не публиковать оригинальный VIN/дампы. PR #12/#15 и gate #2 остаются draft, без автоматического merge; `main`/релизы не трогать.

## Текущее состояние (01.11.2026, Issue #4: probe-aware backend evidence)

- **PR #17** `feature/issue4-allowlisted-probe-evidence → development` **объединён** squash-коммитом `ea80ea52834cf1f70a9c9853e3cade7c9a79fa42`. При включённом `BackendTelemetryEnabled=1` реальный J2534 TX может создать `probe_classified` для закрытого списка известных форм запросов D2 CEM 40/50 A3/A6/B9F0/B9FB/B9FC и P3 0x726 / 0x18DA50F1 F114/F1B0/F1A3/F106/F190. Метка связывается с дальнейшим RX по внутреннему `request_id`, но не выдаёт VIN, CAN payload и неизвестные CAN ID.
- **PR #17 CI на точном HEAD** `ed77ffc063645e45260f175f9f39f05180450896`: [Windows x86 emulator run 41300194753](https://github.com/vorlocsev/virtualcar/actions/runs/41300194753) **success**: C/J2534, READ128/B9FB, сборка DLL + экспортов, Python-аудит, Go/vet, Windows x86 GUI и артефакт. Первый запуск CI `c2d765f` не прошёл из-за устаревшего ожидания счётчика A3 в тесте, исправлен и полностью перепроверен. Development post-merge CI ещё необходимо проверять на новом SHA.
- **PR #16** (backend JSONL audit) ранее объединён как `6d0048818e66408ebec001ed16fbda44747c181c`, а **PR #13** (ISO-TP FC/backpressure+STmin) как `3503234aaf3da6945007750a2f016a2981c5cdfe`. На `development` до PR #17 обе CI-сборки были успешны на `23b8d36`.
- Новый `emulator/tools/audit_backend_evidence.py` по известной метке может вывести `service`, `target`, `can_id` и 11/29-bit (только для заранее перечисленных ID). В старом JSONL или для неизвестного запроса атрибуция остаётся `null/unknown`. `delivered` означает выдачу RX через J2534, не полный D2/ISO-TP и не принятие ECU. Файл: `%LOCALAPPDATA%\VirtualCar\dev47-backend.jsonl`.
- Frame-level локальная проверка: `emulator/tools/audit_j2534_discovery.py` с приватным исходным J2534-логом. Исходный текстовый лог может содержать VIN, поэтому в репозиторий и CI не добавлять. Обезличенный backend JSONL и его отчёт без payload можно использовать для лабораторного анализа.
- **Следующий приоритет Issue #4**: собрать реальную read-only сессию новой DLL в VMware с SectorV/VDASH и сопоставить отдельные TX A3/A6/B9F0/B9FB, P3 0x726/0x18DA50F1, CH, baud, наличие фикстуры, RX и сбросы. Приоритет: доказательство принятия VIN / выявление отсутствующего OEM ответа; выдуманных CEM positive replies не добавлять. Нет доказательств полноценного XC90 V8 MY2009 ECU discovery или испытаний физического J2534.
- **PR #12** (functional OBD VIN / physical FC) и **PR #15** (proxy) остаются отдельными draft. **PR #2** `development → main` остаётся draft gate. Ни один из этих PR не сливать без своих проверок; Virtual Car releases не публиковать без явной готовности.

## 3. Проверенный снимок состояния (31.10.2026)

- Последний проверенный `development` **перед dev33**: `96220cc57d5f12c1431bce39eefe2d3f380aff6f` (dev32 PR #7). Проверять фактический HEAD после слияния dev33.
- `main` при проверке начала dev33: `c20f1870d125ebca8683c97a11b507910824fb0f` (изменён отдельно от работы dev33). **Не объединять development в main без ручных end-to-end проверок**.
- **PR #2** `development → main`: https://github.com/vorlocsev/virtualcar/pull/2 — **draft/open**, это ворота проверки в VMware; не закрывать и не сливать автоматически.
- **PR #3** завершён: регламент Chat+GitHub, path-filtered CI, изменения документации.
- **PR #6** завершён в `development`: dev31 безопасный J2534 CEM evidence audit. **PR #7** завершён: dev32 P3 ISO-TP/Flow Control/negative-response. **PR #10**: dev33 UDS NRC78 responsePending и запрет считать заголовок `62 F1xx` без данных полным ответом; статус сверять по GitHub.
- Для dev32 HEAD `96220cc` оба CI завершились **success**: [Emulator x86](https://github.com/vorlocsev/virtualcar/actions/runs/41189336332), [Proxy/OneClick](https://github.com/vorlocsev/virtualcar/actions/runs/41189336296). Результат dev33 проверять только на SHA PR #10.
- Новые PR должны открываться **из отдельной ветки в `development`**, максимум один фокус на PR. В CI есть отдельные workflows для эмулятора и прокси; успешная сборка не доказывает работу в VMware.
- Dev30: проверка SavvyCAN CSV; офлайн выполнены **26 Python-тестов**, но при новом изменении запускать актуальные CI вместо повторения устаревшей цифры.

## 4. Подтверждено vs неизвестно

**Подтверждено по исходникам/тестам:**
- `PassThruReadMsgs` принимает `NumMsgs=128` при внутренней очереди 64 (регрессионный тест; не равняется проверке в конкретной Windows сессии).
- В лабораторном D2 B9FB есть механизм воспроизведения **13 кадров** из настроенного профиля. Предыдущий приватный донорский лог подтверждал отправку 13 кадров на запрос; файл не входит в GitHub.
- Для донорского P2 2005 INI `ECUCount=1` и ECM `0x7E0` не заданы диагностические P3 CEM запросы `0x726` и `0x18DA50F1`. `p2audit` предупреждает об этом.
- B9FC, F106 и дополнительные ECU-фикстуры поддерживаются **условно при настройке**, а не гарантируют идентификацию XC90 2009.
- Для MY2009 HS-CAN задано **500 kbit/s**, LS-CAN **125 kbit/s** в нашем лабораторном профиле. Сторонние трассы 2002/2003 с HS 250 kbit/s нельзя считать эталоном.

**Не подтверждено:**
- Настоящие **положительные** ответы CEM **A3**, **A6**, **B9F0** на целевом XC90 V8 MY2009; `E3 02` — гипотетический признак, не подтверждённая фикстура.
- Завершённое обнаружение XC90 V8 MY2009 в SectorV/VDASH при использовании **текущей** DLL.
- Конкретная успешная проверка READ128 (`NumMsgs=128`) и полной P3 CEM идентификации в VMware.
- Реальные испытания с физическим J2534.
- Привязка LS-CAN-идентификаторов ранних VolvoCan/V70/S60 и их bit-offset к XC90 MY2009.

**Безопасность и секреты:** донорский `private-P2-donor-2005/xc90v8-2005-donor.ini` и пользовательские дампы/полные логи имеют личные VIN и **не должны попадать в Git, GitHub Actions artifacts, публичные отчёты или контекст новых PR**. Для функциональных испытаний они остаются только в VMware/на стороне пользователя. В GitHub только синтетические и обезличенные примеры.

## 5. Что делать в новом чате первым

**Активный блокер: [Issue #4 — P0 CEM discovery diagnostics](https://github.com/vorlocsev/virtualcar/issues/4).** Backend telemetry (PR #11) и ISO-TP backpressure с сохранением STmin (PR #13) интегрированы в development. Приоритет теперь за VMware read-only трассой и классификацией фактических CEM-запросов. Не вводить положительные ответы A3/A6/B9F0 без подлинного подтверждённого capture. Проверить незавершённый PR #12 отдельно, но не использовать его как доказательство идентификации. Проверять GitHub Actions на текущем SHA, а не только на HEAD PR #13.

1. Сверить `PassThruWriteMsgs/ReadMsgs` с временными метками, ChannelID, baud, protocol и 11/29-bit форматами; отдельно сравнить D2 и P3 маршруты.
2. Проверить `A3/A6/B9F0/B9FB` и `0x726/0x18DA50F1` без предположений о положительных ответах.
3. Отличать `no_fixture`, `unsupported`, `timeout`, `partial_rx`, `negative_response`, `delivered` и `unverified`. Доставка RX не означает принятие VIN диагностическим клиентом.
4. Не допускать смешения каналов, сброса при ISO-TP Flow Control и ложной полноты First Frame.
5. Сохранять B9FB 13 кадров, READ128 и отсутствие новых положительных ECU-ответов.
6. Не публиковать частный INI, VIN, исходные дампы или журналы; использовать только метаданные и синтетические тесты.
7. Для нового PR выполнять 6–8 содержательных проверок и CI на HEAD.
8. До результата реального запуска Windows/VMware и проверки физического J2534 не объявлять CEM обнаруженным.

**PR #2 `development → main` остаётся отдельным gate: не сливать и не выпускать релиз без явного подтверждения.**

## 6. Проверки и сборка

Из чистого checkout `development` в Linux CI:

```bash
cd emulator
bash build-cross.sh
gcc -std=c11 -O2 -Wall -Wextra -o /tmp/virtualcar_test \
 tests/virtualcar_test.c src/p2core/p2_cem_router.c \
 src/p2core/p2_ls_observer.c src/p2core/p2_vehicle_core.c \
 src/p2core/p2_j2534_bridge.c
/tmp/virtualcar_test
python3 -m unittest discover -s tests -p 'test_*.py'
(cd control && go test ./... -count=1 && go vet ./...)
```

Артефакты x86: `VirtualCarJ2534.dll` и `VirtualCarControl.exe` в GitHub Actions по `.github/workflows/emulator.yml`. Проверять PE32 и 14 J2534 PassThru exports. Для dev26 прокси отдельно `bash build_dev26.sh` из корня репозитория.

## 7. Как вести чат и обновлять эту контрольную точку

- Пользователь предпочитает **русский**, короткие ответы, **6–8 осмысленных проверок на этап**, реальное изменение кода и **один PR** вместо бесконечных микропатчей.
- Команда **«далее»**: узнать актуальный Issue/PR/HEAD/CI, выполнить следующий полезный этап и сообщить **коммит/PR, подтверждённые проверки, блокеры и следующий шаг** без пересказа истории.
- **После слияния задачи в development** обновить только изменившиеся факты этого `NEXT_CHAT.md`: текущую точку, закрытые проблемы и ближайший Issue. Не коммитить в `main` ради обновления checkpoint.
- Не заявлять успех Windows/VMware, если были только Linux/cross-build тесты. Не публиковать стабильный релиз без явного подтверждения пользователя.
- Когда приватный репозиторий не читается из нового чата, сначала запросить подключение **GitHub**, а не создавать новый проект с нуля.

## 8. Готовый текст в новый чат

```text
Продолжи разработку Virtual Car из приватного GitHub-репозитория
https://github.com/vorlocsev/virtualcar .
Рабочая ветка development (не main). Сначала прочитай
https://github.com/vorlocsev/virtualcar/blob/development/NEXT_CHAT.md
и AGENTS.md, затем проверь актуальные Issues, PR и CI.
Начни с Issue #4. Выполни следующий этап кодом и тестами,
создай один PR в development. PR #2 и main не сливай до
подтверждённых VMware-тестов; никаких выдуманных ответов CEM
и приватных VIN в GitHub. Отчёт кратко по-русски.
```

*Этот документ создан для продолжения с **нового чата**. Его состояние обновляется через GitHub, а не зависит от памяти или истории текущей беседы.*


