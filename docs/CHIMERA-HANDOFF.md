# Olo na Chimera Linuxu

Stav k 23. 12. 2026 po commitu [45cad4b07](https://github.com/plispe/olo/commit/45cad4b07).
Cílem je volitelné sezení Olo v GDM vedle funkčního GNOME. Zatím běží
izolovaný desktop se softwarovým vykreslováním. Přihlášení na skutečné
grafice Intel i915, odhlášení a návrat do GNOME čekají na ověření.

**Začni u [#7](https://github.com/plispe/olo/issues/7).** V testovacím sestavení
chybí spustitelný soubor `olo-wlproxy`. Nejdřív ověř, jestli jeho doplnění
vyřeší zaseknutí externího klienta. Postup je níže.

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
  všech služeb ani fungování externích klientů.

## První úkol pro dalšího agenta

Samostatný kompozitor obsloužil `wayland-info`. Při spuštění přes
`--session --shell` klient čekal bez odpovědi. V posledním logu bylo
`could not start olo-wlproxy: No such file or directory` a poté
`olo-wlproxy started (pid 0)`. Druhý řádek neznamená úspěch. Viz
`start_proxy` v [crates/session/src/lib.rs](../crates/session/src/lib.rs)
a [crates/wlproxy](../crates/wlproxy/Cargo.toml).

1. V dočasném testu využij prostředí a úklid z `tools/dev/chimera test`.
   Přidej `wayland-utils` do lokální přípravy, pokud chybí `wayland-info`.
   Příkazy spouštěj uvnitř stejného testovacího skriptu s vlastním
   `TSESSION_DIR`. Používej `/usr/bin/python3 tools/dev/tsession`.
2. Porovnej samostatný kompozitor a sezení s `--session --shell`.
   Přes `ts run port timeout 5 wayland-info` spusť klienta v testovacím
   prostředí. `ts run` vrací řízení po spuštění. Zkontroluj výstup a návratový
   kód samotného klienta, například přes krátký shellový obal v testu.
   Ověř, že klient používá veřejný socket sezení, ne přímý socket Olo.
3. Přidej `-p olo-wlproxy` do příkazu pro sestavení, zopakuj oba případy
   a ověř skutečný PID proxy, výpis rozhraní `wl_compositor` a `xdg_wm_base`
   i ukončení klienta s kódem 0. Pokud problém trvá, porovnej logy před
   další úpravou. Přidej regresní test s časovým limitem.
4. Výsledek zaznamenej do #7. Teprve pak navazuj Firefoxem a správou
   oken v [#8](https://github.com/plispe/olo/issues/8). Olo podporuje jen Wayland.

## Co už prošlo a co zbývá

- [#6](https://github.com/plispe/olo/issues/6) a [#21](https://github.com/plispe/olo/issues/21)
  jsou uzavřené. Preferences po novém spuštění zachovaly volbu OLED pro
  virtuální monitor. Panel Display prošel kontrolou v režimech light, dark
  a night při 1×, 1,5× a 2×. Oba modely potlačení šumu prošly testem na
  syntetické řeči s přidaným šumem. Tyto kontroly nejsou součástí příkazu `test`.
- [#1](https://github.com/plispe/olo/issues/1), [#2](https://github.com/plispe/olo/issues/2)
  a [#3](https://github.com/plispe/olo/issues/3) obsahují výsledky auditu,
  překladu a prvních testů. Zůstávají otevřené. Před uzavřením porovnej
  výsledky s popisem každého úkolu.
- [#4](https://github.com/plispe/olo/issues/4) sleduje přihlášení. Olo už
  bez systemd předá prostředí D-Bus a vynechá uživatelské jednotky systemd.
  Ověř dinit a aktivaci služeb (#9), připrav kontrolu před přihlášením (#18)
  a vratnou instalaci GDM (#11) nejprve do testovacího adresáře. S uživatelem
  následně ověř elogind, DRM, vstup a i915 (#10), přihlášení a návrat do
  GNOME (#12) a zamykání i uspání (#16).
- [#5](https://github.com/plispe/olo/issues/5) sleduje aplikace a balení.
  Zbývají zvuk (#13), portály (#14), síť (#15), operace v Trackeru (#19),
  ochrana před přepsáním musl sestavení při aktualizaci (#20) a cports (#17).
  Do vyřešení #20 používej pro tento port vlastní sestavení z větve.
