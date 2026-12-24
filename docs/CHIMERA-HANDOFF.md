# Olo na Chimera Linuxu

Stav k 24. 12. 2026 po commitu [adfdeecde](https://github.com/plispe/olo/commit/adfdeecde).
Cílem je volitelné sezení Olo v GDM vedle funkčního GNOME. Zatím běží
izolovaný desktop se softwarovým vykreslováním. Přihlášení na skutečné
grafice Intel i915, odhlášení a návrat do GNOME čekají na ověření.

**Pokračuj s uživatelem u [#10](https://github.com/plispe/olo/issues/10) a [#12](https://github.com/plispe/olo/issues/12)**, postup je v části První přihlášení.
Externí klienti
([#7](https://github.com/plispe/olo/issues/7)), Firefox a správa oken
([#8](https://github.com/plispe/olo/issues/8)) i soubory v Trackeru
([#19](https://github.com/plispe/olo/issues/19)) fungují, viz níže.

## Repozitář a pracovní postup

- Pracuj v `~/Projects/olo` na větvi `chimera-linux`. Remote `origin` vede na
  [plispe/olo](https://github.com/plispe/olo/tree/chimera-linux), `upstream` na
  [benmyles/olo](https://github.com/benmyles/olo). Před prací ověř `git status -sb`
  a `git remote -v`. Zachovej cizí rozpracované změny.
- Přečti [AGENTS.md](../AGENTS.md) a [HACKING.md](HACKING.md). Dodržuj
  pravidla projektu pro kontrolu kódu a izolaci testů.
- Uživatel chce malé, samostatné commity. Každý ať řeší jednu věc a uvádí
  číslo issue. Pushuj na `origin chimera-linux`. Při práci s issues vždy
  zadej `-R plispe/olo`, protože GitHub CLI může u forku vybrat upstream.
- Zachovej GNOME i výchozí přihlášení. Bez domluvy s uživatelem neměň GDM,
  PAM, systémové služby ani jeho běžící sezení. Hesla nepatří do chatu,
  skriptů, logů ani issues.

## Reprodukce na x86_64

Spusť v Bashi jako běžný uživatel. Pro nový klon použij krátkou cestu bez
mezer. Příprava potřebuje síť pro APK, Rust a Git LFS. Hostitel má musl,
Clang s libc++, Bash, Git, curl, Python 3, pkg-config, Mesu a Wayland.
Na tomto stroji byl použit Cargo, protože Jato nebylo dostupné.

```bash
cd ~/Projects/olo
git status -sb
git remote -v
gh issue list -R plispe/olo --state open
bash tools/dev/chimera prepare
bash tools/dev/chimera build
bash tools/dev/chimera test
```

[tools/dev/chimera](../tools/dev/chimera) ukládá nástroje, knihovny,
ověřené LFS objekty a sestavení do `target/chimera-local/`. Po změně zdrojů
obvykle stačí `build` a `test`. Po změně závislostí nebo LFS objektů zopakuj
`prepare`. Starší `target/chimera/` a pomocné skripty mimo repozitář jsou
lokální experimenty. Při novém klonování nebudou k dispozici.

- Binárky jsou v `target/chimera-local/build/debug/`. Skript nastavuje
  vlastní prostředí pro Rust nightly, dynamické linkování musl, libseat,
  libc++, Ghostty VT a oba modely DeepFilterNet. Při ručním spuštění mimo
  toto prostředí mohou chybět knihovny. Pro nový balíček uprav seznam
  v části `build` skriptu.
- `bash tools/setup.sh --check` kontroluje aktuální shell pro celý projekt
  včetně Zigu. Může hlásit chybějící balíčky i při funkčním privátním buildu.
  Upstreamový instalátor zatím pro Chimeru nepoužívej.
- Test spustí soukromé sezení 2560 × 1600, otevře Terminal, pošle do shellu
  `chimera42`, ověří odpověď a ukončí sezení. Vypíše cestu k `desktop.png`.
  Vedle snímku najdeš `desks/port/app_server.log`. Při posledním běhu
  prošla kontrola rozložení Deskbaru, plochy a Terminalu. Neověřuje dostupnost
  všech služeb.

## První přihlášení

Tyto kroky mění systém nebo běžící sezení, proto je dělej jen s uživatelem.

1. `doas apk add libseat`
2. `bash tools/dev/chimera release` sestaví všechny programy kromě pomocníků
   Rexu a Armady pro cizí počítače, kteří potřebují Zig.
3. `tools/chimera-session check` má hlásit chybějící jen položku sezení.
4. `tools/chimera-session install` nahraje 3,2 GB do `~/.local/opt/olo` a přes
   doas přidá položku Olo Desktop vedle GNOME.
5. Ulož práci, odhlas se a v GDM vyber Olo Desktop. GDM si volbu pamatuje.
6. Když se Olo nespustí, vyber v GDM znovu GNOME. `tools/chimera-session
   uninstall` odebere položku i programy.

`olo-session` a `olo-app-server` neznají `--version` ani `--help`. S takovým
argumentem spustí sezení v prostředí volajícího. Zkoušej je jen přes
`tools/dev/chimera` nebo `tsession`.

## Externí klienti Waylandu

Klient z #7 čekal, protože sestavení vynechalo `olo-wlproxy` a na veřejném
socketu sezení nikdo nepřijímal spojení. Příkaz `build` teď proxy sestaví.
Když ji `olo-session` nedokáže spustit, předá veřejný socket kompozitoru.
Příkaz `test` ověří proces proxy a spustí `wayland-info` s limitem 5 sekund.
Chybějící proxy při startu i za běhu hlídají testy
v [crates/session/tests/reload.rs](../crates/session/tests/reload.rs).

Příkaz `bash tools/dev/chimera firefox` ověří Firefox s jednorázovým profilem:
psaní, schránku i do Terminalu, popup, změnu velikosti, dlaždice, zvětšení
a zavření. Trvá asi 20 sekund. Chimerovský `timeout` čeká i na všechny potomky
spuštěného programu, proto si kontrola hlídá čas sama. Olo podporuje jen Wayland.

Příkaz `bash tools/dev/chimera tracker` ověří v soukromé domovské složce
otevření složky, kopírování, přejmenování, koš, Undo a otevření souboru ve
StyledEditu. Kontroluje také, že se nezměnil koš skutečného účtu.

Příkaz `bash tools/dev/chimera portal` ověří výběr a uložení souboru, snímek
obrazovky s povolením, otevření textu ve StyledEditu a sdílení okna i obrazovky
přes xdg-desktop-portal. Příkaz `bash tools/dev/chimera audio` ověří na soukromém
zvukovém serveru volbu výstupu, hlasitost, ztlumení a přehrání zvuku.

Na musl standardní knihovna zahodí `O_PATH` předané přes `custom_flags`. Soubory
proto s `O_PATH` otevírej přes `olo_files::file::open_path`
([#22](https://github.com/plispe/olo/issues/22)). Testy balíčku `olo-armada-core`
potřebují vyšší limit otevřených souborů, například `ulimit -n 4096`.
Plánovač vláken nastavuj přes `olo_app::realtime::set_scheduler`, protože
`sched_setscheduler` z musl vždy selže ([#23](https://github.com/plispe/olo/issues/23)).

Celý workspace projde `cargo check` kromě `olo-rex-link-carried`, který
potřebuje Zig. Test sandboxu v `olo-fuzz` hlásí falešný únik, když repozitář
neleží v `~/src`.

## Co už prošlo a co zbývá

- [#6](https://github.com/plispe/olo/issues/6) a [#21](https://github.com/plispe/olo/issues/21)
  jsou uzavřené, stejně jako audit, překlad a první testy (#1, #2, #3). Preferences po novém spuštění zachovaly volbu OLED pro
  virtuální monitor. Panel Display prošel kontrolou v režimech light, dark
  a night při 1×, 1,5× a 2×. Oba modely potlačení šumu prošly testem na
  syntetické řeči s přidaným šumem. Tyto kontroly nejsou součástí příkazu `test`.
- [#4](https://github.com/plispe/olo/issues/4) sleduje přihlášení. Předání
  prostředí službám pod dinit a D-Bus (#9) ověřuje `bash tools/dev/chimera dinit`
  v izolovaném prostředí. Připravenost hlásí `tools/chimera-session check` (#18),
  instalaci a odebrání zajišťuje `install` a `uninstall` (#11). Na hostiteli chybí
  balíček `libseat`, bez něj se kompozitor z GDM nespustí. S uživatelem
  následně ověř elogind, DRM, vstup a i915 (#10), přihlášení a návrat do
  GNOME (#12) a zamykání i uspání (#16).
- [#5](https://github.com/plispe/olo/issues/5) sleduje aplikace a balení.
  Zvuk (#13), portály (#14) a síť (#15) prošly v soukromém prostředí. Zbývá je
  ověřit ve skutečném sezení a po návratu do GNOME. Síť byla zkoušena proti
  `nm-fake`, tedy bez skutečné Wi-Fi. Balíček pro cports (#17) nezačal,
  překážky popisuje komentář v issue.
  Aktualizace na musl přijme jen archiv `olo-VERZE-ARCH-musl.tar.zst` (#20).
  Takové vydání zatím neexistuje, proto používej vlastní sestavení z větve.
